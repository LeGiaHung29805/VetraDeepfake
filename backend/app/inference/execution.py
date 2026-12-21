"""Trusted CPU execution in a disposable process; no native model is registered here."""

import json
import multiprocessing
import os
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from ..storage.transactions import Problem
from .channels import Channel, Data
from .result import Context
from .workspace import copy_source

MAX_OUTPUT = 131072
ERRORS = frozenset(
    {
        "INFERENCE_MEMORY_EXHAUSTED",
        "INFERENCE_TIMEOUT",
        "INFERENCE_DEVICE_ERROR",
        "INFERENCE_OUTPUT_INVALID",
        "SOURCE_UNAVAILABLE",
        "INFERENCE_SOURCE_MISMATCH",
        "INFERENCE_SOURCE_SIZE",
        "CHANNEL_ADAPTER_UNAVAILABLE",
        "CHANNEL_ADAPTER_MISMATCH",
        "CHANNEL_CLASS_ORDER_MISMATCH",
        "AGGREGATION_UNAVAILABLE",
        "INFERENCE_TRANSIENT",
        "DECODE_FAILED",
    }
)


@dataclass(frozen=True)
class Task:
    context: Context
    bundle: Any
    config: Any
    source: Path
    workspace: Path


class Output(Data):
    schema_version: Literal["inference-output/v1"] = "inference-output/v1"
    channels: tuple[Channel, Channel]
    evidence_ids: tuple[UUID, ...] = Field(default=(), max_length=1000)


def _invoke(pipe, gate, callback, task):
    # The parent assigns OS limits before permitting staging or model work.
    if not gate.wait(15):
        pipe.close()
        return
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = str(task.config.threads)
    try:
        staged = task.workspace / "source.mp4"
        copy_source(task.source, staged, task.context.source_sha256)
        result = Output.model_validate(callback(replace(task, source=staged)))
        payload = result.model_dump_json().encode()
        if len(payload) > MAX_OUTPUT:
            raise Problem(422, "INFERENCE_OUTPUT_INVALID")
    except MemoryError:
        payload = b'{"error":"INFERENCE_MEMORY_EXHAUSTED"}'
    except TimeoutError:
        payload = b'{"error":"INFERENCE_TIMEOUT"}'
    except Exception as error:  # noqa: BLE001 - redact arbitrary callback failures at the process boundary.
        code = (
            error.code
            if isinstance(error, Problem) and error.code in ERRORS
            else "INFERENCE_OUTPUT_INVALID"
        )
        payload = json.dumps({"error": code}).encode()
    try:
        pipe.send_bytes(payload)
    finally:
        pipe.close()


class WindowsJob:
    """Job commit cap and CPU affinity; child processes cannot survive the parent.

    Microsoft structures/flags: see us3.md. This is not a sandbox for untrusted code.
    """

    def __init__(self, pid, config):
        import ctypes as ct
        from ctypes import wintypes as wt

        class Basic(ct.Structure):
            _fields_ = [
                ("process_time", ct.c_int64),
                ("job_time", ct.c_int64),
                ("flags", wt.DWORD),
                ("min_ws", ct.c_size_t),
                ("max_ws", ct.c_size_t),
                ("processes", wt.DWORD),
                ("affinity", ct.c_size_t),
                ("priority", wt.DWORD),
                ("scheduling", wt.DWORD),
            ]

        class Io(ct.Structure):
            _fields_ = [(name, ct.c_uint64) for name in ("ro", "wo", "oo", "rb", "wb", "ob")]

        class Extended(ct.Structure):
            _fields_ = [("basic", Basic), ("io", Io)] + [
                (name, ct.c_size_t)
                for name in ("process_limit", "job_limit", "process_peak", "job_peak")
            ]

        self.ct, self.Extended = ct, Extended
        kernel = self.kernel = ct.WinDLL("kernel32", use_last_error=True)
        signatures = {
            "CreateJobObjectW": ([ct.c_void_p, wt.LPCWSTR], wt.HANDLE),
            "OpenProcess": ([wt.DWORD, wt.BOOL, wt.DWORD], wt.HANDLE),
            "CloseHandle": ([wt.HANDLE], wt.BOOL),
            "SetInformationJobObject": ([wt.HANDLE, ct.c_int, ct.c_void_p, wt.DWORD], wt.BOOL),
            "AssignProcessToJobObject": ([wt.HANDLE, wt.HANDLE], wt.BOOL),
            "QueryInformationJobObject": (
                [wt.HANDLE, ct.c_int, ct.c_void_p, wt.DWORD, ct.c_void_p],
                wt.BOOL,
            ),
            "GetProcessAffinityMask": (
                [wt.HANDLE, ct.POINTER(ct.c_size_t), ct.POINTER(ct.c_size_t)],
                wt.BOOL,
            ),
        }
        for name, (args, returns) in signatures.items():
            function = getattr(kernel, name)
            function.argtypes, function.restype = args, returns
        self.handle = kernel.CreateJobObjectW(None, None)
        if not self.handle:
            raise ct.WinError(ct.get_last_error())
        process = kernel.OpenProcess(0x0100 | 0x0001 | 0x0400, False, pid)
        try:
            if not process:
                raise ct.WinError(ct.get_last_error())
            allowed, system = ct.c_size_t(), ct.c_size_t()
            if not kernel.GetProcessAffinityMask(process, ct.byref(allowed), ct.byref(system)):
                raise ct.WinError(ct.get_last_error())
            cpus = [
                1 << bit for bit in range(ct.sizeof(ct.c_size_t) * 8) if allowed.value & (1 << bit)
            ]
            limits = Extended()
            limits.basic.flags = 0x2000 | 0x0200 | 0x0100 | 0x0400 | 0x0010 | 0x0008
            limits.basic.affinity = sum(cpus[: config.threads])
            limits.basic.processes = 8
            limits.process_limit = limits.job_limit = config.ram_bytes
            if not kernel.SetInformationJobObject(
                self.handle, 9, ct.byref(limits), ct.sizeof(limits)
            ):
                raise ct.WinError(ct.get_last_error())
            if not kernel.AssignProcessToJobObject(self.handle, process):
                raise ct.WinError(ct.get_last_error())
        except BaseException:
            self.close()
            raise
        finally:
            if process:
                kernel.CloseHandle(process)

    def peak(self):
        value = self.Extended()
        if not self.kernel.QueryInformationJobObject(
            self.handle, 9, self.ct.byref(value), self.ct.sizeof(value), None
        ):
            raise OSError("Cannot measure job memory")
        return value.job_peak

    def close(self):
        if self.handle:
            self.kernel.CloseHandle(self.handle)
            self.handle = None


class ProcessExecutor:
    def __init__(self, callback):
        if not callable(callback):
            raise TypeError("A trusted backend callback is required")
        self.callback = callback

    def check(self, config):
        if os.name != "nt" or config.device != "cpu" or config.dtype != "float32":
            raise Problem(503, "INFERENCE_RESOURCE_LIMITS_UNAVAILABLE")
        if config.workers != 1:
            raise Problem(503, "INFERENCE_CONCURRENCY_UNSUPPORTED")

    def start(self, task):
        self.check(task.config)
        return ProcessHandle(task, self.callback)


class ProcessHandle:
    def __init__(self, task, callback):
        ctx = multiprocessing.get_context("spawn")
        self.pipe, outgoing = ctx.Pipe(duplex=False)
        gate = ctx.Event()
        self.process = ctx.Process(target=_invoke, args=(outgoing, gate, callback, task))
        self.job = None
        self.closed = False
        self.ram_peak_bytes = None
        try:
            self.process.start()
            outgoing.close()
            self.job = WindowsJob(self.process.pid, task.config)
            self.ram_peak_bytes = self.job.peak() or None
            if self.ram_peak_bytes is not None and self.ram_peak_bytes > task.config.ram_bytes:
                raise Problem(503, "INFERENCE_MEMORY_EXHAUSTED")
            gate.set()
        except Problem:
            outgoing.close()
            self.close()
            raise
        except (OSError, ValueError, TypeError, RuntimeError):
            outgoing.close()
            self.close()
            raise Problem(503, "INFERENCE_RESOURCE_LIMITS_UNAVAILABLE") from None

    def poll(self):
        try:
            self.ram_peak_bytes = max(self.ram_peak_bytes or 0, self.job.peak()) or None
        except OSError:
            raise Problem(503, "INFERENCE_RESOURCE_LIMITS_UNAVAILABLE") from None
        if not self.pipe.poll(0.05):
            if not self.process.is_alive():
                raise Problem(503, "INFERENCE_PROCESS_DIED")
            return None
        try:
            payload = self.pipe.recv_bytes(MAX_OUTPUT)
            data = json.loads(payload)
            if isinstance(data, dict) and set(data) == {"error"}:
                code = data["error"] if data["error"] in ERRORS else "INFERENCE_OUTPUT_INVALID"
                raise Problem(503, code)
            return Output.model_validate_json(payload)
        except (ValueError, TypeError, OSError, EOFError):
            raise Problem(422, "INFERENCE_OUTPUT_INVALID") from None

    def metrics(self):
        if self.job is not None:
            try:
                self.ram_peak_bytes = max(self.ram_peak_bytes or 0, self.job.peak()) or None
            except OSError:
                raise Problem(503, "INFERENCE_RESOURCE_LIMITS_UNAVAILABLE") from None
        return {
            "device": "cpu",
            "ram_peak_bytes": self.ram_peak_bytes,
            "memory_kind": "JOB_COMMIT" if self.ram_peak_bytes else None,
            "vram_peak_bytes": None,
            "dtype": "float32",
        }

    def close(self):
        if self.closed:
            return
        if self.job is not None:
            self.job.close()  # Last non-inherited handle kills the entire child tree.
            self.job = None
        if self.process.pid is not None:
            self.process.join(3)
            if self.process.is_alive():
                self.process.kill()
                self.process.join(1)
            if self.process.is_alive():
                raise Problem(503, "INFERENCE_PROCESS_CLEANUP_FAILED")
            self.process.close()
        self.pipe.close()
        self.closed = True

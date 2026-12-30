"""Admission and fixture decoding retain safety checks under CPU limits."""

from pathlib import Path
from threading import Barrier, Lock
from types import SimpleNamespace

import pytest

from backend.app.analysis import runtime
from backend.app.jobs import runner
from backend.app.storage.transactions import Problem


@pytest.mark.parametrize(
    ("cores", "workers", "expected"),
    [(None, 4, 1), (1, 1, 1), (4, 2, 1), (8, 2, 2), (16, 4, 2), (64, 1, 3)],
)
def test_fixture_decoder_respects_worker_count(monkeypatch, cores, workers, expected):
    cpu = SimpleNamespace(cpu_count=lambda: cores)
    if workers > 1:
        cpu.cpu_count = lambda: 32
        cpu.process_cpu_count = lambda: cores
    monkeypatch.setattr(runner, "os", cpu)
    monkeypatch.setattr(runner, "sample", lambda _: Path("01-voice.mp4"))
    calls = []
    monkeypatch.setattr(
        runner,
        "subprocess",
        SimpleNamespace(DEVNULL=-1, run=lambda cmd, **kwargs: calls.append((cmd, kwargs))),
    )
    assert runner.measure("unused", workers)["status"] == "OK"
    ((cmd, args),) = calls
    assert cmd[cmd.index("-threads") + 1] == str(expected)
    assert cmd.index("-threads") < cmd.index("-i")
    assert cmd[cmd.index("-protocol_whitelist") + 1] == "file"
    assert "-xerror" in cmd and cmd[-3:] == ["-f", "null", "-"]
    assert args["check"] and args["timeout"] == 10


@pytest.mark.parametrize("fail_first", [False, True])
def test_probes_run_concurrently_and_cache_only_full_success(tmp_path, monkeypatch, fail_first):
    binaries = {name: tmp_path / name for name in ("ffmpeg", "ffprobe")}
    for file in binaries.values():
        file.write_bytes(b"binary")
    monkeypatch.setattr(runtime, "shutil", SimpleNamespace(which=binaries.get))
    ready = Barrier(3, timeout=8)
    seen = []
    lock = Lock()
    should_fail = fail_first
    generations = []

    def generate(cmd, *, check, timeout, stdout, stderr):
        assert cmd[0] == binaries["ffmpeg"] and check and timeout == 5
        assert stdout == stderr == runtime.subprocess.DEVNULL
        assert cmd.count("-i") == 1 and cmd.count("-map") == 3
        for start, (suffix, codec) in zip(
            (i for i, flag in enumerate(cmd) if flag == "-map"),
            (("mp4", "mpeg4"), ("mov", "mpeg4"), ("webm", "libvpx-vp9")),
            strict=True,
        ):
            assert cmd[start + 1 : start + 6] == ["0:v:0", "-c:v", codec, "-threads", "1"]
            target = Path(cmd[start + 6])
            assert target.name == "probe." + suffix and target.parent.parent == root
            target.write_bytes(b"internal")
        generations.append(cmd)

    monkeypatch.setattr(runtime.subprocess, "run", generate)

    def check(directory, executable, inspector, pair):
        assert executable == binaries["ffmpeg"] and inspector == binaries["ffprobe"]
        assert all((Path(directory) / ("probe." + ext)).is_file() for ext in ("mp4", "mov", "webm"))
        ready.wait()
        with lock:
            seen.append(pair[0])
        if should_fail and pair[0] == "mov":
            raise OSError("native check failed")

    monkeypatch.setattr(runtime, "_probe_container", check)
    root = tmp_path / "private"
    cfg = runtime.Runtime(probe_root=root)
    if fail_first:
        with pytest.raises(Problem) as failure:
            cfg.check()
        assert failure.value.code == "CONTAINER_PROBE_FAILED"
        assert sorted(seen) == ["mov", "mp4", "webm"] and not list(root.iterdir())
        seen.clear()
        should_fail = False
    cfg.check()
    cfg.check()
    assert sorted(seen) == ["mov", "mp4", "webm"] and not list(root.iterdir())
    binaries["ffprobe"].write_bytes(b"new binary")
    cfg.check()
    assert len(seen) == 6 and not list(root.iterdir())
    assert len(generations) == 2 + int(fail_first)

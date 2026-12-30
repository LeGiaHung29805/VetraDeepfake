import hashlib
import io
import json
import subprocess
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.app.analysis import service
from backend.app.storage.transactions import Problem

SAMPLE = b"1234ftyp" + bytes(20)
META = {
    "format": {"format_name": "mp4", "duration": "1.12"},
    "streams": [{"codec_type": "video", "width": 720, "height": 480}],
}


@pytest.fixture
def local_sample(tmp_path, monkeypatch):
    file = tmp_path / "clip.mp4"
    tool = tmp_path / "ffprobe"
    file.write_bytes(SAMPLE)
    tool.write_bytes(b"tool")
    digest = hashlib.sha256(SAMPLE).digest()
    monkeypatch.setattr(service, "FIXTURES", {digest.hex(): file.name})
    monkeypatch.setattr(service, "SAMPLES", tmp_path)
    monkeypatch.setattr(service, "shutil", SimpleNamespace(which=lambda _: str(tool)))
    run = Mock(return_value=json.dumps(META).encode())
    monkeypatch.setattr(
        service,
        "subprocess",
        SimpleNamespace(
            check_output=run,
            CalledProcessError=subprocess.CalledProcessError,
            TimeoutExpired=subprocess.TimeoutExpired,
            DEVNULL=subprocess.DEVNULL,
        ),
    )

    def inspect(data=SAMPLE):
        return service.inspect(SimpleNamespace(size=len(data), file=io.BytesIO(data)))

    service._fixture_probe.cache_clear()
    yield inspect, run, tool, file, digest
    service._fixture_probe.cache_clear()


def test_repeated_fixture_validates_upload_and_local_copy_before_metadata(
    local_sample, monkeypatch
):
    inspect, run, tool, file, digest = local_sample
    assert inspect() == inspect() == digest
    assert run.call_count == 1
    argv = run.call_args.args[0]
    assert argv[0] == str(tool) and argv[-1] == str(file)
    assert argv[argv.index("-protocol_whitelist") + 1] == "file"
    with pytest.raises(Problem) as exc:
        inspect(SAMPLE + b"x")
    assert exc.value.code == "FIXTURE_ONLY"
    file.write_bytes(SAMPLE[:-1] + b"y")
    with pytest.raises(Problem) as exc:
        inspect()
    assert exc.value.code == "FIXTURE_UNAVAILABLE"
    assert run.call_count == 1
    file.write_bytes(SAMPLE)
    monkeypatch.setattr(service, "MAX_BYTES", len(SAMPLE) - 1)
    with pytest.raises(Problem) as exc:
        inspect()
    assert exc.value.code == "MEDIA_SIZE"


def test_tool_rotation_and_missing_tool_cannot_reuse_a_success(local_sample):
    inspect, run, tool, _, digest = local_sample
    assert inspect() == digest
    tool.write_bytes(b"new version of the tool")
    assert inspect() == digest and run.call_count == 2
    tool.unlink()
    with pytest.raises(Problem) as exc:
        inspect()
    assert exc.value.code == "PROBE_UNAVAILABLE"


@pytest.mark.parametrize(
    "bad,reason",
    [
        (json.dumps(dict(META, streams=[])).encode(), "VIDEO_REQUIRED"),
        (b"{", "INVALID_MEDIA"),
        (subprocess.TimeoutExpired("tool", 5), "PROBE_UNAVAILABLE"),
        (subprocess.CalledProcessError(1, "tool"), "INVALID_MEDIA"),
        (OSError("permission"), "PROBE_UNAVAILABLE"),
    ],
)
def test_failed_probe_cannot_poison_readiness(local_sample, bad, reason):
    inspect, run, _, _, digest = local_sample
    run.side_effect = [bad, run.return_value]
    with pytest.raises(Problem) as exc:
        inspect()
    assert exc.value.code == reason
    assert inspect() == inspect() == digest and run.call_count == 2

from datetime import timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from backend.app.evidence.media import Asset, Heatmap, Segment, Waveform
from backend.app.storage.transactions import Problem, now


@pytest.mark.parametrize(
    ("a", "b"),
    [(2000, 1000), (1000, 1000), (0, 5001), (6000, 6200), (None, 1), (-1, 1), (0.5, 100)],
)
def test_invalid_interval(a, b):
    with pytest.raises((Problem, ValidationError)):
        Segment(source="ASR", start_ms=a, end_ms=b).check(5000)


def test_bounds_manual_sync():
    assert Segment(source="AUDIO", start_ms=4800, end_ms=5000, mask_delta=0.3).check(5000)
    assert not Segment(source="MANUAL", start_ms=None, end_ms=None).check(5000)
    with pytest.raises(Problem, match="INVALID_MASK"):
        Segment(source="AUDIO", start_ms=4799, end_ms=5000, mask_delta=0.3).check(5000)
    with pytest.raises(Problem, match="SYNC_UNAVAILABLE"):
        Segment(source="SYNC", start_ms=0, end_ms=100, sync_valid=False).check(5000)
    assert Segment(source="SYNC", start_ms=0, end_ms=100, sync_valid=True).check(5000)


def test_derived_metadata():
    asset = Asset(
        assessment_id=uuid4(),
        asset_id=uuid4(),
        source_sha256="a" * 64,
        sha256="b" * 64,
        expires_at=now() + timedelta(seconds=60),
        content_type="image/png",
        byte_length=3,
    )
    with pytest.raises(ValidationError, match="target_class"):
        Heatmap(frame_ms=2000, crop=(0, 0, 1, 1), model_version="v", limitation="test", asset=asset)
    with pytest.raises(ValidationError, match="bin_ms"):
        Waveform(sample_rate=16000, asset=asset)
    with pytest.raises(Problem, match="NOT_FOUND"):
        asset.check(uuid4(), asset.source_sha256, b"png")
    with pytest.raises(Problem, match="NOT_FOUND"):
        asset.check(asset.assessment_id, "c" * 64, b"png")
    with pytest.raises(Problem, match="ASSET_MISMATCH"):
        asset.check(asset.assessment_id, asset.source_sha256, b"png")
    asset.expires_at = now()
    with pytest.raises(Problem, match="ASSET_EXPIRED"):
        asset.check(asset.assessment_id, asset.source_sha256, b"png")

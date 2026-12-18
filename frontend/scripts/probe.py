"""Rebuild the local review strip from the public example only (FFmpeg, OpenCV 4, NumPy)."""
from pathlib import Path
import json
import subprocess
import cv2
import numpy as np

root = Path(__file__).resolve().parents[1]
out = root / "src/features/evidence"
fixture = root.parent / "tests/fixtures/example"
metadata = json.loads((fixture / "clip.json").read_text(encoding="utf8"))
peak = metadata["video"]["peak"]


def decode(*args):
    return subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", str(fixture / "probe.mp4"), *args, "-"])


raw = decode("-vf", "fps=2:start_time=0,scale=560:560:force_original_aspect_ratio=decrease,pad=560:560:(ow-iw)/2:(oh-ih)/2", "-pix_fmt", "bgr24", "-f", "rawvideo")
frames = np.frombuffer(raw, np.uint8).reshape(-1, 560, 560, 3)
assert len(frames) == len(metadata["video"]["times_ms"]) == 10
faces = [cv2.resize(f[73:459, 96:482], (256, 256)) for f in frames]
gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in faces]
# Median optical flow in a small patch surrounding each annotated point.
anchors = [(129,57),(89,107),(162,107),(128,142),(76,145),(179,145),(128,189),(128,219),
           (88,88),(164,88),(128,188),(56,139),(198,139)]
positions = []
for frame in gray:
    flow = cv2.calcOpticalFlowFarneback(gray[peak], frame, None, .5, 4, 27, 5, 7, 1.5, 0)
    positions.append([[int(round(v)) for v in np.median(flow[y-7:y+8,x-7:x+8], axis=(0,1)) + [x,y]] for x,y in anchors])
pcm = np.frombuffer(decode("-ac","1","-ar","16000","-f","f32le"), "<f4")
wave = [round(float(np.max(np.abs(a))), 5) for a in np.array_split(pcm[:80000], 160)]
print(len(pcm), max(wave), np.ptp(positions,axis=0))
assert cv2.imwrite(str(out / "probe-strip.webp"), np.hstack(faces), [cv2.IMWRITE_WEBP_QUALITY, 92])
(out / "probe-motion.json").write_text(json.dumps(dict(positions=positions,wave=wave)) + "\n")

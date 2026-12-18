"""Render only the scripted sample lines locally using espeakng-loader and ffmpeg."""
from pathlib import Path
import ctypes as c
import json
import re
import subprocess
import numpy as np
import espeakng_loader

root = Path(__file__).resolve().parents[1]
scripts = (root / "src/features/scenarios/Scenarios.tsx").read_text(encoding="utf8")
library = Path(espeakng_loader.__file__).parent
tts = c.CDLL(str(library / "espeak-ng.dll"))
frequency = tts.espeak_Initialize(2, 0, str(library).encode(), 0)
assert frequency > 0 and tts.espeak_SetVoiceByName(b"vi") == 0
buff = []


@c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.c_void_p)
def collect(data, n, events):
    if data and n:
        buff.append(c.string_at(data, n * 2))
    return 0


tts.espeak_SetSynthCallback(collect)
tts.espeak_SetParameter(1, 142, 0)
waves = {}
for number, quote in re.findall(r"id: '(\d+)',[^}]*?quote: '([^']+)'", scripts):
    buff.clear()
    speech = quote.replace("OTP", "ô tê pê").replace("AI", "ây ai").encode()
    assert tts.espeak_Synth(speech, len(speech)+1, 0, 1, 0, 1, None, None) == 0
    voice = np.frombuffer(b"".join(buff), "<i2")
    start = 0 if number == "02" else 6
    pcm = np.zeros(18*frequency, dtype="<i2")
    assert 0 < len(voice) < 6*frequency
    pcm[start*frequency:start*frequency+len(voice)] = voice
    print(number, len(voice)/frequency)
    media = root / "public/samples"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(media / (number+".mp4")),
        "-f","s16le","-ar",str(frequency),"-ac","1","-i","-","-map","0:v","-map","1:a",
        "-c:v","copy","-c:a","aac","-movflags","+faststart",str(media / (number+"-voice.mp4"))],
        input=pcm.tobytes(),check=True)
    waves[number] = [int(np.max(np.abs(a.astype(float)))*100/32768) for a in np.array_split(pcm,180)]
assert len(waves)==5
(root / "src/features/evidence/waves.json").write_text(json.dumps(waves)+"\n")

"""Run from the model root with Python 3.12. No third-party Python imports."""

import argparse
import hashlib
import json
import math
import re
import shlex
import statistics
import struct
import subprocess
import tempfile
import time
from pathlib import Path

from pronounce import clean_input, corrected, expand, preview

sentences = [
    "आज आकाश निलो छ।",
    "हामीले बाटो सोध्यौँ र अगाडि बढ्यौँ।",
    "मलाई आज धेरै निद्रा लागेको छ।",
    "नयाँ बिरुवा रोपेर पानी हालौँ।",
    "आफ्नो झोला लिनुहोस्।",
]
p = argparse.ArgumentParser()
p.add_argument("binary")
p.add_argument("data")
p.add_argument("voice")
p.add_argument("--adb", help="path to adb for Android")
p.add_argument("--rounds", type=int, default=3)
p.add_argument("--label", required=True)
a = p.parse_args()
if a.rounds < 1:
    p.error("positive rounds required")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def call(cmd):
    return subprocess.check_output(
        cmd, stderr=subprocess.STDOUT, text=True, timeout=180
    )


def adb(*args):
    return call([a.adb, *args])


backbone = "neutts-backbone-q8_0.gguf"
assets = [a.binary, a.data, a.voice, backbone, "decoder.gguf"]
names = ["voice", "data", "amelia.mtv", backbone, "decoder.gguf"]
rows = []
remote = None
with tempfile.TemporaryDirectory() as tmp:
    try:
        if a.adb:
            remote = adb("shell", "mktemp -d /data/local/tmp/nebench.XXXXXXXX").strip()
            if not re.fullmatch(r"/data/local/tmp/nebench\.[A-Za-z0-9]+", remote):
                raise ValueError("bad device path")
            for local, name in zip(assets, names):
                adb("push", local, remote + "/" + name)
            adb("shell", "chmod", "700", remote + "/voice")
        exe, data, voice = ("./voice", "data", "amelia.mtv") if remote else assets[:3]
        for i in range(a.rounds):
            for j, s in enumerate(sentences):
                text = corrected(preview(clean_input(expand(s))))
                args = [
                    exe,
                    "--data",
                    data,
                    "--backbone",
                    backbone,
                    "--decoder",
                    "decoder.gguf",
                    "--voice",
                    voice,
                    "--voice-lang",
                    "en",
                    "--voice-text",
                    "It is part of the National Underground Railroad Network",
                    "--lang",
                    "ne",
                    "--seed",
                    "43",
                    "--threads",
                    "4",
                    "--text",
                    text,
                    "--out",
                    "take.wav" if remote else tmp + "/take.wav",
                ]
                wav = Path(tmp) / "take.wav"
                wav.unlink(missing_ok=True)
                if remote:
                    adb("shell", "rm", "-f", remote + "/take.wav")
                start = time.perf_counter()
                if remote:
                    log = adb(
                        "shell",
                        f"cd {remote} && /system/bin/time -v " + shlex.join(args),
                    )
                    wall = float(re.search(r"Real time \(s\): ([\d.]+)", log)[1])
                    rss = int(re.search(r"Max RSS \(KiB\): (\d+)", log)[1])
                else:
                    log = call(args)
                    wall = time.perf_counter() - start
                    rss = None
                m = re.search(r"([\d.]+) s of audio in ([\d.]+) ms", log)
                if not m:
                    raise RuntimeError(log[-300:])
                audio, ms = map(float, m.groups())
                if not audio > 0 or not ms > 0:
                    raise ValueError("invalid duration")
                if remote:
                    adb("pull", remote + "/take.wav", str(wav))
                raw = wav.read_bytes()
                if (
                    raw[:4] != b"RIFF"
                    or raw[8:16] != b"WAVEfmt "
                    or struct.unpack_from("<HHI", raw, 20) != (3, 1, 24000)
                ):
                    raise ValueError("Expected mono 24 kHz float WAV")
                pos = raw.index(b"data", 36)
                size = struct.unpack_from("<I", raw, pos + 4)[0]
                samples = [
                    x
                    for (x,) in struct.iter_unpack("<f", raw[pos + 8 : pos + 8 + size])
                ]
                if (
                    abs(len(samples) / 24000 - audio) > 0.006
                    or len(samples) * 4 != size
                    or not all(math.isfinite(x) for x in samples)
                    or statistics.pstdev(samples) < 0.001
                ):
                    raise ValueError("Missing, silent or invalid waveform")
                rows.append(
                    dict(
                        repeat=i + 1,
                        prompt=j + 1,
                        audio_s=audio,
                        engine_ms=ms,
                        wall_s=round(wall, 6),
                        rss_KiB=rss,
                        wav_sha256=sha(wav),
                    )
                )
    finally:
        if remote and re.fullmatch(r"/data/local/tmp/nebench\.[A-Za-z0-9]+", remote):
            adb("shell", "rm", "-rf", remote)
total = sum(r["audio_s"] for r in rows)
print(
    json.dumps(
        dict(
            label=a.label,
            hashes={k: sha(v) for k, v in zip(names, assets) if Path(v).is_file()},
            sentences=sentences,
            rows=rows,
            audio_s=round(total, 3),
            engine_rtf=sum(r["engine_ms"] for r in rows) / 1000 / total,
            wall_rtf=sum(r["wall_s"] for r in rows) / total,
            median_wall_s=statistics.median(r["wall_s"] for r in rows),
        ),
        ensure_ascii=False,
        indent=2,
    )
)

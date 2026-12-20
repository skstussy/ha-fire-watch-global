"""Synthesize the original short Fire Watch double pulse, IEEE float mono WAV."""

import math
import struct
from pathlib import Path


def build():
    rate = 48000
    samples = []
    for n in range(rate * 3):
        t = n / rate
        v = t % 1.5
        a = v % 0.5
        freq = 660 if v < 0.5 else 880
        env = max(0, min(1, a / 0.025, (0.36 - a) / 0.085)) if v < 1 else 0
        samples.append(
            0.42
            * env
            * (math.sin(2 * math.pi * freq * a) + 0.15 * math.sin(4 * math.pi * freq * a))
        )
    raw = struct.pack(f"<{len(samples)}f", *samples)
    fmt = struct.pack("<HHIIHHH", 3, 1, rate, 4 * rate, 4, 32, 0)
    body = (
        b"WAVEfmt "
        + struct.pack("<I", 18)
        + fmt
        + b"fact"
        + struct.pack("<II", 4, len(samples))
        + b"data"
        + struct.pack("<I", len(raw))
        + raw
    )
    Path("custom_components/ha_fire_watch_global/www/FireWatch.wav").write_bytes(
        b"RIFF" + struct.pack("<I", len(body)) + body
    )


if __name__ == "__main__":
    build()

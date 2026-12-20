"""Build a compact indexed line layer from Natural Earth 1:10m coastline."""

import json
import math
import struct
import zipfile
from pathlib import Path


def build():
    with zipfile.ZipFile(".work/coasts.zip") as z:
        buf = z.read("ne_10m_coastline.shp")
    out = {}
    i = 100
    while i < len(buf):
        size = struct.unpack_from(">i", buf, i + 4)[0] * 2
        offset = i + 8
        i = offset + size
        n, total = struct.unpack_from("<ii", buf, offset + 36)
        starts = [*struct.unpack_from(f"<{n}i", buf, offset + 44), total]
        for j in range(n):
            last = None
            key = None
            for k in range(starts[j], starts[j + 1]):
                x, y = struct.unpack_from("<dd", buf, offset + 44 + 4 * n + k * 16)
                cur = (round(x * 1000), round(y * 1000))
                if last:
                    if math.dist(last, cur) < 3 and k < starts[j + 1] - 1:
                        continue
                    tile = f"{math.floor(x / 5)},{math.floor(y / 5)}"
                    if key != tile:
                        key = tile
                        arr = list(last)
                        out.setdefault(tile, []).append(arr)
                    arr.extend([cur[0] - last[0], cur[1] - last[1]])
                last = cur
    Path("custom_components/ha_fire_watch_global/www/coast.json").write_text(
        json.dumps(out, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    build()

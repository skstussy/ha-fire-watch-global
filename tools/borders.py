"""Convert Natural Earth 110m admin-0 polygon lines into offline map paths."""

import json
import struct
import zipfile
from pathlib import Path


def main():
    with zipfile.ZipFile(".work/countries.zip") as z:
        buf = z.read("ne_110m_admin_0_countries.shp")
        db = z.read("ne_110m_admin_0_countries.dbf")
    start, size = struct.unpack_from("<HH", db, 8)
    fields = {}
    off = 1
    for j in range(32, start - 1, 32):
        key = db[j : j + 11].split(b"\0")[0].decode()
        fields[key] = off
        off += db[j + 16]
    data = {}
    i = 100
    while i < len(buf):
        o = i + 8
        i = o + struct.unpack_from(">i", buf, o - 4)[0] * 2
        index = struct.unpack_from(">i", buf, o - 8)[0] - 1
        k = start + index * size + fields["ISO_A2_EH"]
        country = db[k : k + 2].decode()
        n, total = struct.unpack_from("<ii", buf, o + 36)
        offsets = [*struct.unpack_from(f"<{n}i", buf, o + 44), total]
        for j in range(n):
            line = [
                round(v, 2)
                for v in struct.unpack_from(
                    f"<{(offsets[j + 1] - offsets[j]) * 2}d", buf, o + 44 + n * 4 + offsets[j] * 16
                )
            ]
            data.setdefault(country, []).append(line)
    Path("custom_components/ha_fire_watch_global/www/borders.js").write_text(
        "export const borders=" + json.dumps(data, separators=(",", ":")) + ";\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    main()

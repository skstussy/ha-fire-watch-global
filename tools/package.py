"""Build reproducible manual-install archive and standalone demo."""

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from demo import ROOT, build


def main():
    demo = build()
    folder = ROOT / "custom_components/ha_fire_watch_global"
    manifest = json.loads((folder / "manifest.json").read_text())
    assert manifest["version"] == "0.8.0"
    assert (folder / "strings.json").read_bytes() == (folder / "translations/en.json").read_bytes()
    assert (folder / "brand/icon.png").read_bytes().startswith(b"\x89PNG")
    bundle = demo.parent / "fire-watch-global-0.8.0.zip"
    with ZipFile(bundle, "w") as archive:
        files = [ROOT / f for f in ("LICENSE", "README.md", "docs/MANUAL.md")]
        for p in sorted([*files, *folder.rglob("*")]):
            if not p.is_file() or "__pycache__" in p.parts:
                continue
            assert p.suffix in {".py", ".js", ".json", ".md", ".png", ".yaml", ".wav", ""}
            info = ZipInfo(p.relative_to(ROOT).as_posix())
            info.external_attr = 0o100644 << 16
            archive.writestr(info, p.read_bytes(), compress_type=ZIP_DEFLATED)
    with ZipFile(bundle) as z:
        assert z.testzip() is None
    (demo.parent / "SHA256SUMS").write_text(
        "".join(
            f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in (bundle, demo)
        ),
        encoding="utf8",
        newline="\n",
    )
    print(bundle, Path(demo))


if __name__ == "__main__":
    main()

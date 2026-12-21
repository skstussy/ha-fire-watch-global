"""Standalone release preview. Synthetic coordinates, no network requests."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "custom_components/ha_fire_watch_global/www"


def build():
    out = ROOT / "dist/fire-watch-global-preview.html"
    out.parent.mkdir(exist_ok=True)
    script = (WEB / "global.js").read_text(encoding="utf8").split("// ENTRY\n")[1]
    assets = (WEB / "assets.js").read_text(encoding="utf8").replace("export const", "const")
    code = (
        (WEB / "map.js")
        .read_text(encoding="utf8")
        .replace("export function", "function")
        .replace("export const", "const")
    )
    for name in (
        "borders",
        "atlas",
        "scene",
        "weather-review",
        "chronology",
        "household",
        "investigate",
    ):
        code += (
            (WEB / f"{name}.js")
            .read_text(encoding="utf8")
            .replace("export function", "function")
            .replace("export const", "const")
        )
    script = script.replace(
        "shore??=fetch(new URL('coast.json',import.meta.url)).then(r=>r.json()).catch(()=>null);",
        "shore??=Promise.resolve(" + (WEB / "coast.json").read_text() + ");",
    )
    out.write_text(
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fire Watch Global · Simulated preview</title>
 <style>body{margin:0;padding:22px;background:#e6eff3;--primary-text-color:#122e41;--secondary-text-color:#526a79;--card-background-color:white}fire-watch-global{max-width:1190px;margin:auto}@media(max-width:700px){body{padding:4px}}@media(prefers-color-scheme:dark){body{background:#071520;--primary-text-color:#eef7ff;--secondary-text-color:#adc2ce;--card-background-color:#142734}}</style>
 <fire-watch-global></fire-watch-global><script>"""
        + assets
        + code
        + script
        + (ROOT / "tools/fixture.js").read_text(encoding="utf8")
        + "</script></html>",
        encoding="utf8",
    )
    return out


if __name__ == "__main__":
    print(build())

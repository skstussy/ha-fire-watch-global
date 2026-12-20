"""Rasterize the original vector mark."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    page = b.new_page(viewport={"width": 256, "height": 256})
    page.goto(Path("docs/icon.svg").resolve().as_uri())
    page.screenshot(
        path="custom_components/ha_fire_watch_global/brand/icon.png", omit_background=True
    )
    b.close()

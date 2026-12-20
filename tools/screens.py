"""Capture reproducible dashboard illustrations."""

import os

from demo import build
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge" if os.name == "nt" else None)
    u = build().as_uri()
    for name, width, theme in [("dashboard", 1280, "light"), ("mobile", 390, "dark")]:
        page = b.new_page(viewport={"width": width, "height": 920}, color_scheme=theme)
        page.on("pageerror", lambda e: print(e))
        page.goto(u)
        page.locator(".pin").first.wait_for(timeout=5000)
        page.screenshot(path="docs/" + name + ".png", full_page=True)
        if width > 1000:
            for view in (
                "air",
                "map",
                "incidents",
                "house",
                "sites",
                "alerts",
                "system",
                "timeline",
            ):
                page.locator(f'[data-do="view-{view}"]').click()
                if view == "timeline":
                    page.locator(".track input").evaluate(
                        "el=>{el.value=163;el.dispatchEvent(new Event('change'))}"
                    )
                    page.locator('[data-do="split"]').click()
                    page.locator(".wipe").evaluate(
                        "el=>{el.value=51;el.dispatchEvent(new Event('input'))}"
                    )
                    page.screenshot(path="docs/compare.png", full_page=True)
                    page.locator('[data-do="split"]').click()
                if view == "map":
                    page.screenshot(path="docs/zones.png", full_page=True)
                    page.locator('[data-do="scope-world"]').click()
                page.screenshot(path="docs/" + view + ".png", full_page=True)
    b.close()

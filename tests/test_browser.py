"""Test both the deployed ES modules and self-contained offline artifact."""

import os
from functools import cache

import pytest
from playwright.sync_api import sync_playwright

from tools.demo import ROOT, WEB, build

preview = cache(build)


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as pw:
        name = os.environ.get("FWG_BROWSER", "chromium")
        b = getattr(pw, name).launch(
            channel="msedge" if name == "chromium" and os.name == "nt" else None
        )
        yield b
        b.close()


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_layout(browser, width):
    p = browser.new_page(
        viewport={"width": width, "height": 900}, color_scheme="dark" if width < 400 else "light"
    )
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for(timeout=5000)
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert p.locator("ha-card").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    assert p.locator(".pin").first.evaluate(
        "b=>Math.hypot(b.offsetLeft-b.parentNode.clientWidth/2,b.offsetTop-b.parentNode.clientHeight/2)>26"
    )
    p.locator('[data-do="rings"]').click()
    assert p.locator('[data-do="rings"]').get_attribute("aria-pressed") == "false"
    marker = p.locator(".pin").first
    marker.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
    assert marker.evaluate("""el=>{
        const rect=el.getBoundingClientRect();
        return el.getRootNode().elementFromPoint(rect.left+rect.width/2,rect.top+rect.height/2)===el
    }""")
    marker.click(timeout=15000)
    assert p.locator(".chosen").count() == 1
    p.get_by_label("Place", exact=True).select_option("sensor.pine")
    assert "Los_Angeles" in p.locator("#evidence").inner_text()
    p.locator('[data-do="play"]').click()
    p.wait_for_timeout(610)
    p.locator('[data-do="play"]').click()
    assert "replay" in p.locator(".stats").inner_text().lower()
    p.locator(".track input").press("ArrowRight")
    p.locator('[data-do="live"]').click()
    assert p.locator(".track input").input_value() == "168"
    assert not errors
    p.close()


def test_modules(browser):
    p = browser.new_page()
    errors = []

    def serve(route):
        f = route.request.url.split("/")[-1]
        if not f:
            route.fulfill(
                content_type="text/html",
                body='<fire-watch-global></fire-watch-global><script type="module" src="/global.js"></script>',
            )
        elif f in (
            "global.js",
            "assets.js",
            "map.js",
            "borders.js",
            "atlas.js",
            "coast.json",
            "scene.js",
            "chronology.js",
            "investigate.js",
            "weather-review.js",
            "household.js",
        ):
            route.fulfill(
                path=WEB / f,
                content_type="application/json" if f.endswith("json") else "text/javascript",
            )
        else:
            route.abort()

    p.route("**/*", serve)
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto("http://localhost/")
    p.evaluate("()=>{const rad=Math.PI/180;" + (ROOT / "tools/fixture.js").read_text() + "}")
    p.locator(".pin").first.wait_for(timeout=5000)
    p.evaluate("""()=>{
 const c=document.querySelector('fire-watch-global');
 c.d.alarms=['binary_sensor.alarm'];c.h.states['binary_sensor.alarm']={state:'on',last_updated:new Date().toISOString(),attributes:{friendly_name:'<b>Alarm</b>',device_class:'smoke'}};
 c.draw();
 }""")
    p.locator('[data-do="play"]').click()
    assert "<b>Alarm</b>" in p.locator(".device").inner_text()
    assert "ALARM" in p.locator(".alert").inner_text()
    p.locator('[data-do="live"]').click()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.hass={...c.h,connected:false}}"""
    )
    assert "disconnected" in p.locator("header").inner_text().lower()
    assert p.locator(".pin").count() == 0
    assert not errors
    p.close()


def test_replay_viewport(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for(timeout=5000)
    p.locator('[data-do="in"]').click()
    p.evaluate(
        "()=>{const c=document.querySelector('fire-watch-global');c.dx=27;c.dy=-34;c.draw()}"
    )
    p.locator('[data-do="play"]').click()
    p.wait_for_timeout(650)
    p.locator('[data-do="play"]').click()
    p.locator(".track input").press("ArrowRight")
    assert p.evaluate(
        "()=>{const c=document.querySelector('fire-watch-global');return [c.zoom,c.dx,c.dy]}"
    ) == [1, 27, -34]
    p.close()


@pytest.mark.parametrize("width", [320, 800, 1400])
def test_global_views(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940})
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())

    def click(action):
        p.locator('[data-do="' + action + '"]').click(timeout=4000)
        assert p.locator("ha-card").evaluate("el=>el.scrollWidth<=el.clientWidth+2"), action

    click("view-map")
    click("heat")
    assert not p.locator(".pin").count()
    click("heat")
    click("confidence")
    click("corridor")
    for mode in ["region", "country", "world"]:
        click("scope-" + mode)
        assert "3/3" in p.locator(".atlasStatus").inner_text()
    click("view-air")
    assert p.locator(".hourly button").count() == 48
    click("hour-17")
    assert "Possible alignment" in p.locator(".horizon").inner_text()
    click("view-timeline")
    click("speed")
    click("play")
    p.wait_for_timeout(520)
    click("play")
    assert 0 < int(p.locator(".track input").input_value()) < 167
    click("live")
    p.locator("#inspector summary").click()
    assert "First retained" in p.locator("#inspector").inner_text()
    click("view-system")
    assert "Australia" in p.locator(".system").inner_text()
    p.evaluate(
        "()=>{const c=document.querySelector('fire-watch-global');c.hass={...c.h,language:'es'}}"
    )
    assert "Resumen" in p.locator("nav").inner_text()
    assert not errors
    p.close()


def test_independent_world_status_and_gaps(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for(timeout=5000)
    p.locator('[data-do="view-timeline"]').click()
    assert p.locator('.bars [data-gap="true"]').count() > 0
    assert p.locator('.bars [data-gap="false"]').count() > 0
    p.evaluate(
        """()=>{const c=document.querySelector("fire-watch-global"); const a=c.d.world.MODIS; a.meta={...a.meta,at:a.meta.at-6200}; c.draw()}"""
    )
    p.locator('[data-do="view-system"]').click()
    assert "Stale" in p.locator(".provider").filter(has_text="MODIS · World").inner_text()
    p.close()


@pytest.mark.parametrize("width", [320, 820, 1400])
def test_regional(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940})
    # Keep the synthetic route in its valid hour, even across a wall-clock rollover.
    p.clock.set_fixed_time("2026-12-20T10:15:00Z")
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda q: errors.append(q.url) if q.url.startswith("http") else None)
    p.goto(preview().as_uri())

    def click(act):
        p.locator('[data-do="' + act + '"]').click(timeout=10000)
        assert p.locator("ha-card").evaluate("el=>el.scrollWidth<=el.clientWidth+2"), act

    click("view-incidents")
    assert "Under control" in p.locator(".incident").inner_text()
    click("report-0")
    assert p.locator(".agencyPin").count() == 1
    click("reports")
    assert not p.locator(".agencyPin").count()
    click("save")
    click("in")
    click("recall")
    assert p.evaluate('()=>document.querySelector("fire-watch-global").zoom') == 2
    p.locator("[type=search]").fill("Example")
    click("find")
    assert p.locator(".agencyPin").count() == 1
    click("view-house")
    for k in ["heat", "smoke", "alarm"]:
        click("sim-" + k)
        assert "No notification sent" in p.locator(".preview").inner_text()
    click("view-air")
    assert p.get_by_text("2 of 3 aligned", exact=True).is_visible()
    click("view-timeline")
    assert p.locator(".hist i").count() == 30
    assert not errors
    p.close()


def test_expired_overhead(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global'),d=c.d;d.hms=true;d.health.NOAA={...d.health.MODIS};d.plumes=[{t:c.now-86401,ring:[]}];c.draw()}"""
    )
    p.locator('[data-do="view-map"]').click()
    assert p.get_by_text("NOAA smoke unavailable.", exact=False).is_visible()
    p.close()


def test_theme_and_settings(browser):
    p = browser.new_page(viewport={"width": 1100, "height": 850})
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()
    p.evaluate("""()=>{window.demoCard=document.querySelector("fire-watch-global")}""")

    def styles():
        return p.evaluate(
            """()=>{let q=s=>demoCard.shadowRoot.querySelector(s);return ['ha-card','.brief','.playback','.map .controls button'].map(s=>{let a=getComputedStyle(q(s));return [a.backgroundColor,a.backgroundImage,a.color].join()}).concat([demoCard.paint.join(),q("canvas").getContext("2d").getImageData(2,2,1,1).data.join()])}"""
        )

    before = styles()
    p.evaluate(
        """()=>{const s=document.body.style;s.setProperty('--ha-card-background','#252039');s.setProperty('--primary-text-color','#ffefe8');s.setProperty('--primary-color','#ae79fa')}"""
    )
    p.wait_for_function("old=>demoCard.paint.join()!==old", arg=before[-2], timeout=6000)
    assert all(a != b for a, b in zip(before, styles(), strict=True))
    for theme in ("light", "dark", "contrast"):
        p.evaluate("theme=>demoCard.setConfig({theme,wind:false,hidden:['sites']})", theme)
        assert p.locator(".mode-" + theme).count() == 1
        assert p.locator('[data-do="wind"]').get_attribute("aria-pressed") == "false"
        assert not p.locator('[data-do="view-sites"]').count()
    p.evaluate(
        """()=>{const e=document.createElement('fire-watch-global-editor');document.body.append(e);e.hass=demoCard.h;e.setConfig({});e.addEventListener('config-changed',ev=>demoCard.setConfig(ev.detail.config))}"""
    )
    p.locator('select[name="theme"]').select_option("light")
    assert p.locator(".mode-light").count() == 1
    p.locator('[data-page="map"][data-shift="-1"]').click()
    assert p.locator("nav button").first.get_attribute("data-do") == "view-map"
    p.locator('[data-do="view-alerts"]').click()
    p.locator('[data-do="sim-heat"]').click()
    light = p.locator(".preview").evaluate("e=>getComputedStyle(e).backgroundColor")
    p.locator('select[name="theme"]').select_option("dark")
    p.locator('[data-do="view-alerts"]').click()
    p.locator('[data-do="sim-heat"]').click()
    assert light != p.locator(".preview").evaluate("e=>getComputedStyle(e).backgroundColor")
    p.close()


@pytest.mark.parametrize("width", [320, 1280])
def test_location_command(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 820}, reduced_motion="reduce")
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()
    assert p.locator(".windwave").first.is_hidden()
    for mode in ["sites", "alerts", "air", "house", "incidents"]:
        p.locator(f'[data-do="view-{mode}"]').click()
        assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    p.locator(".incident [id^=change] summary").click()
    p.locator(".incident .group summary").click()
    assert p.locator(".incident .periods div").count() == 4
    assert "17.4" in p.locator(".incident").inner_text()
    p.locator('[data-do="view-sites"]').click()
    assert p.locator(".place").count() == 2
    p.locator('[data-do="site-1"]').click()
    assert "Los_Angeles" in p.locator("#evidence").inner_text()
    p.locator('[data-do="fold"]').click()
    assert p.locator("aside").is_hidden()
    p.close()


def test_requested_layers(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()
    p.evaluate(
        """()=>{const c=document.querySelector("fire-watch-global");window.calls=[];c.d.revision=1;c.h.callWS=async m=>{calls.push(m.layer);return {revision:1,data:{}}};c.draw()}"""
    )
    p.locator('[data-do="view-timeline"]').click()
    p.locator('[data-do="view-map"]').click()
    p.locator('[data-do="scope-world"]').click()
    assert p.evaluate("calls") == ["history", "local", "atlas"]
    p.close()


def test_warning_bulletin(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.d.health.NWS={...c.d.health.MODIS};c.d.warnings=[{event:'Red Flag Warning',expires:c.now+600,headline:'Example bulletin'}];c.draw()}"""
    )
    assert p.get_by_text("Example bulletin", exact=False).first.is_visible()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.d.warnings[0].expires=c.now-1;c.draw()}"""
    )
    assert not p.get_by_text("Example bulletin", exact=False).count()
    p.close()


def test_incident_workspace(browser):
    p = browser.new_page(viewport={"width": 1160, "height": 860})
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()

    def click(key):
        p.locator(f'[data-do="{key}"]').click(timeout=5000)

    assert p.locator(".signals strong").count() == 6
    click("jump-incidents")
    click("watch-0")
    click("ack-0")
    assert "Acknowledged" in p.locator(".watchline").inner_text()
    click("pause")
    assert p.get_by_text("Advisories paused", exact=False).first.is_visible()
    click("resume")
    click("remove-0")
    assert not p.locator(".watchline").count()
    click("report-0")
    click("measure")
    for x in [115, 190]:
        p.locator(".map canvas").click(position={"x": x, "y": 170}, timeout=6000)
    assert "Straight-line distance" in p.locator(".view-map").inner_text()
    click("preset")
    click("save")
    click("in")
    click("recall")
    click("view-timeline")
    p.locator(".track input").evaluate("e=>{e.value=163;e.dispatchEvent(new Event('change'))}")
    assert "1 archived" in p.locator(".frameTime").inner_text()
    assert p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');const previous=c.base;c.draw();return !!previous&&previous===c.base}"""
    )
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.source18.muted=['12,12'];c.draw()}"""
    )
    assert "excluded from heat" in p.locator(".view-timeline").inner_text()
    p.locator(".track input").evaluate("e=>{e.value=60;e.dispatchEvent(new Event('change'))}")
    assert "No boundary snapshot" in p.locator(".frameTime").inner_text()
    click("view-system")
    assert p.locator(".coverage div").count() >= 12
    assert not errors
    p.close()


def test_stale_evidence(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.hass={...c.h,connected:false}}"""
    )
    assert "Disconnected" in p.locator(".matrix").first.inner_text()
    assert "9.6" not in p.locator(".signals").inner_text()
    assert p.locator(".modebar").count() == 0
    p.close()


@pytest.mark.parametrize("width", [360, 1180])
def test_boundary_workbench(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 850})
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto(preview().as_uri())
    p.locator(".pin").first.wait_for()

    def click(key):
        p.locator(f'[data-do="{key}"]').click(timeout=5000)

    click("view-incidents")
    assert "archived distances" in p.locator(".case").inner_text()
    click("watch-0")
    click("view-sites")
    click("follow-0-0")
    click("case-replay")
    assert "Indoor" in p.locator(".reel").inner_text()
    click("split")
    assert p.locator(".comparing .divider").is_visible()
    assert p.locator(".pin").count() == 0
    p.locator('[data-side="A"]').select_option(index=1)
    canvas = p.locator(".map canvas")
    before = canvas.evaluate("el=>el.toDataURL()")
    p.locator(".wipe").evaluate("el=>{el.value=76;el.dispatchEvent(new Event('input'))}")
    assert before != canvas.evaluate("el=>el.toDataURL()")
    assert p.locator("ha-card").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    click("split")
    p.locator(".marks button").first.click()
    click("view-air")
    assert "Forecast error" in p.locator("ha-card").inner_text()
    assert p.locator(".slots .hit").count() == 1
    click("view-alerts")
    click("sim-agency")
    assert "delivery disabled" in p.locator(".routeCards").inner_text()
    click("view-system")
    with p.expect_download() as dl:
        click("redact")
    text = dl.value.path().read_text()
    assert "saveFailures" in text and "Harbour" not in text and "sensor." not in text
    assert not errors
    p.close()


def test_returning_and_missing_readings(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.route(
        "http://localhost/**", lambda route: route.fulfill(path=preview(), content_type="text/html")
    )
    p.goto("http://localhost/")
    p.locator(".dispatch").wait_for()
    p.reload()
    assert "SINCE YOUR LAST VISIT" in p.locator(".dispatch").inner_text().upper()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.d.measurements={};c.d.archive=[];c.d.history_health=[];c.style.setProperty('--primary-text-color','#9a33ec');c.draw()}"""
    )
    assert (
        p.locator(".dispatch strong").first.evaluate("el=>getComputedStyle(el).color")
        == "rgb(154, 51, 236)"
    )
    p.locator('[data-do="view-timeline"]').click()
    assert p.locator(".reel").inner_text().count("Gap") >= 4
    p.close()


def test_linked_revision_requires_review(browser):
    p = browser.new_page()
    p.route(
        "http://localhost/**", lambda route: route.fulfill(path=preview(), content_type="text/html")
    )
    p.goto("http://localhost/?fwg=abcdef0123456789abcdef01&view=review")
    p.locator(".dispatch").wait_for()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');const d=c.h.states['sensor.pine'].attributes.fwg;d.reports[0].ref='abcdef0123456789abcdef01';d.watch={'Demo 17':{token:['Reported'],ack:false,name:'Demo'}};c.h.demo=false;c.h.user={is_admin:true};c.draw()}"""
    )
    assert p.locator('[data-do="confirmcase"]').is_visible()
    assert p.get_by_label("Place", exact=True).input_value() == "sensor.pine"
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.d.reports[0].ref='revised';c.draw()}"""
    )
    assert p.locator('[data-do="confirmcase"]').count() == 0
    assert "linked revision has changed" in p.locator(".case").inner_text()
    p.close()


@pytest.mark.parametrize("width", [320, 390, 1024, 3840])
def test_command_modes(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 900 if width < 3840 else 2160})
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto(preview().as_uri())
    p.locator(".ops7").wait_for(timeout=5000)
    assert "17.4" in p.locator(".opMetric").inner_text()
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.style.setProperty('--primary-text-color','#745bae');c.draw()}"""
    )
    assert p.locator(".opLead h2").evaluate("e=>getComputedStyle(e).color") == "rgb(116, 91, 174)"

    def click(key):
        p.locator(f'[data-do="{key}"]').click(timeout=6000)
        assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+2"), key

    click("jump-incidents")
    p.locator(".rail7 summary").click(timeout=5000)
    assert "Agency" in p.locator(".rail7").inner_text()
    click("view-map")
    click("zone-0")
    assert p.locator('[data-do="zone-0"]').get_attribute("aria-pressed") == "false"
    click("places7")
    click("view-air")
    assert "0.124" in p.locator("ha-card").inner_text()
    if width == 1024:
        assert (
            p.locator(".hourly").evaluate(
                "el=>getComputedStyle(el).gridTemplateColumns.split(' ').length"
            )
            == 12
        )
        assert p.locator(".hourly button").count() == 48
        click("hour-47")
    click("view-timeline")
    assert "Peak FRP" in p.locator("ha-card").inner_text()
    p.locator(".track input").evaluate("e=>{e.value=163;e.dispatchEvent(new Event('change'))}")
    assert p.locator(".drift7 i").count() == 64
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.settings.still=true;c.draw()}"""
    )
    assert not p.locator(".drift7").count()
    assert not errors
    p.close()


def test_analyst_review(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".ops7").wait_for(timeout=5000)
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.settings.adaptive=false;c.d.summary.repeat={'4,5':5};c.draw()}"""
    )
    assert not p.locator(".ops7").count()
    p.locator('[data-do="view-timeline"]').click()
    p.locator("[data-cell]").select_option("Industrial", timeout=5000)
    assert p.locator("[data-cell]").input_value() == "Industrial"
    p.locator('[data-do="view-alerts"]').click()
    p.locator('[data-do="sim-intelligence"]').click()
    assert "No notification sent" in p.locator(".preview").inner_text()
    p.close()


def test_partial_and_saved_labels(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".ops7").wait_for(timeout=5000)
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.d.labels={'1,2':'Review'};c.d.agency_sources=['Unavailable'];c.d.zone_counts=[0,0,0];c.draw()}"""
    )
    p.locator('[data-do="view-map"]').click()
    assert "Partial coverage" in p.locator(".zoneDeck").inner_text()
    assert "0 reports" not in p.locator(".zoneDeck").inner_text()
    p.locator('[data-do="view-timeline"]').click()
    p.get_by_text("Other saved labels", exact=False).click(timeout=4000)
    p.locator('[data-cell="1,2"]').select_option("", timeout=4000)
    assert not p.locator('[data-cell="1,2"]').count()
    p.close()


@pytest.mark.parametrize("width,lang", [(320, "pt-BR"), (768, "es"), (1280, "en-GB")])
def test_workspace8(browser, width, lang):
    p = browser.new_page(viewport={"width": width, "height": 940})
    errors = []
    p.on("pageerror", lambda err: errors.append(str(err)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator(".ops7").wait_for(timeout=5000)
    p.evaluate(
        """lang=>{const c=document.querySelector('fire-watch-global');c.h.language=lang;c.h.callService=()=>{throw Error("no delivery")};c.style.setProperty('--primary-color','#8347ae');c.draw()}""",
        lang,
    )

    def click(name):
        p.locator(f'[data-do="{name}"]').first.click(timeout=5000)
        assert p.locator("ha-card").evaluate("a=>a.scrollWidth<=a.clientWidth+1")

    click("view-timeline")
    assert p.locator(".calendar8 button").count() == 28
    assert (
        p.locator(".lab8").evaluate("el=>getComputedStyle(el).getPropertyValue('--accent').trim()")
        == "#8347ae"
    )
    assert {"pt-BR": "Histórico do local", "es": "Archivo del lugar", "en-GB": "Property archive"}[
        lang
    ].lower() in p.locator(".lab8").inner_text().lower()
    click("lab-prev")
    p.locator(".calendar8 button").first.click()
    assert "outside detailed replay" in p.locator(".lab8").inner_text()
    click("lab-today")
    p.locator(".calendar8 button").nth(26).click()
    assert p.locator(".rail8 button").count() == 24
    p.locator(".rail8 button").nth(13).click()
    click("lab-save")
    assert p.locator('.lab8 .marks button[data-do^="lab-hour-"]').count() == 1
    if lang == "en-GB":
        with p.expect_download(timeout=5000) as file:
            click("lab-export")
        report = file.value.path().read_text(encoding="utf8")
        assert '"coverage"' in report
        assert all(
            key not in report
            for key in ['"lat"', '"lon"', "Harbour Ridge", "sensor.", "mobile_app_"]
        )
    click("view-alerts")
    p.locator('[data-rule="radius"]').fill("25")
    click("lab-test")
    assert p.locator(".lab8 .scroll8").count() == 2
    click("view-air")
    assert p.locator(".lab8 article").count() == 2
    click("view-sites")
    assert p.locator(".place").count() >= 2
    assert not errors
    p.close()


def test_incident_routing_and_dst(browser):
    p = browser.new_page(viewport={"width": 390, "height": 900})
    p.goto(preview().as_uri())
    p.locator(".ops7").wait_for(timeout=5000)
    times = p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.d.zone='America/New_York';c.d.simulation=[{number:1,excluded:[],normal:{},alarm:{}}];c.d.watch={demo:{name:'Demo',token:['Reported']}};c.draw();return ['2026-11-01T05:30:00Z','2026-11-01T06:30:00Z'].map(x=>c.date(Date.parse(x)/1000))}"""
    )
    assert times[0] != times[1]
    p.locator('[data-do="view-alerts"]').click()
    p.locator(".route8 summary").click(timeout=5000)
    p.locator(".route8 select").select_option("0")
    p.locator(".route8 input[type=number]").fill("15")
    p.locator('[data-do="route8-0"]').click()
    assert p.evaluate("document.querySelector('fire-watch-global').d.watch.demo.route") == {
        "outermost": 0,
        "delay": 15,
        "numbers": [1],
    }
    p.locator('[data-do="unroute8-0"]').click()
    assert p.locator("ha-card").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    p.close()


def test_fixed_extent_and_failed_map(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".ops7").wait_for(timeout=5000)
    requests = []

    def deny(route):
        requests.append(route.request.url)
        route.abort()

    p.route("https://geo.weather.gc.ca/**", deny)
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.h.demo=false;c.d.country='CA';c.d.location={latitude:50.1234,longitude:-120.4321};c.view='air';c.draw()}"""
    )
    assert not requests
    p.locator('[data-do="lab-smoke-6"]').click(timeout=5000)
    p.get_by_text("Regional forecast or legend unavailable.", exact=False).first.wait_for(
        timeout=5000
    )
    assert all("VERSION=1.1.1&" in u for u in requests)
    assert requests and all("50.1234" not in u and "120.4321" not in u for u in requests)
    p.close()


def test_export_scope_and_context_age(browser):
    import json

    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".ops7").wait_for(timeout=5000)
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');c.view='timeline';c.d.health.Discovery={at:c.now-15000,stamp:c.now-15000,context_until:c.now+500};c.d.health.MODIS.error='offline';c.draw()}"""
    )

    def export():
        with p.expect_download(timeout=6000) as file:
            p.locator('[data-do="lab-export"]').click(timeout=5000)
        return json.loads(file.value.path().read_text(encoding="utf8"))

    assert export()["partial"]
    p.locator('[data-do="lab-prev"]').click()
    p.locator(".calendar8 button").first.click()
    data = export()
    assert data["mode"] == "summary only" and not data["satellite"] and not data["agency"]
    p.locator('[data-do="view-sites"]').click()
    assert "Discovery" not in p.locator(".place").first.inner_text()
    p.close()


@pytest.mark.parametrize("width,language", [(320, "es"), (390, "pt-BR"), (1320, "en")])
def test_briefing_wall_atlas_and_replay(browser, width, language):
    p = browser.new_page(viewport={"width": width, "height": 920})
    p.set_default_timeout(5000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda req: errors.append(req.url) if req.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator(".brief9").wait_for()
    p.evaluate(
        """language=>{const c=document.querySelector("fire-watch-global"); c.h.language=language;c.h.callService=()=>{throw Error("service")};c.style.setProperty("--primary-color","#b45128");c.draw()}""",
        language,
    )

    def click(name):
        p.locator(f'[data-do="{name}"]').first.click()
        assert p.locator("ha-card").evaluate("a=>a.scrollWidth<=a.clientWidth+1")

    click("nine-wall")
    assert p.locator(".screen9 .tiles9 button").count() == 4
    assert p.locator(".ops7").is_visible()
    assert (
        p.locator(".screen9").evaluate("a=>getComputedStyle(a).getPropertyValue('--accent').trim()")
        == "#b45128"
    )
    click("view9-air")
    assert not p.locator(".screen9").count()
    assert p.locator(".tiles9>div").count() == 4
    click("view-system")
    click("nine-layer-smoke")
    p.locator(".country9").select_option("BR")
    assert p.locator(".picked9").get_attribute("data-land") == "BR"
    assert p.locator(".atlas9 .yes9").count() == 3
    click("view-house")
    assert p.locator(".rooms9 article").count() > 0
    click("view-incidents")
    click("nine-time-6")
    click("nine-sync")
    assert p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global');return c.view==='timeline'&&Math.abs(c.now-c.cursor-21600)<3600}"""
    )
    click("view-alerts")
    click("nine-replay")
    assert "Demo 17" in p.locator("ha-card").inner_text()
    assert not errors
    p.close()


@pytest.mark.parametrize(
    "width,lang", [(320, "en-GB"), (390, "es"), (768, "pt-BR"), (1440, "en-GB")]
)
def test_stable_ui(browser, width, lang):
    p = browser.new_page(viewport={"width": width, "height": 970}, reduced_motion="reduce")
    p.set_default_timeout(7000)
    p.clock.set_fixed_time("2026-12-20T10:15:00Z")
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda req: errors.append(req.url) if req.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator(".focus10").wait_for()
    p.evaluate(
        """lang=>{window.c10=document.querySelector('fire-watch-global'); c10.h.language=lang; c10.h.callService=()=>{throw Error('no calls')};c10.draw()}""",
        lang,
    )

    def click(name):
        p.locator('[data-do="' + name + '"]').first.click()
        assert p.locator("ha-card").evaluate("a=>a.scrollWidth<=a.clientWidth+1"), name

    click("ten-why")
    assert p.locator(".why10 article").count() >= 5
    p.evaluate(
        """()=>{c10.style.setProperty('--primary-color','#792347');c10.style.setProperty('--ha-card-background','#efefdf');c10.style.setProperty('--primary-text-color','#260024');}"""
    )
    # The theme observer replaces the card. Read both styles from the same
    # connected tree after the observer has applied the new palette.
    p.wait_for_function(
        """()=> {
            const card = c10.shadowRoot.querySelector('ha-card');
            return c10.stamp === c10.themeStamp() && card?.isConnected &&
                getComputedStyle(card.querySelector('.focus10')).color === 'rgb(38, 0, 36)' &&
                getComputedStyle(card).backgroundColor === 'rgb(239, 239, 223)';
        }"""
    )
    assert p.locator(".ribbon10 button").count() == 48
    click("ten-hour-4")
    assert p.evaluate("c10.hour===4&&c10.view==='air'")
    click("view-overview")
    click("ten-prev")
    assert p.locator(".film10").is_visible()
    before = p.evaluate("c10.cursor")
    click("ten-theatre")
    assert p.locator(".theatre10 .map").is_visible()
    click("ten-prev")
    assert p.evaluate("c10.cursor") < before
    click("ten-next")
    assert p.evaluate("c10.cursor") == before
    click("ten-theatre")
    click("live")
    click("view-map")
    p.locator("#opacity10 summary").click()
    p.locator('[data-alpha="0"]').evaluate(
        "el=>{el.value=45;el.dispatchEvent(new Event('change'))}"
    )
    click("ten-store")
    assert p.locator(".pin").first.evaluate("e=>e.style.opacity") == "0.45"
    p.evaluate("c10.setConfig({view:'map'})")
    assert p.evaluate("c10.alpha10[0]") == 45
    if not p.locator("#opacity10").evaluate("e=>e.open"):
        p.locator("#opacity10 summary").click()
    click("ten-reset")
    assert p.evaluate("c10.alpha10[0]") == 100
    click("view-incidents")
    p.locator("#life10 summary").click()
    assert (
        "17.4" in p.locator("#life10").inner_text() or "17,4" in p.locator("#life10").inner_text()
    )
    click("view-house")
    assert p.locator(".rooms9 .spark10").count() == 3
    p.evaluate("c10.setConfig({layout:'compact',theme:'contrast'})")
    assert p.locator(".compact10.mode-contrast .hero10").is_visible()
    p.evaluate("c10.hass={...c10.h,connected:false}")
    assert p.locator(".level-incomplete").is_visible()
    assert not errors
    p.close()


def test_theme_visual_comparison(browser):
    page = browser.new_page(viewport={"width": 1100, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(8000)
    page.clock.set_fixed_time("2026-12-20T10:15:00Z")
    page.goto(preview().as_uri())
    hero = page.locator(".hero10")
    hero.wait_for()

    def capture(color, ink):
        page.evaluate(
            """([color,ink])=>{const c=document.querySelector('fire-watch-global');c.style.setProperty('--ha-card-background',color);c.style.setProperty('--primary-text-color',ink);c.draw()}""",
            [color, ink],
        )
        return hero.screenshot(animations="disabled")

    day = capture("#ffffff", "#152037")
    night = capture("#152037", "#ffffff")
    assert day != night
    # Compare pixels in this engine. Anti-aliasing can change on a second paint.
    from base64 import b64encode

    restored = capture("#ffffff", "#152037")
    light_change, roundtrip = page.evaluate(
        """async images=>{
      const data=await Promise.all(images.map(async url=>{
        const img=new Image();img.src=url;await img.decode();
        const canvas=document.createElement('canvas');canvas.width=img.width;canvas.height=img.height;
        const ctx=canvas.getContext('2d');ctx.drawImage(img,0,0);
        return ctx.getImageData(0,0,img.width,img.height).data;
      }));
      return data.slice(1).map(buf=>{
        if(buf.length!==data[0].length)return 1;
        let diff=0;for(let i=0;i<buf.length;i+=4)if(Math.abs(buf[i]-data[0][i])>20)diff++;
        return 4*diff/buf.length
      })
    }""",
        ["data:image/png;base64," + b64encode(image).decode() for image in (day, night, restored)],
    )
    assert light_change > 0.5 and roundtrip < 0.02
    page.close()


@pytest.mark.parametrize("width", [340, 1250])
def test_investigation_and_replay(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 920}, reduced_motion="reduce")
    p.set_default_timeout(6000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto(preview().as_uri())
    p.locator(".screen11").wait_for()
    p.evaluate("window.g=document.querySelector('fire-watch-global')")

    def click(key):
        p.locator(f'[data-do="{key}"]').first.click()
        assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1"), key

    click("eleven-explain")
    assert "Check marks" in p.locator("ha-card").inner_text()
    click("eleven-last")
    assert p.evaluate("g.cursor<g.now && g.view==='timeline'")
    click("eleven-compare")
    click("eleven-back")
    assert p.locator("#chapters11 .spark10").count() == 3
    click("eleven-bookmark")
    click("eleven-pause")
    assert p.evaluate("g.pause11")
    click("view-house")
    p.locator(".entry11 input").first.fill("<em>Journal</em>")
    click("eleven-note-0-1")
    assert p.locator(".entry11 input").first.input_value() == "<em>Journal</em>"
    p.locator("#search11").fill("absent")
    click("eleven-find")
    assert not p.locator(".entry11").count()
    click("view-map")
    click("eleven-wind-3")
    assert p.evaluate("g.wind11===3")
    assert not p.locator(".drift7").count()
    p.locator("#areas11 summary").click()
    click("eleven-measure")
    p.evaluate(
        "()=>{g.line=[[g.d.location.latitude,g.d.location.longitude],[1,1]];g.radius11=1.2;g.draw()}"
    )
    click("eleven-mask")
    assert p.evaluate("Object.keys(g.d.masks).length") == 1
    click("view-sites")
    click("eleven-sort")
    click("view-system")
    click("eleven-check")
    assert "cache hits" in p.locator("ha-card").inner_text()
    p.evaluate(
        "g.setConfig({height:'tall',theme:'contrast',rate:'4',mapFirst:false,graph:'6',dense:true})"
    )
    assert p.locator(".mode-contrast.tall11.dense11").count() == 1
    assert p.evaluate("g.speed") == 4
    assert not errors
    p.close()


@pytest.mark.parametrize("width", [360, 1280])
def test_v12_theme_replay_and_analytics(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 900})
    p.set_default_timeout(8500)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator(".out12").wait_for()
    p.evaluate("window.app12=document.querySelector('fire-watch-global')")

    def tap(key):
        p.locator(f'[data-do="{key}"]').first.click()
        assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1")

    assert p.locator(".bars12 button").count() == 24
    tap("twelve-hour-2")
    assert p.evaluate("app12.view==='air' && app12.hour===2")
    tap("view-house")
    assert "Study purifier" in p.locator("ha-card").inner_text()
    tap("view-timeline")
    p.evaluate("()=>{app12.d.points.forEach(p=>p.received=app12.now);app12.seek(app12.now-7200)}")
    assert p.evaluate("app12.points.length>0")
    tap("twelve-known")
    assert p.evaluate("app12.points.length===0")
    tap("twelve-known")
    tap("twelve-start")
    tap("eleven-compare")
    tap("eleven-forward")
    assert p.locator(".compare12 svg").count() == 2
    tap("twelve-end")
    tap("twelve-range")
    p.wait_for_function("app12.player===null && app12.cursor===app12.end12")
    tap("view-overview")
    p.evaluate(
        """()=>{app12.style.setProperty('--ha-card-background','#fdf6e3');app12.style.setProperty('--primary-text-color','#073642');app12.setConfig({widgets:['stats','body'],rate:'16'})}"""
    )
    assert p.locator(".out12").evaluate("e=>getComputedStyle(e).color") == "rgb(7, 54, 66)"
    assert p.evaluate("app12.speed===16")
    assert p.locator(".stats").evaluate(
        "e=>!!(e.compareDocumentPosition(e.getRootNode().querySelector('.body'))&4)"
    )
    p.locator('[data-do="twelve-hour-1"]').focus()
    p.keyboard.press("Enter")
    assert p.evaluate("app12.view==='air'")
    assert not errors
    p.close()


def test_v12_editor_and_group_isolation(browser):
    p = browser.new_page()
    p.set_default_timeout(6000)
    p.goto(preview().as_uri())
    p.locator(".out12").wait_for()
    p.evaluate(
        """()=>{const app=document.querySelector('fire-watch-global');const e=app.constructor.getConfigElement();document.body.prepend(e);e.hass=app.h;e.setConfig({});e.addEventListener('config-changed',evt=>window.cfg=evt.detail.config)}"""
    )
    p.locator("[data-widget=hero10] [data-offset='-1']").click()
    assert p.evaluate("window.cfg.widgets[0]") == "hero10"
    p.close()


def test_v12_archive_requires_opt_in_and_falls_back(browser):
    p = browser.new_page()
    p.set_default_timeout(7500)
    urls = []

    def blocked(route):
        urls.append(route.request.url)
        route.abort()

    p.route("**/*", blocked)
    p.route(
        "https://global.test/",
        lambda r: r.fulfill(content_type="text/html; charset=utf-8", body=preview().read_bytes()),
    )
    p.goto("https://global.test/")
    p.locator(".out12").wait_for()
    p.evaluate(
        """()=>{window.g12=document.querySelector('fire-watch-global');g12.h.demo=false;g12.action('view-map')}"""
    )
    picker = p.locator("#archive12")
    assert picker.input_value() == "2025-09-01"
    picker.fill("2025-08-31")
    picker.dispatch_event("change")
    assert not urls
    p.locator('[data-do="twelve-image"]').click()
    p.wait_for_function("g12.tileError&&!g12.tiles&&!g12.image12")
    assert urls and all("gibs.earthdata.nasa.gov/" in url and "/2025-08-31/" in url for url in urls)
    p.close()


def test_receipt_chapters(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator(".out12").wait_for()
    p.evaluate("""()=>{
        const c=document.querySelector("fire-watch-global");
        const a=c.d.points[0];
        c.d.points=[{...a,group:"A",t:c.now-800,received:c.now-100,source:"late"},
                    {...a,group:"A",t:c.now-700,received:c.now-500,source:"first"},
                    {...a,group:"B",t:c.now-600,received:undefined},
                    {...a,group:"B",t:c.now-550,received:c.now-400,source:"second"}];
        c.known12=true;c.action("view-timeline")
    }""")
    names = p.locator("#chapters11 button.heat").all_text_contents()
    assert len(names) == 2 and "second" in names[0] and "first" in names[1]
    p.close()


@pytest.mark.parametrize("width", [320, 390, 1440])
def test_thirteen_dashboard(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 950}, reduced_motion="reduce")
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda req: errors.append(req.url) if req.url.startswith("http") else None)
    p.set_default_timeout(7500)
    p.goto(preview().as_uri())
    p.locator(".pulse13").wait_for()
    p.evaluate("window.c13=document.querySelector('fire-watch-global')")

    def click(key):
        p.locator(f'[data-do="{key}"]').first.click()
        assert p.locator("ha-card").evaluate("a=>a.scrollWidth<=a.clientWidth+1"), key

    click("view-system")
    assert p.locator("#regions13 a").count() == 6
    click("view-map")
    p.locator("#wind13").select_option("36")
    assert p.evaluate("c13.wind11===36 && c13.corridor")
    click("view-overview")
    click("v13-day2")
    click("twelve-hour-36")
    assert p.evaluate("c13.hour===36 && c13.view==='air'")
    assert "Mean absolute error" in p.locator(".panel13").first.inner_text()
    click("view-overview")
    click("v13-open-house")
    click("v13-rise")
    click("v13-guide1")
    click("v13-guide2")
    assert "mapped readings current" in p.locator("ha-card").inner_text()
    click("view-timeline")
    click("eleven-back")
    click("eleven-compare")
    assert p.locator(".compare12 svg path").count() >= 4
    p.evaluate(
        """()=>{const a=c13.shadowRoot.querySelector('[data-stamp13="0"]');a.value=new Date((c13.now-10800)*1000).toISOString().slice(0,16);a.dispatchEvent(new Event('change'))}"""
    )
    assert p.evaluate("Math.abs(c13.now-c13.compare11-10800)<61")
    click("live")
    click("view-incidents")
    click("watch-0")
    click("view-alerts")
    p.locator("[data-remind13]").select_option("3")
    assert p.evaluate("c13.d.watch['Demo 17'].hours===3")
    click("view-incidents")
    assert p.locator("#case13").count() == 1
    click("view-sites")
    assert "Compare monitored places" in p.locator("ha-card").inner_text()
    click("view-overview")
    for bg, fg in [("#131017", "#faf4fc"), ("#f8f4ec", "#121511"), ("#000000", "#ffffff")]:
        p.evaluate(
            """([bg,fg])=>{c13.style.setProperty('--ha-card-background',bg);c13.style.setProperty('--primary-text-color',fg)}""",
            [bg, fg],
        )
        p.wait_for_function(
            """()=>{const card=c13.shadowRoot.querySelector("ha-card");return c13.stamp===c13.themeStamp()&&getComputedStyle(card.querySelector('.pulse13 strong')).color===getComputedStyle(card).color}"""
        )
    assert not errors
    p.close()


@pytest.mark.parametrize("width", [320, 390, 1440])
def test_fourteen_history_and_layouts(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940}, reduced_motion="reduce")
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.set_default_timeout(6500)
    p.goto(preview().as_uri())
    p.locator(".out12").wait_for()
    p.evaluate("window.c14=document.querySelector('fire-watch-global')")

    def click(k):
        p.locator(f'[data-do="{k}"]').first.click()
        assert p.locator("ha-card").evaluate("a=>a.scrollWidth<=a.clientWidth+1"), k

    click("v14-air")
    assert p.locator(".band14").count() == 3
    assert p.locator(".leads14 article").count() == 6
    for bg, fg in [("#040607", "#f0f0f0"), ("#ffffff", "#141414")]:
        p.evaluate(
            "([b,f])=>{c14.style.setProperty('--ha-card-background',b);c14.style.setProperty('--primary-text-color',f)}",
            [bg, fg],
        )
        p.wait_for_function(
            """()=>{const a=c14.shadowRoot.querySelector("ha-card");return c14.stamp===c14.themeStamp()&&getComputedStyle(a.querySelector('.journey14 strong')).color===getComputedStyle(a).color}"""
        )
    click("view-house")
    assert "43 Wh" in p.locator(".journey14").first.inner_text()
    click("view-alerts")
    assert "Preview only" in p.locator(".journey14").first.inner_text()
    click("v14-incidents")
    click("watch-0")
    click("view-alerts")
    p.locator("[data-escalate14]").select_option("15")
    assert p.evaluate("c14.d.watch['Demo 17'].escalate===15")
    click("v14-incidents")
    assert "coast17" in p.locator("ha-card").inner_text()
    click("view-timeline")
    click("eleven-back")
    assert "Forecast · extended" in p.locator(".at14").inner_text()
    assert "Forecast · earlier" not in p.locator(".at14").inner_text()
    click("live")
    click("view-overview")
    p.evaluate(
        """()=>{const e=c14.constructor.getConfigElement();document.body.prepend(e);e.hass=c14.h;e.setConfig({});e.addEventListener('config-changed',evt=>window.cfg=evt.detail.config)}"""
    )
    p.locator("[data-size14=stats]").select_option("3")
    p.locator("[data-mobile14='1'][data-step='-1']").click()
    p.locator("[data-save14=A]").click()
    p.locator("[data-size14=stats]").select_option("6")
    p.locator("[data-use14=A]").click()
    assert p.evaluate("cfg.sizes.stats===3 && cfg.mobileWidgets[0]==='hero10'")
    p.locator("[data-size14=body]").select_option("2")
    p.locator("[data-size14=hero10]").select_option("2")
    p.evaluate("c14.setConfig({...c14.settings,...cfg}); c14.draw()")
    assert p.locator(".widgets14").evaluate(
        "(el,k)=>el.firstElementChild.dataset.panel14===k", "hero10" if width < 641 else "body"
    )
    assert p.locator("ha-card").evaluate("a=>a.scrollWidth<=a.clientWidth+1")
    assert p.locator(".widgets14 .map").evaluate("e=>e.clientWidth>255")
    assert p.locator(".widgets14 .hero10").evaluate(
        "e=>getComputedStyle(e).gridTemplateColumns.split(' ').length===1"
    )
    assert not errors
    p.close()


def test_visible_revision_and_separate_automation(browser):
    p = browser.new_page()
    p.set_default_timeout(6000)
    p.goto(preview().as_uri())
    p.locator(".out12").wait_for()
    p.evaluate("""()=>{const c=document.querySelector("fire-watch-global"),s=c.d.story;
    s.changes.push({...s.changes.at(-1),id:"other",kinds:["withdrawn"]});s.history.push([c.now-120,"Trigger","wind_variable"]);c.draw()}""")
    assert "earlier" in p.locator("[data-do=v14-air]").inner_text()
    p.locator("[data-do=view-timeline]").click()
    v = p.locator(".at14").inner_text()
    assert "fan 1" in v.split("Automation")[0]
    assert "wind variable" in v.split("Automation")[1]
    p.close()


@pytest.mark.parametrize("width", [320, 390, 640, 768, 1024, 1280, 1600, 1920, 2560])
def test_field15(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940}, reduced_motion="reduce")
    p.set_default_timeout(8500)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator("#space15").wait_for()
    p.evaluate("window.x15=document.querySelector('fire-watch-global')")
    for page in ["air", "house", "incidents", "sites", "map", "timeline", "overview"]:
        p.locator("#space15").select_option(page)
        assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1"), page
        if page == "air":
            p.locator(".cal15 button:enabled").first.click()
            assert p.locator(".flow15 rect").count() == 24
            assert p.locator(".cal15 [aria-pressed=true]").count() == 1
        if page == "house":
            assert "Household readiness" in p.locator("ha-card").inner_text()
        if page == "sites":
            assert p.locator("#globe15").evaluate(
                "e=>Math.abs(e.clientWidth-2*e.clientHeight)<3 && getComputedStyle(e).position==='static'"
            )
            p.locator("#rank15").select_option("Equipment")
            assert p.locator("[data-place15]").count() >= 2
        if page == "map":
            p.locator("#sketch15").click()
            p.locator("#zone15").fill("North")
            p.evaluate("x15.sketch15.ring=[[-1,2],[1,2],[0,1]];x15.draw()")
            p.locator("#undo15").click()
            assert p.locator("#finish15").is_disabled()
            p.locator("#sketch15").click()
        if page == "timeline":
            assert p.locator("#summary15").count() == 1
    assert not errors
    p.close()


@pytest.mark.parametrize("width", [320, 720, 1440])
def test_workspace15(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940})
    p.set_default_timeout(7500)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto(preview().as_uri())
    p.locator("#space15").wait_for()
    p.evaluate(
        """()=>{const x=window.card15=document.querySelector('fire-watch-global'),editor=x.constructor.getConfigElement();document.body.prepend(editor);editor.hass=x.h;editor.setConfig({});editor.addEventListener('config-changed',ev=>x.setConfig(ev.detail.config))}"""
    )
    p.locator("#name15").fill("House watch")
    p.locator("[data-show15=body]").uncheck()
    p.locator("#save15").click()
    p.locator("#space15").select_option(label="House watch")
    assert p.locator(".body").first.is_hidden()
    p.locator("#space15").select_option("overview")
    assert p.locator(".body").first.is_visible()
    assert not errors
    p.close()


def test_geojson15(browser):
    p = browser.new_page(viewport={"width": 1400, "height": 920})
    p.set_default_timeout(6500)
    p.goto(preview().as_uri())
    p.locator("#space15").select_option("map")
    p.locator("#sketch15").click()
    p.locator("#zone15").fill("Valley")
    canvas = p.locator(".map canvas:visible").first
    canvas.wait_for()
    canvas.scroll_into_view_if_needed()
    for dx, dy in [(-40, -35), (25, -26), (32, 43)]:
        box = canvas.bounding_box()
        canvas.click(position={"x": box["width"] / 2 + dx, "y": box["height"] / 2 + dy}, force=True)
    p.locator("#finish15").click()
    assert "Valley" in p.locator(".zones15").inner_text()
    with p.expect_download() as result:
        p.locator("#export15").click()
    path = result.value.path()
    p.locator("[data-remove15]").click()
    p.locator("[data-remove15]").click()
    p.locator("#file15").set_input_files(str(path))
    p.locator("#finish15").click()
    assert "Valley" in p.locator(".zones15").inner_text()
    p.close()


def test_live_calendar151(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator("#space15").select_option("air")
    p.evaluate(
        """()=>{const x=document.querySelector('fire-watch-global'),d=x.d;d.studio.date=Object.keys(d.log15.days).sort().at(-1);d.studio.today={...d.log15.days[d.studio.date],minutes:537};x.draw()}"""
    )
    assert "537 min" in p.locator(".calwrap15").inner_text()
    p.close()


@pytest.mark.parametrize(
    "width", [320, 360, 390, 480, 600, 768, 960, 1024, 1200, 1366, 1600, 1920, 2560, 3440, 3840]
)
def test_command16(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940}, reduced_motion="reduce")
    p.set_default_timeout(9500)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator("#mode16").select_option("map")
    assert p.locator(".bars16 button").count() == 48
    p.evaluate("window.x16=document.querySelector('fire-watch-global')")
    p.evaluate(
        "x16.style.setProperty('--ha-card-background','#342316');x16.style.setProperty('--primary-text-color','#fffdfa');x16.draw()"
    )
    assert (
        p.locator(".command16").evaluate(
            "el=>getComputedStyle(el).getPropertyValue('--ha-card-background').trim()"
        )
        == "#342316"
    )
    assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    p.locator("#open16").click()
    assert p.locator(".flow16 button").count() == 48
    p.locator('[data-wind16="47"]').click()
    assert p.evaluate("x16.wind11") == 47
    p.locator("#windstop16").click()
    p.locator("#density16").select_option("2")
    assert p.evaluate("x16.density16===2")
    assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    assert not errors
    p.close()


def test_wind_timer16(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator("#space15").select_option("map")
    p.locator("#windplay16").click()
    p.wait_for_function("document.querySelector('fire-watch-global').wind11>=1", timeout=8000)
    p.locator("#space15").select_option("house")
    assert p.evaluate("!document.querySelector('fire-watch-global').clock16")
    p.close()


@pytest.mark.parametrize("kind", ["arrival16", "alarm", "official", "escalated", "restored16"])
def test_rehearsal16(browser, kind):
    p = browser.new_page(viewport={"width": 370, "height": 800})
    p.goto(preview().as_uri())
    p.locator("#space15").select_option("overview")
    p.evaluate(
        """()=>{window.n16=0;const x=document.querySelector('fire-watch-global');x.h.callService=()=>n16++;x.d.simulation=[{number:1,excluded:[],normal:{},alarm:{}}];x.d.policy={quiet:[20,6],intelligent:true};x.d.lens.override=false}"""
    )
    p.locator('[data-do="view-alerts"]').click()
    p.locator("#drill16").select_option(kind)
    p.locator("#hour16").select_option("22")
    text = p.locator("#drill16").locator("xpath=ancestor::section").first.inner_text()
    assert "no delivery" in text and ("Quiet hours" in text or "Rule off" in text)
    assert p.evaluate("n16") == 0
    p.close()


def test_edit16(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator("#space15").select_option("map")
    p.locator("#sketch15").click()
    p.locator("#zone15").fill("Reserve")
    p.evaluate(
        """()=>{const x=document.querySelector('fire-watch-global'),{longitude:a,latitude:b}=x.d.location;x.sketch15.ring=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>[a+i*.01,b+j*.01]);x.draw()}"""
    )
    p.locator("#tone16").select_option("2")
    p.locator("#hold16").fill("12")
    p.locator("#hole16").click()
    p.evaluate(
        """()=>{const x=document.querySelector('fire-watch-global'),{longitude:a,latitude:b}=x.d.location;x.sketch15.holes[0]=[[-1,-1],[1,-1],[1,1]].map(([i,j])=>[a+i*.005,b+j*.005]);x.draw()}"""
    )
    p.locator("#hole16").click()
    p.locator("#finish15").click()
    p.locator("[data-edit16]").last.click()
    assert p.locator("#tone16").input_value() == "2" and p.locator("#hold16").input_value() == "12"
    p.locator("#drop16").click()
    p.locator("#finish15").click()
    p.locator("[data-copy16]").last.click()
    p.locator("#finish15").click()
    assert "Reserve copy" in p.locator(".zones15").inner_text()
    p.close()


def test_synced16(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator("#space15").select_option("timeline")
    p.locator("[data-jump16]:enabled").first.click()
    assert p.locator(".lane16").count() == 6
    assert p.evaluate("!!document.querySelector('fire-watch-global').cursor")
    p.close()


@pytest.mark.parametrize("mode", ["air", "map", "incidents", "house", "auto"])
def test_alarm161(browser, mode):
    p = browser.new_page(viewport={"width": 390, "height": 810})
    p.goto(preview().as_uri())
    p.locator("#mode16").select_option(mode)
    p.evaluate(
        """()=>{const c=window.g=document.querySelector('fire-watch-global'); c.d.focus.equipment=[{name:'Mock',kind:'smoke',status:'alarm'}];c.draw()}"""
    )
    assert p.locator(".command16 h2").inner_text() == "Detector alarm"
    p.locator("#open16").click()
    assert p.evaluate("g.view") == "house"
    p.close()


@pytest.mark.parametrize("width", [320, 390, 768, 1366, 1920, 2560, 3840, 5120])
def test_navigation17(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 970}, reduced_motion="reduce")
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator(".metrics17").wait_for(timeout=8000)
    assert p.locator(".prime17 button").count() == 5
    assert p.locator(".more17 button").count() == 4
    assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    p.locator('[data-go17="air"]').focus()
    p.keyboard.press("Enter")
    assert "Outdoor cross-check" in p.locator(".panel17").inner_text()
    assert p.locator(".range17").count() == 2
    assert not errors
    p.close()


@pytest.mark.parametrize("stage", range(4))
def test_house17(browser, stage):
    p = browser.new_page(viewport={"width": 370, "height": 850})
    p.goto(preview().as_uri())
    p.locator('[data-do="view-house"]').click()
    p.locator(f'[data-step17="{stage}"]').click()
    assert p.locator(f'[data-step17="{stage}"]').get_attribute("aria-pressed") == "true"
    assert ["mapped inputs", "180 s", "reporting hours", "Observation period"][stage] in p.locator(
        ".panel17"
    ).inner_text()
    assert p.locator("ha-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    p.close()


@pytest.mark.parametrize("days", [1, 7, 30, 90])
def test_compare17(browser, days):
    p = browser.new_page(reduced_motion="reduce")
    p.goto(preview().as_uri())
    p.locator('[data-do="view-map"]').click()
    p.locator("#compare17").select_option(str(days))
    assert p.locator("#density16").input_value() == "1"
    assert ("no matching history" in p.locator("#legend17").inner_text()) == (days != 7)
    p.locator("#density16").select_option("0")
    assert p.locator("#compare17").input_value() == "0"
    p.close()


@pytest.mark.parametrize("step", [5, 15, 30, 60, 120])
def test_annotations17(browser, step):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator('[data-do="view-timeline"]').click()
    p.locator("#interval17").select_option(str(step))
    p.locator("#note17").fill("<b>Field note</b>")
    p.locator("#save17").click()
    assert "<b>Field note</b>" in p.locator(".panel17").inner_text()
    assert p.locator("#interval17").input_value() == str(step)
    p.locator("#clear17").click()
    assert not p.locator("#clear17").count()
    p.close()


def test_review17(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator('[data-do="view-incidents"]').click()
    p.locator(".panel17 summary").click()
    p.locator("#site17-0").select_option("Industrial")
    p.locator('[data-site17="0"]').click()
    assert p.locator("#site17-0").input_value() == "Industrial"
    p.locator('[data-do="view-system"]').click()
    assert "Example pass" in p.locator(".panel17").inner_text()
    p.close()


def test_offline17(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.evaluate(
        "()=>{const c=document.querySelector('fire-watch-global');c.hass={...c.h,connected:false}}"
    )
    assert not p.locator(".metrics17").count()
    p.locator('[data-do="view-air"]').click()
    assert not p.locator(".range17").count()
    p.close()


def test_trial17(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator('[data-do="view-alerts"]').click()
    p.locator("#trial17").select_option("night")
    p.locator('[data-do="nine-replay"]').click()
    assert "quiet exception" in p.locator("#estimate17").inner_text()
    p.close()


def test_dock17(browser):
    p = browser.new_page(viewport={"width": 390, "height": 870}, reduced_motion="reduce")
    p.goto(preview().as_uri())
    p.locator('[data-dock17="map"]').click(timeout=12000)
    assert p.locator(".flow17").count() == 1
    assert p.locator(".flow17 path").evaluate("e=>getComputedStyle(e).animationName") == "none"
    p.locator('[data-do="wind"]').click()
    assert not p.locator(".flow17").count()
    p.close()


def test_trial_inner17(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.evaluate(
        """()=>{const c=document.querySelector('fire-watch-global'); c.d.policy={quiet:[22,5],intelligent:true};c.d.simulation=[false,true].map((v,i)=>({number:i+1,excluded:[],night17:v,inner17:'Eligible',normal:{},alarm:{}}))}"""
    )
    p.locator('[data-do="view-alerts"]').click()
    p.locator("#drill16").select_option("inner17")
    p.locator("#hour16").select_option("23")
    assert p.locator("#drill16").locator("xpath=ancestor::section").first.locator(
        "article strong"
    ).all_inner_texts() == ["Quiet hours", "Eligible"]
    p.close()


@pytest.mark.parametrize("view", ["map", "timeline"])
def test_deferred_ha_card(browser, view):
    p = browser.new_page(viewport={"width": 1280, "height": 740})
    p.add_init_script("""customElements.define('ha-card',class extends HTMLElement{
      constructor(){super();this.attachShadow({mode:'open'})}
      connectedCallback(){queueMicrotask(()=>this.shadowRoot.innerHTML='<slot></slot>')}
    })""")
    p.goto(preview().as_uri())
    p.locator(f'[data-do="view-{view}"]').click()
    p.locator(".pin").first.wait_for(timeout=5000)
    m = p.locator(".map canvas").first
    assert m.evaluate(
        "c=>c.width>=c.clientWidth && c.getContext('2d').getImageData(5,5,1,1).data[3]>0"
    )
    m.evaluate("c=>c.scrollIntoView({block:'center'})")
    y = p.evaluate("scrollY")
    p.locator('[data-do="rings"]').click()
    p.locator(".pin").first.wait_for(timeout=5000)
    assert y > 0 and abs(p.evaluate("scrollY") - y) < 4
    p.close()


@pytest.mark.parametrize("width", [320, 390, 640, 1280])
def test_home18(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940}, reduced_motion="reduce")
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator(".brief18").wait_for(timeout=6000)
    assert "alerts off" in p.locator(".band18").inner_text()
    p.evaluate("""()=>{window.ctl=document.querySelector('fire-watch-global');
      ctl.style.setProperty('--primary-color','#087f74');
      ctl.style.setProperty('--primary-text-color','#223344');ctl.draw()}""")
    assert p.locator(".brief18").evaluate("e=>getComputedStyle(e).color") == "rgb(34, 51, 68)"
    if width == 640:
        p.evaluate("document.body.style.zoom='200%'")
    p.locator("[data-route18]").focus()
    p.keyboard.press("Enter")
    assert p.locator(".view-incidents").count()
    for view in ("map", "timeline", "air", "alerts", "system", "house", "sites"):
        p.locator(f'[data-do="view-{view}"]').click(timeout=10000)
        assert p.locator("ha-card").evaluate("a=>a.scrollWidth<=a.clientWidth+1"), view
        assert "alerts off" in p.locator(".band18").inner_text()
        if view == "map":
            if width <= 390:
                assert (
                    p.locator(".map").bounding_box()["y"]
                    < p.locator("#opacity10").bounding_box()["y"]
                )
            p.locator("#grid18 summary").click()
            p.locator(".cells18 .gap18").first.wait_for(state="visible", timeout=6000)
            assert p.locator("[data-cell18]").count() == 121
            assert p.locator(".cells18 .gap18").count() > 0
            p.locator("[data-cell18='0']").click()
            assert "Cell 1 " in p.locator("#explain18").inner_text()
        if view == "air":
            assert p.locator(".axis18").count() == 2
            assert "path lost" in p.locator(".review18").first.inner_text()
        if view == "system":
            p.locator("#redacted18 summary").click()
            raw = p.locator("#redacted18 pre").inner_text()
            assert "requests" in raw and "Harbour" not in raw and "lat" not in raw
    assert not errors
    p.close()


def test_received18(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.locator('[data-do="view-timeline"]').click()
    p.evaluate("""()=>{const c=window.ctl=document.querySelector("fire-watch-global"),t=c.now-7200;
        c.source18.points=[{...c.d.points[0],t:t-300,received:t+60}];
        c.source18.archive=[{t:t-300,received:t+60,wind_direction_10m:172}];
        c.seek(t)}""")

    def report():
        import json

        return json.loads(p.locator("#redacted18 pre").text_content())

    assert report()["heat"] == 1 and report()["wind"] == 172
    p.locator("#basis18").click()
    assert report()["heat"] == 0 and report()["wind"] is None
    p.locator("#pin18").click()
    assert p.locator("[data-at18]").count() == 1
    p.evaluate("""()=>{ctl.h.user={id:"second",is_admin:true};ctl.draw()}""")
    assert p.locator("[data-at18]").count() == 0
    p.close()


def test_coverage181(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.evaluate(
        """()=>{const c=card,d=c.d;d.points=[];d.reports=[];d.alarms=[];d.pulse.nearest=null;d.pulse.gaps=['Satellite coverage'];c.draw()}"""
    )
    assert "coverage incomplete" in p.locator(".brief18").inner_text()
    p.evaluate(
        """()=>{const c=card;c.d.alarms=['binary_sensor.test'];c.h.states['binary_sensor.test']={state:'on',attributes:{device_class:'smoke'},last_updated:new Date().toISOString()};c.h.connected=false;c.draw()}"""
    )
    for sel in (".brief18", ".band18"):
        assert "Last known alarm" in p.locator(sel).inner_text()
    p.evaluate("card.seek(card.now-400)")
    assert "Disconnected" in p.locator(".band18").inner_text()
    p.close()


def test_snapshots181(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    assert p.evaluate("""()=>{
      const t=card.now-7200,a={id:'x',agency:'A',seen:t+100,date:t+80,out:true,status:'resolved',history:[[t-100,'open',1],[t+100,'resolved',2]]};
      const d={reports:[a],points:[{t:t-330,received:t+200,frp:3,before:{t:t-330,received:t+60,frp:2},editions:[{t:t-330,received:t-60,frp:1}]}],measurements:{indoor:[[t-100,55]]},receipts18:{indoor:{[t-100]:t+90}},brief18:{agencies:[[t-100,'A','x',t-120,'open',false,false,null,[],1],[t+100,'A','x',t+80,'resolved',true,false,null,[],2]]}};
      const snap=snapshot18(d,t,true), c={d:snapshot18(d,t+120,true),source18:d,known12:true};
      return [frame17(c,t).indoor,frame17(c,t+110).indoor,snap.reports[0].status,snap.reports[0].out,snapshot18(d,t+110,true).reports[0].out,...[t,t+60,t+250].map(x=>snapshot18(d,x,true).points[0].frp)]
    }""") == [None, 55, "open", False, True, 1, 2, 3]
    p.close()


def test_grid181(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    assert p.evaluate("""()=>[0,45,90,135,180,225,270,315].every(deg=>[24.999,25,25.001].every(km=>{
      const d={points:[{km,deg,t:card.now,source:'A'}],radius:25};
      return grid18({d,now:card.now,distance:String}).includes('1 samples')===(km<=25)
    }))""")
    p.close()


@pytest.mark.parametrize("width", [360, 1280])
def test_briefing19(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940}, reduced_motion="reduce")
    p.set_default_timeout(9000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda x: errors.append(x.url) if x.url.startswith("http") else None)
    p.goto(preview().as_uri())
    assert p.locator(".signal19 strong").count() == 4
    p.locator("#inbox19 summary").click()
    p.locator("#all191" if p.locator("#all191").count() else "#mark19").click()
    assert "0 unreviewed" in p.locator("#inbox19").inner_text()
    p.evaluate("""()=>{card.style.setProperty('--primary-text-color','#063151');card.draw()}""")
    assert p.locator(".signal19").evaluate("e=>getComputedStyle(e).color") == "rgb(6, 49, 81)"
    p.locator("#why19 summary").click()
    p.locator("#nearest19").click()
    assert p.locator(".view-map").count()
    p.locator("#layers19 summary").click()
    p.locator("#layers19 button").first.click()
    assert p.evaluate("card.rings===false")
    p.locator('[data-do="view-timeline"]').click()
    assert p.locator(".twins19 svg").count() == 2
    p.locator("#diff19").focus()
    p.keyboard.press("Enter")
    assert p.locator("#diff19").get_attribute("aria-pressed") == "true"
    assert p.locator(".availability19").count() == 4
    p.locator("#follow19 summary").click()
    p.locator("[data-step19]").first.click()
    assert p.evaluate("!!card.chosen")
    assert not errors
    p.close()


def test_monitor19(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.evaluate(
        """()=>{card.h.states['sensor.candidate']={state:'7',attributes:{device_class:'pm25',unit_of_measurement:'ppm'},last_updated:new Date().toISOString()};card.action('view-house')}"""
    )
    p.locator("#sensor19").select_option("sensor.candidate")
    p.locator("#placement19").select_option("Indoor")
    assert p.locator("#confirm19").is_disabled()
    p.evaluate(
        """()=>{card.h.states['sensor.candidate'].attributes.unit_of_measurement='µg/m³';card.draw()}"""
    )
    p.locator("#confirm19").click()
    assert "Map sensor.candidate to Indoor" in p.locator("ha-card").inner_text()
    assert not p.evaluate("card.d.indoor==='sensor.candidate'")
    p.close()


@pytest.mark.parametrize("width", [390, 1280])
def test_anchor19(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 840})
    p.goto(preview().as_uri())
    p.locator('[data-do="view-map"]').click()
    play = p.locator('[data-do="play"]')
    play.evaluate("x=>x.scrollIntoView({block:'center',behavior:'instant'})")
    before = play.bounding_box()["y"]
    play.click(timeout=9000)
    p.wait_for_timeout(300)
    assert abs(before - play.bounding_box()["y"]) < 5
    play.click(timeout=9000)
    p.locator('[data-do="live"]').click(timeout=9000)
    assert not p.evaluate("card.cursor")
    p.close()


@pytest.mark.parametrize("width", [1536, 3072])
def test_fullscreen_top19(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 1060})
    p.goto(preview().as_uri())
    p.locator('[data-do="view-map"]').click()
    p.locator('[data-do="full"]').first.click()
    p.wait_for_timeout(400)
    play = p.locator('[data-do="play"]')
    before = play.bounding_box()["y"]
    play.click(timeout=8000)
    p.wait_for_timeout(350)
    assert p.locator(".frameTime").is_visible()
    assert abs(play.bounding_box()["y"] - before) < 3
    play.click(timeout=8000)
    p.locator('[data-do="live"]').click(timeout=8000)
    assert not p.evaluate("card.cursor")
    assert abs(play.bounding_box()["y"] - before) < 3
    p.close()


def test_evidence191(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    assert p.evaluate("""()=>{
      const now=card.now,f={...card.d,agency_sources:['OFF'],reports:[],points:[]};
      const c={d:f,h:card.h,online:true,now,date:String,distance:String,fmt:String,hours:24,known12:true};
      if(!signal19(c).includes('Feed unavailable'))return false;
      c.cursor=now-300;c.source18=f;c.stop=()=>{};c.seek=x=>c.cursor=x;
      const a={id:'s',t:now-350,received:now-330,source:'test',km:10,deg:0};
      f.points=[{...a,t:now,received:now,before:a}];
      if(!clocks19(c).includes('Differences only · 1'))return false;
      c.cursor=now-600;navigate10(c,1);
      if(c.cursor!==a.received)return false;
      c.cursor=null;f.points=[{...a,received:undefined}];
      if(!clocks19(c).includes('Receipt unknown'))return false;
      f.batteries=['b'];f.alarms=[];f.deviceLog19={batteries0:[[now-60,99,now-60],[now,null,null]]};
      return household19(c).includes('No current reading · last 99%')
    }""")
    assert p.evaluate("""()=>{
     const now=card.now,s={state:'0',attributes:{device_class:'pm25',unit_of_measurement:'µg/m³'}};
     return [-1801,-1800,0,45].map(dt=>candidate191({...s,last_reported:new Date((now+dt)*1000).toISOString()},now)!==null)
    }""") == [False, True, True, False]
    p.close()


def test_partial_review191(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    assert p.evaluate("""()=>{
     const c=card; c.layerStatus='Loading history';
     if(!inbox19(c).includes('id="mark19" disabled'))return false;
     c.layerStatus='';const d=c.d;
     d.brief18.changes=[[c.now,'a','first']];d.brief18.agencies=[];d.points=[];d.retained_count=0;
     inbox19(c);const batch=c.batch191;
     memory11(c,'read191',batch.keys);d.brief18.changes.push([c.now,'b','second']);
     return inbox19(c).includes('1 unreviewed')&&inbox19(c).includes('second')
    }""")
    p.close()


@pytest.mark.parametrize("width", [320, 390, 768, 1260])
def test_investigation20(browser, width):
    p = browser.new_page(viewport={"width": width, "height": 940}, reduced_motion="reduce")
    p.set_default_timeout(9000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    p.goto(preview().as_uri())
    p.locator("#open20").click()
    p.locator('[data-kind20="Satellite heat"]').click()
    p.locator(".log20 [data-pick20]").first.click()
    assert p.locator(".selected20").is_visible()
    assert p.locator("ha-card").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    ident = p.evaluate("card.event20.point")
    p.locator("#locate20").click()
    assert p.evaluate("card.chosen") == ident
    assert p.locator(".map").is_visible()
    if width <= 390:
        p.locator("#fold20").click()
        assert p.locator("#fold20").get_attribute("aria-expanded") == "false"
        p.locator("#fold20").click()
    p.locator("#open20").click()
    p.locator("[data-receipt20]").first.click()
    assert p.evaluate("card.known12 && !!card.cursor")
    assert p.locator(".lane20").count() == 8
    p.locator("#utc20").click()
    assert "UTC" in p.locator("#utc20").inner_text()
    p.locator('[data-do="live"]').first.click()
    p.locator('[data-do="view-air"]').click()
    assert p.locator("#archive20").count() == 1
    assert p.locator(".sectors20 path").count() >= 3
    p.locator('[data-do="view-house"]').click()
    assert p.locator(".values20").count() >= 4
    assert not errors
    p.close()


def test_accessible_decision20(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    p.set_default_timeout(8000)
    p.locator("#open20").click()
    p.locator('[data-kind20="Alert decision"]').click()
    p.locator(".log20 [data-pick20]").first.click()
    p.locator("#simulate20").focus()
    p.keyboard.press("Enter")
    assert "No configured recipients" in p.locator(".selected20").inner_text()
    assert p.evaluate("""()=>{
      const d=card.d,rows=sequence20(d);
      const t=card.now-3100;
      return differences20(rows,t).length>0&&readings20([[t,9]],t,t+60)[1].count===1
    }""")
    p.close()


def test_preview20(browser):
    p = browser.new_page()
    p.goto(preview().as_uri())
    assert p.evaluate("""()=>{
     const e=document.createElement('fire-watch-global-editor');document.body.append(e);
     e.hass=card.h;e.setConfig({});let config;
     e.addEventListener('config-changed',ev=>config=ev.detail.config);
     const s=e.querySelector('#preset20');s.value='Phone';s.onchange();
     e.querySelector('#use20').click();return config.phoneMap&&config.mapFirst&&!config.wall&&e.querySelector('#sample20').textContent.includes('Phone')
    }""")
    p.close()

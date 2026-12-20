# Fire Watch Global

[![Validate](https://github.com/skstussy/ha-fire-watch-global/actions/workflows/validate.yml/badge.svg)](https://github.com/skstussy/ha-fire-watch-global/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/skstussy/ha-fire-watch-global)](https://github.com/skstussy/ha-fire-watch-global/releases/latest)

<p align="center">
  <strong>☕ Tip Me</strong> · <a href="https://ko-fi.com/skstussy43571">Ko-fi</a> · <a href="https://www.paypal.com/donate/?hosted_button_id=G2PU9CH6A53HU">PayPal</a>
</p>

Watch satellite heat near any saved place in Home Assistant. Compare the latest observations with surface wind and modelled particles, then play back up to seven days of local history.

**Heat detections are unconfirmed.** An empty map, a low particle estimate or missing satellite passes cannot establish safety or fire extinction. Use official local guidance and dedicated alarms for emergencies.

![Desktop card with synthetic observations](docs/dashboard.png)

## New in v0.3.1

Fixes subsecond detector timestamps, notification delays across phones, missing incident alerts during incomplete perimeter downloads or crowded lists, incomplete daily summaries, expired NOAA labels and stale heat matches.

## Previous features

- Two new dashboard views, **Incidents** and **Home safety**, bring the total to seven.
- Opt in to official reports and published boundaries from NSW RFS, British Columbia and US NIFC. Missing reports never imply extinction.
- View overhead NOAA smoke in North America, conditional wind windows and optional three-point wind comparisons.
- Review repeated heat locations and 30-day summaries alongside up to seven days of playback.
- Map eight types of indoor readings. Preview alerts silently, inspect recent activity and optionally configure physical alarm sounds for selected phones.
- Eleven visual automation triggers include agency updates, explicit reported resolutions and provider recovery.

![Synthetic agency report](docs/incidents.png)
![Home Safety with simulated indoor values](docs/house.png)

## Core features

- Explore local, regional, country and world views with optional global heat totals and a dated Copernicus GWIS fire danger layer.
- Inspect persistent groups of nearby observations and compare consecutive six-hour windows across reporting satellites.
- Review the next 24 model hours of possible smoke exposure, compare indoor and outdoor PM2.5, or replay seven days of retained heat and archived wind.
- Set wind thresholds, optional escalation and visual automation triggers. Check provider latency and country-specific emergency guidance in System.
- Choose an opening view or wall display in the visual editor. English and Spanish setup and trigger translations are included.

![World heat overview with synthetic observations](docs/map.png)
![Simulated 24-hour outlook and indoor comparison](docs/air.png)

## Install

1. In HACS, add `https://github.com/skstussy/ha-fire-watch-global` as a custom repository of type **Integration**. Download Fire Watch Global and restart Home Assistant. Requires Core 2026.12.0 or later.
2. Under **Settings → Devices & services → Add integration**, search for **Fire Watch Global**. Use the Home Assistant location or move the pin, check the time zone and choose a radius. Repeat for other places.
3. Refresh your browser. In dashboard edit mode add **Fire Watch Global** and choose the place and display units. A wide section or panel view works best. The card registers automatically. No YAML or API key is needed.

Prefer manual installation? Download the ZIP from [Releases](https://github.com/skstussy/ha-fire-watch-global/releases/latest) and copy only `custom_components/ha_fire_watch_global` into the configuration directory's `custom_components` folder. The standalone HTML preview uses synthetic data and can be opened offline.

## What you get

- NASA FIRMS NOAA-20 and NOAA-21 VIIRS plus MODIS. Regional downloads with worldwide fallback, radius filtering, local times, distance, bearing, confidence and radiative power.
- A theme-aware card with an offline coastal plot, optional street tiles, marker groups, satellite close-ups, source health, a wind direction arrow, fullscreen where supported and an hourly replay slider.
- Optional Open-Meteo weather and CAMS PM2.5 estimates. A transparent wind alignment check flags possible smoke exposure.
- Optional local smoke, gas and CO binary sensors and indoor PM2.5. The card keeps household reports visible during replay.
- Six Home Assistant entities for visual automations. Optional Companion notifications with quiet hours and persistent duplicate suppression. **Phones and forecasts start off.**
- Separate services, storage and dashboard resources from Fire Watch ZA. Neither integration requires the other.

Read the [manual, data policy and limitations](docs/MANUAL.md) before enabling forecasts or alerts. This release provides global satellite coverage subject to data availability. The verified directory covers selected countries. Regional agency data remains optional. Follow official warnings for your area.

<img src="docs/mobile.png" alt="Dark theme mobile layout with synthetic observations" width="315">

## Development

Use Python 3.14. Install `requirements-test.txt`, then run `ruff check .`, `ruff format --check .`, `python -m playwright install chromium` and `python -m pytest -q`. On Windows the tests use installed Edge. The Core bootstrap test runs with Home Assistant on Linux. Run `python tools/package.py` to build a manual install ZIP, offline preview and SHA-256 checksums. See [validation](.github/workflows/validate.yml) for exact CI commands.

## Credits

[NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/active_fire/) • [Open-Meteo](https://open-meteo.com/) • [CAMS](https://atmosphere.copernicus.eu/) • [Natural Earth](https://www.naturalearthdata.com/) • [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)

[MIT license](LICENSE) for project code. Third-party services and data retain their own terms.

<p align="center">
  <strong>☕ Tip Me</strong> · <a href="https://ko-fi.com/skstussy43571">Ko-fi</a> · <a href="https://www.paypal.com/donate/?hosted_button_id=G2PU9CH6A53HU">PayPal</a>
</p>

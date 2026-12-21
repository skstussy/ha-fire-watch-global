# Fire Watch Global

[![Validate](https://github.com/skstussy/ha-fire-watch-global/actions/workflows/validate.yml/badge.svg)](https://github.com/skstussy/ha-fire-watch-global/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/skstussy/ha-fire-watch-global)](https://github.com/skstussy/ha-fire-watch-global/releases/latest)

<p align="center">
  <strong>☕ Tip Me</strong> · <a href="https://ko-fi.com/skstussy43571">Ko-fi</a> · <a href="https://www.paypal.com/donate/?hosted_button_id=G2PU9CH6A53HU">PayPal</a>
</p>

Watch satellite heat near any saved place in Home Assistant. Compare the latest observations with surface wind and modelled particles, then play back up to seven days of local history.

**Heat detections are unconfirmed.** An empty map, a low particle estimate or missing satellite passes cannot establish safety or fire extinction. Use official local guidance and dedicated alarms for emergencies.

![Global 2.0 Home with simulated observations](docs/home20.png)

[Phone](docs/mobile20.png) · [Local map](docs/map20.png) · [Timeline](docs/timeline20.png) · [Wind](docs/wind20.png) · [Investigate an event](docs/MANUAL.md#investigate-an-event)

[Mobile preview](docs/mobile-17.png) · [Wind and density](docs/wind-17.png) · [Playback](docs/playback-17.png) · [Portfolio](docs/portfolio-15.png) · [Workspaces](docs/MANUAL.md#workspaces-and-playback) · [Forecast revisions](docs/MANUAL.md#review-forecast-revisions) · [Monitor profiles](docs/MANUAL.md#map-real-monitor-channels) · [Dashboard layouts](docs/MANUAL.md#configure-layouts-and-briefings) · [Investigation tools](docs/MANUAL.md#using-the-investigation-tools) · [Regional feed review](docs/MANUAL.md#regional-feed-review)

## New in v2.0.0

Investigate a local event across the map, evidence timeline and household. Compare archived wind runs, time-matched measured intervals and decisions without sending notifications. Includes opt-in per-user review sync, PM2.5 setup, cross-property events, visual presets, source capabilities and theme-aware layouts. Existing automations and notification choices are retained. No new external providers.

## New in v1.9.1

Twelve fixes cover official feed outages, wind recovery and timing, both replay clocks, event stepping, review during loading, device history, model settings, battery labels, PM2.5 setup and fullscreen playback. Review applies to the visible rows, with a separate option for the full loaded list. No changes to phone enrolment.

## New in v1.9.0

Home brings the current finding, evidence, monitoring coverage and local map together. Compare acquisition and receipt clocks, follow a heat group, inspect wind changes, line up room and outdoor samples, review detector recovery and check a PM2.5 sensor before assigning it. Includes a place directory, decision details and user-specific review markers. No new network feeds or automatic phone enrolment.

## New in v1.8.1

Twelve reliability fixes cover coverage headlines, disconnected alarms, precise detector recovery, isolated history repair, per-frame particle receipts, agency playback, multiple satellite corrections, severity changes, map edges, comparison-hour coverage, monitor cadence and independent settings history. Corrections retain up to eight editions. Earlier unavailable editions appear as gaps. Legacy single-sample control hours are excluded from comparison.

## New in v1.8.0

A new theme-aware Home briefing leads with the most relevant observation and its limits. Includes quick satellite setup, source coverage, device recovery, change history, dry runs, nearest and earliest wind paths, forecast comparisons, matched acquisition cells, receipt-aware replay, expiring bookmarks, agency revisions, household and purifier comparisons, shared incidents and redacted diagnostics. No automatic enrolment in phone delivery or new external services.

![Desktop Home briefing using simulated observations](docs/brief-1260.png)

[Mobile layout](docs/brief-390.png) · [Wind paths on mobile](docs/wind-390.png) · [Desktop wind comparison](docs/wind-1260.png) · [Setup, retention and evidence limits](docs/MANUAL.md#how-to-use-the-new-briefing)

## New in v1.7.1

Repairs map drawing when Home Assistant loads the card asynchronously and preserves scroll position during refresh and playback. Uses unrounded distances and stable ties. The overview, map and arrival triggers follow the nearest aligned group. Wind paths and frozen outdoor comparisons use the earliest conditional start. Lead events include newly qualifying groups and counts. Particle events carry the original source, sample time and current gaps. A rise cannot identify smoke. Fixes late samples, room continuity, satellite-only assessment, monitor hour counts and interrupted fan runs.

## New in v1.7.0

Explore the evidence behind each property, compare simultaneous wind paths and review measured particle changes. Includes a theme-aware five-section dashboard, annotated playback, satellite planning, household commissioning, delivery controls and ten new automation triggers. Conditional paths are scenarios only. No new provider credentials required.

Start with the [property review](docs/MANUAL.md#review-a-property), [monitor commissioning](docs/MANUAL.md#commission-and-compare-household-equipment) and [playback and routing guide](docs/MANUAL.md#playback-and-routing). See the [global coverage review](docs/MANUAL.md#global-source-review-for-17) for regional limitations. Includes 120 visual automation triggers. Screenshots use simulated observations.

## New in v1.6.1

Correct the detector shortcut, zone timers, dense wind matching, reconnect handling and room-specific purifier recovery. Match satellite activity by acquisition slot and retention, capture late trends, filter stale or duplicate monitor suggestions and preserve corrected density history.

## New in v1.6.0

Explore conditional wind transport, satellite coverage and local incident evidence. Review personal air baselines, map recurring heat, simulate routing and replay changes with a themed command centre. Includes 110 visual triggers. New notification rules start off.

Use [the command centre](docs/MANUAL.md#start-with-the-command-centre) to review [wind assumptions](docs/MANUAL.md#interpret-possible-transport), [local CAP warning inputs](docs/MANUAL.md#connect-regional-warnings), [monitor discovery](docs/MANUAL.md#configure-a-monitor-and-track-service), [custom alert policies](docs/MANUAL.md#edit-zones-and-rehearse-notifications) and [the new triggers](docs/MANUAL.md#replay-and-new-automations). The dashboard follows the selected Home Assistant theme. All screenshots and preview observations are simulated.

## New in v1.5.1

Refresh changed boundaries and live property membership, match wind to the air forecast, separate calendar coverage from gaps across midnight, protect weekly briefings on restart, mark incomplete zone counts, compare raw purifier efficiency, unify equipment counts, retain unaffected monitor history and refresh the calendar from live data.

## New in v1.5.0

Explore hourly wind corridors, evidence changes, exposure calendars and sensor health. Draw property zones, compare properties and purifier runs, replay changes, and save themed workspaces. Includes 100 visual triggers. All new phone options start off.

Start with [smoke evidence and the calendar](docs/MANUAL.md#smoke-evidence-and-exposure), [household checks](docs/MANUAL.md#household-monitors-and-purifiers), [drawing zones](docs/MANUAL.md#zones-and-incident-review) and [automation examples](docs/MANUAL.md#notifications-and-visual-triggers). Automatic theme follows Home Assistant. The [regional review](docs/MANUAL.md#regional-review-for-15) adds manual references without background polling. The preview and screenshots use simulated data.

## New in v1.4.1

Fix forecast splits and coverage gaps, wind and outdoor sensor reconnects, multi-place alert identity, dense heat grouping, purifier threshold precision, settings history retention and dashboard revision and playback labels.

## New in v1.4.0

Follow forecast revisions, explore 1–48 hour model accuracy, compare four monitor profiles, investigate household and agency events, and customise the themed dashboard. Adds optional briefings, regional feed checks and 90 visual automation triggers.

Daily briefings, forecast notifications and one-off follow-ups are opt-in. Use the [manual](docs/MANUAL.md#new-automation-triggers) to review thresholds and the [regional feed checks](docs/MANUAL.md#regional-checks-for-14) for coverage limits. The downloadable preview uses simulated data.

## New in v1.3.1

Correct forecast window matching, immediate onset, precision and reconnect behaviour. Align multi-place events, isolate purifier runs, distinguish omitted digest details, validate saved forecast scores and include late outdoor readings against the original forecast.

## New in v1.3.0

Explore a conditional 48-hour smoke outlook, wind shifts and model checks, compare monitored rooms and fan sessions, and replay paired maps with agency history. Includes air monitor setup, equipment readiness, per-incident reminders, adaptive Home Assistant styling and 80 visual triggers.

Keep the theme on automatic to follow Home Assistant. Hourly wind alignment assumes recent heat persists. Monitor readings and fan comparisons are observational. Testing used simulated hardware, a 91-day accelerated history and a test HA instance. The regional review adds references only.

## New in v1.2.1

Correct earlier forecast revisions, late heat arrivals, room identities, multi-incident notification groups, feed recovery timing, short fan sessions, fractional time zones, receipt-time playback and saved history validation.

## New in v1.2.0

Explore the conditional 24-hour smoke outlook, indoor response times, personalised baselines and read-only fan histories. Follow tracked observations, investigate boundary changes and replay satellite heat by observation or receipt time. Includes adaptive Home Assistant layouts, opt-in satellite imagery, grouped agency updates, delivery diagnostics and 70 visual automation triggers.

## New in v1.1.1

Keep room transitions stable on reconnect, dispatch idle filter expiry, recheck delayed evidence against its original groups or rooms, detect rapid PM2.5 changes inside a quarter hour, retain previous boundaries through gaps, track additional support per group, separate replacement monitor episodes and preserve complete forecast windows.

## New in v1.1.0

Investigate heat groups and replay the latest incident with synchronised particle graphs. Review independent room events, local annotations, forecast errors, daily conditions and provider health. Customise the Home Assistant themed overview, animate measured or forecast winds, compare places and use ten new automation triggers. Additional evidence notifications are opt-in.

## New in v1.0.1

Track concurrent room events independently and suppress duplicate episodes on reconnect. Preserve linked warning cancellations and expiry through short gaps. Mark old active detector reports as unverified, restart satellite outage timing after missed checks and compare each particle sample with its own local-hour baseline.

## New in v1.0.0

Fire Watch Global 1.0 adds a guided setup, property attention levels with reasons, room and outdoor PM2.5 comparisons, an equipment review panel and six notification profiles. Inspect agency history, jump between observed events, adjust map layers and explore the 48-hour wind and particle outlook. The dashboard follows Home Assistant themes and supports compact and wall layouts. Includes 50 visual triggers, five new entities and redacted diagnostics. New regional references are informational. Validation used accelerated time, browser fixtures, a test Home Assistant Core and simulated notification services. No real phone or physical detector tests were performed.

[Setup and attention levels](docs/MANUAL.md#start-here) · [Regional coverage matrix](docs/MANUAL.md#regional-coverage-matrix) · [Mobile](docs/global-mobile.png) · [Equipment](docs/equipment-mobile.png) · [Wall display](docs/wall-display.png)

**Upgrading from 0.9** — Keep your existing entry and card. Back up Home Assistant, update the integration through HACS, restart and refresh the dashboard. Review the notification profile in integration options. Existing opt-ins remain in effect. Monitor only disables all built-in phone messages. Independent automations continue to run.

## New in v0.9.1

Preserve inward routing through temporary storage failures, apply muted cells to derived heat and wind triggers, anchor room comparisons to reported samples and remember individual recovery episodes. Persist additional room readings and phone service outcomes across restart. No new services or phone permissions.

## New in v0.9.0

Read a local briefing, switch to wall display, compare four heat windows, inspect individual smoke indicators and review agency changes alongside retained measurements. Explore a country coverage atlas, configure up to eight additional PM2.5 sensors, review per-device service outcomes and replay captured advisory rules without sending anything. Includes seven new visual triggers, Home Assistant theme support and expanded Spanish and Brazilian Portuguese text. Regional references are informational. Testing used synthetic observations and simulated phone services.

[Wall display](docs/wall-mobile.png) · [Room comparison](docs/rooms-mobile.png) · [Coverage atlas](docs/coverage-atlas.png) · [Setup and limitations](docs/MANUAL.md#updates-in-090)

## New in v0.8.1

Restore zone re-entry after verified departures, retain watched resolution signals across settings changes and recheck queued wind and individual watch updates. Long advisories use compact summaries. Stable private device numbers survive reordering. Restored and cancelled MeteoAlarm states, station licence dates and provider freshness now have explicit checks. Historical summary exports exclude live observations and coverage gaps are flagged.

## New in v0.8.0

Explore up to 365 daily heat summaries, compare complete weeks, bookmark replay hours and review PM2.5 alongside wind and agency changes. Test rules locally, review delivery decisions and limit watched-incident zone advisories by phone and proximity. Includes HA theme inheritance, Spanish and Brazilian Portuguese controls, a prioritised property view and optional local MeteoAlarm and FWI inputs. Detailed replay remains bounded to seven days. OpenAQ discovery was tested with synthetic responses. No live phone notifications were sent.

![Property archive with simulated observations](docs/history.png)

[Mobile history view](docs/history-mobile.png) · [Setup, privacy and limitations](docs/MANUAL.md)

## New in v0.7.1

Zone counts include every in-radius report before display limits. Boundary interruptions preserve the previous zone baseline. Independent incident and device cooldowns start on service acceptance. Deferred evidence is rechecked. Includes federal Canadian fallback, stricter INPE dates, incomplete coverage indicators, stale particle and timing corrections and access to all saved heat labels.

## New in v0.7.0

Monitor separate property zones, review agency and satellite timelines, and compare particle trends against earlier wind windows. Includes adaptive incident focus, archived wind animation, 34 visual triggers, opt-in Canadian and South Australian reports, historical INPE context, optional OpenAQ readings and retained provider diagnostics. Phone tests used simulated targets only. European, Tasmanian, Victorian and Northern Territory warnings remain manual links.

![Global monitoring zones, simulated data](docs/zones.png)

See [configuration and data coverage](docs/MANUAL.md) before enabling a feed. The South American overlay shows prior-day satellite heat only. Tracking and replay are awareness tools. New providers, phone advisories and optional OpenAQ access are off by default.

## New in v0.6.1

Calculate boundary distances across every exterior polygon before simplifying map geometry. Preserve timestamp order, distance baselines, tracked resolutions and acknowledgements. Prioritise changed reports in Companion links and avoid minute-by-minute storage churn. During a save failure, hold up to 20 advisory batches in memory for up to 15 minutes. Recheck quiet hours, snoozes and watched revisions on recovery. A restart clears this queue.

## New in v0.6.0

Review changes since your last visit, open watched incidents across properties and compare two archived boundaries with a movable map divider. Replay measured particles with wind and satellite heat. Compare local wind with model forecasts, inspect notification decisions and open watched revisions from Companion.

![Archived boundary comparison using simulated reports](docs/compare.png)

See the [manual](docs/MANUAL.md) for local weather station setup, conditional transport windows, forecast verification and notification links.

## v0.5.1 reliability update

Protect watched reports during feed interruptions and large incidents. Match acknowledgements to the displayed revision, preserve simultaneous reminders and official updates, and distinguish unsupported boundary coverage.

## New in v0.5.0

Incident watchlists, archived agency boundaries, 48-hour wind changes, sustained particle trends, outdoor sensors, coverage explorer and themed incident mode. Optional NASA EONET context and Emergency WA warning links remain separate from incident status. European warnings can use an existing HA MeteoAlarm entity. The optional Canadian national adapter was added in v0.7.0.

- Watch an individual agency report, acknowledge updates or snooze built-in advisory messages for one hour. Administrator access is required.
- Compare observations across 1, 6, 12 and 24 hours. View retained agency boundary snapshots on Timeline. Dashed outlines represent archived shapes only.
- Compare a local outdoor PM2.5 sensor, indoor measurements, forecast wind shifts and dated smoke evidence.
- Check the provider coverage explorer, saved history and connection diagnostics in System.

![Historical boundary playback in simulation](docs/timeline.png)

## Dashboard and automation

![Compare monitored places](docs/sites.png)

- Follow Home Assistant colours, use a light or dark override or choose high contrast. Set the page order, visibility and default layers visually.
- Review reported perimeters and agency history. Sources cover parts of Australia, Canada and the US. Opt in to US fire weather warnings separately.
- Map household alarms, batteries and eight indoor metrics. Choose recipients and event preferences, preview messages silently and use 21 visual automation triggers.
- Compare up to three wind routes, review recurring sites and explore the last 30 UTC days.

![Synthetic agency report](docs/incidents.png)
![Home Safety with simulated indoor values](docs/house.png)

## Core features

- Explore local, regional, country and world views with optional global heat totals and a dated Copernicus GWIS fire danger layer.
- Inspect persistent groups of nearby observations and compare consecutive six-hour windows across reporting satellites.
- Review up to 48 model hours of possible smoke exposure, compare indoor and outdoor PM2.5, or replay seven days of retained heat and archived wind.
- Set wind thresholds, optional escalation and visual automation triggers. Check provider latency and country-specific emergency guidance in System.
- Choose an opening view or wall display in the visual editor. English, Spanish and Brazilian Portuguese setup and trigger translations are included.

![World heat overview with synthetic observations](docs/map.png)
![Simulated 24-hour outlook and indoor comparison](docs/air.png)

## Install

1. In HACS, add `https://github.com/skstussy/ha-fire-watch-global` as a custom repository of type **Integration**. Download Fire Watch Global and restart Home Assistant. Requires Core 2026.12.0 or later.
2. Under **Settings → Devices & services → Add integration**, search for **Fire Watch Global**. Use the Home Assistant location or move the pin, check the time zone and choose a radius. Repeat for other places.
3. Refresh your browser. In dashboard edit mode add **Fire Watch Global** and choose the place and display units. A wide section or panel view works best. The card registers automatically. No YAML or API key is needed.

Prefer manual installation? Download the ZIP from [Releases](https://github.com/skstussy/ha-fire-watch-global/releases/latest) and copy only `custom_components/ha_fire_watch_global` into the configuration directory's `custom_components` folder. The standalone HTML preview uses synthetic data and can be opened offline.

## What you get

- NASA FIRMS NOAA-20 and NOAA-21 VIIRS plus MODIS. Regional downloads with worldwide fallback, radius filtering, local times, distance, bearing, confidence and radiative power.
- A theme-aware card with an offline coastal plot, optional street and dated NASA archive tiles, marker groups, satellite close-ups, source health, a wind direction arrow, fullscreen where supported and an hourly replay slider.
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

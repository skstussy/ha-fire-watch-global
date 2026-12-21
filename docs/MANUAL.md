# Fire Watch Global 2.0.0 manual

## Updates in 2.0.0

Investigate a local event across the map, evidence timeline and household. Compare archived wind runs, time-matched measured intervals and decisions without sending notifications. Includes opt-in per-user review sync, PM2.5 setup, cross-property events, visual presets, source capabilities and theme-aware layouts. Existing automations and notification choices are retained. No new external providers.

### Investigate an event

Use **Explore events** on Home, select an observation or official update, then use **Locate pin**, **Open timeline** or **Compare rooms**. The latest archive is searchable by category in pages of 25. The detail view may show later records, marked separately. Select a receipt to see what HA knew at that time. A local grouping is based on proximity. **Separate locally** changes the investigation on this browser only. It does not change the underlying observations or any provider report.

On the map, choose a pin and open the event panel. Adjust the detail width on desktop or collapse the evidence below the map on a phone. **Locations** shows shared records when multiple places contain the same identifier. Each place retains its own distances and time zone. A single satellite observation is unconfirmed heat. Only a published agency resolution changes an official status.

### Follow a timeline

In **Investigation**, drag the evidence cursor or step between retained records. Switch the clock between acquisition time and HA receipt time. Choose UTC to read the timeline in universal time. The original property time remains on the map. Set a start, move to a later point and select **Set end and loop**. **End loop** stops playback and **Live** returns to the latest assessment. The first and last ticks are bounded by local retention. Missing receipt times are not reconstructed. The timeline uses observation, issue or report times for each source. You can inspect the list with the keyboard. Live detector indications stay separate from history.

**Atmosphere** compares the two latest archived wind sectors and includes sensitivity runs with direction and speed changes. These assume a hypothetical release at issue time using property-level surface winds. An interrupted scenario does not rule out smoke. Only the leading path is archived, on a changed source, a significant revision or an hourly checkpoint. Up to 96 runs are kept for up to seven days. No older forecasts are invented on upgrade.

Equal-duration review uses the same UTC start time on a different day. It requires complete recorded reference checks, a baseline within 30 minutes, a baseline difference of at most 5 µg/m³ and outdoor samples in all thirds of both intervals. Each reference hour can be used once. A rise means an increase of at least 5 µg/m³ or 25% of baseline, whichever is greater. Five matched pairs are required for the descriptive difference. This is an analysis rule, not a health threshold or a smoke identification test.

### Household and decisions

**Household** shows measured indoor, outdoor and room readings and a separate model series for the selected interval. Without a selected observation it uses a recent example period from your history. Maintenance notes are browser-local, per user, property and detector. A current state is not a physical alarm test.

For PM2.5, pair the monitor with HA first. Choose a reported particle channel, verify units, placement and sample times against the device, then confirm the preview. Administrators can review the proposed mapping and explicitly save it. This reloads just that Global entry. Existing mappings must be changed in Configure. No automatic monitor discovery or pairing is required. Gas, smoke and carbon monoxide detectors stay distinct.

In **Notifications**, investigate a decision and select **Compare current rules silently**. Where retained event, policy and target data allow, this replays routing without delivery. Missing context is identified explicitly. A successful service request cannot prove delivery to a phone.

### Display, review and upgrade

In the visual editor choose **Desktop**, **Phone** or **Wall** for a preview, then apply the desired layout. The default appearance follows the selected HA theme. For a shared display leave account review sync off. When enabled, compact reviewed item identifiers are saved in the private integration store for the signed-in HA user and property. The last 12,800 identifiers are retained per user and place. Review never acknowledges an incident or changes alert policy. Turning sync off resumes local review and does not erase previously stored markers.

The integration still works without API keys. No additional provider is enabled on upgrade. For South Africa, the [City's Fire and Rescue information](https://www.capetown.gov.za/departments/fire-and-rescue-service-department/) and [open data announcement](https://www.capetown.gov.za/media-and-news/city-releases-data-on-its-open-data-portal/) remain references. We could not establish a licensed, timely incident stream with stable revision identifiers, samples and explicit closures from these sources. The System directory distinguishes recorded capabilities from current availability.

Back up HA before upgrading. The outer HA store is unchanged. A versioned payload adds optional forecast and user history. Existing entity IDs, settings, automation triggers and dashboards remain in place. For rollback, restore the prior component and matching HA backup together. An older writer can drop newer optional fields. Check **System → Installation** and refresh the browser after the update.

## Updates in 1.9.1

Twelve fixes cover official feed outages, wind recovery and timing, both replay clocks, event stepping, review during loading, device history, model settings, battery labels, PM2.5 setup and fullscreen playback. Review applies to the visible rows, with a separate option for the full loaded list. No changes to phone enrolment.

## Updates in 1.9.0

Home brings the current finding, evidence, monitoring coverage and local map together. Compare acquisition and receipt clocks, follow a heat group, inspect wind changes, line up room and outdoor samples, review detector recovery and check a PM2.5 sensor before assigning it. Includes a place directory, decision details and user-specific review markers. No new network feeds or automatic phone enrolment.

### Using the new dashboard

**Overview** shows detector indications, feed freshness, agency coverage and the next conditional wind window or a material wind change. Open **Why this finding?** for timestamps, distances and settings. **Mark reviewed** records the visible entries for this HA user and property in this browser. Use Review all to include the rest of the loaded list. It cannot acknowledge an agency report, clear a detector or silence another user. The automatic last-visit summary is independent.

**Live map** puts the local map above advanced settings. Inspect layers from the map panel. The playback controls preserve their position on entry to replay where space permits. On narrow screens the layer controls open below the map. Filter and zoom settings remain local to the card.

**Investigation** puts both clocks on the same 24-hour view ending at the selected time. Observed time uses the latest retained satellite edition. Receipt time selects the edition known to HA. Select **Differences only** to isolate late records or corrections. Missing receipt times and revisions beyond the retention cap can also cause differences. Use a source strip to jump to the end of the first hour with recorded checks. These strips begin after upgrade. An available feed cannot establish an overpass. **Follow a heat group** steps through nearby detections without inferring a perimeter. Household indications refer to the present connection even during playback.

**Atmosphere** places original and revised windows beside measured and modelled particles. Look for the last change in the earliest eligible source, wind or coverage. Listed changes are associations, not a causal attribution. Direction and speed tests count successive qualifying forecast bins, including the partial hour at the start. Five qualifying windows and five matched reference hours are required to display a descriptive difference. This comparison is observational and uses unequal durations.

**Household** records up to 48 readiness transitions or six-hour checkpoints per detector or battery over seven days. Check the time of the last real report. The room chart compares adjacent half-hour bins and omits missing data. To commission a PM2.5 monitor, pair it with HA, select its entity, verify the readings and units against the display, then confirm the placement preview. Only assign a channel in integration settings after verification. The preview is read-only and cadence needs at least two actual reports while the card is open. Existing Discover and Verify tools cover other supported measurements. Gas, CO and particulate readings have separate meanings.

**Notifications** retains the outcome, target alias and decision context when available. Quiet time and radius are the settings at the recorded decision. They need not apply to every category. No decision replay sends a notification. A service accepting a request cannot prove that a phone received it.

**System** and **Incidents** show configured agencies by place. The [City of Cape Town Fire and Rescue Service](https://www.capetown.gov.za/departments/fire-and-rescue-service-department/) is a manual reference. We could not verify a reusable incident feed with licensing, update cadence, revision identifiers and explicit resolutions from this source. The card makes no background requests to it. Fire Watch ZA remains separate.

For an upgrade, update through Marketplace or HACS, restart HA when idle, refresh the browser and check **System → Installation**. Keep existing options and review the monitor-only indicator before testing.

## Updates in 1.8.1

Twelve reliability fixes cover coverage headlines, disconnected alarms, precise detector recovery, isolated history repair, per-frame particle receipts, agency playback, multiple satellite corrections, severity changes, map edges, comparison-hour coverage, monitor cadence and independent settings history. Corrections retain up to eight editions. Earlier unavailable editions appear as gaps. Legacy single-sample control hours are excluded from comparison.

## Updates in 1.8.0

A new theme-aware Home briefing leads with the most relevant observation and its limits. Includes quick satellite setup, source coverage, device recovery, change history, dry runs, nearest and earliest wind paths, forecast comparisons, matched acquisition cells, receipt-aware replay, expiring bookmarks, agency revisions, household and purifier comparisons, shared incidents and redacted diagnostics. No automatic enrolment in phone delivery or new external services.

## How to use the new briefing

**Set up a place.** On the first screen choose Satellite only, set the centre and radius, then review the NASA region before saving. This creates a monitor-only place with no phones, external forecast coordinates or agency feeds enabled. Leave the shortcut off for the eight-step wizard. Existing places retain the advanced editor. System shows the selected country, configured incident authorities and feed health. A regional feed can respond without a satellite seeing the property.

**Read Home.** Current detector alarms have priority. Review evidence opens the relevant page. The activity drawer compares the retained receipt and correction times with the previous visit in this browser, separately per HA user and place. An observation acquired before that visit but received afterwards counts as late. The drawer includes recorded provider interruptions and recoveries. This summary is bounded and cannot reconstruct visits made on other browsers.

**Check delivery without sending.** Notifications shows delivery mode, configured target count, local quiet hours and exception count. The routing replay estimates eligible events from retained decisions. A disabled phone policy yields zero delivery. Rehearsal never calls a notification service. Dry run applies to the preview only. To stop ordinary delivery, use Monitor only and remove phone targets. Independent HA automations have their own settings.

### Wind evidence

Atmosphere compares nearest and earliest on the same time scale. Each source button opens its map position. The nearest aligned group drives arrival triggers. The earliest qualifying group at issue time drives the outdoor comparison. The direction tests rotate the forecast by ten degrees either way. Speed tests multiply each interval by 0.9 or 1.1. A lost path means the adjusted inputs no longer support a complete window. These are illustrative sensitivity tests.

When fresh outdoor readings exist, the original start, end, observation ID and baseline are retained. Changes of at least 15 minutes for the same group before onset appear as revisions. Two independent readings inside the original window are required to score it. A rise means at least 5 µg/m³ or 25% above the baseline, whichever is larger. The reference set uses retained non-aligned hours with at least three readings spanning the hour, the same UTC hour and a starting level within 5 µg/m³. Counts are descriptive. Weather, other sources and unequal durations limit comparisons.

### Maps, history and privacy

- Live map places the map before advanced controls on narrow screens. Open Matched acquisition cells to inspect seven UTC days. Counts compare paired half-hour slots by satellite using detections in the same cell. Hatching means inadequate evidence. Positive detections alone cannot establish full satellite coverage.
- Investigation offers observation time and HA receipt time. The latter excludes undated receipts and can show the preceding retained correction. Older installations can have gaps until they accumulate receipt history. Event navigation can move to the next recorded timestamp while the evidence shown stays at the cursor. Household alarms always show the current state.
- Session annotations are temporary. Admins can explicitly save a time in the current browser for up to seven days or the shorter retained period. Saved times are scoped to the HA user and property and pruned when opened. Local browser storage is not encrypted by this card. Use Forget saved times on shared devices.
- Inspect the redacted preview before downloading. Replay reports still contain timestamps and measurement values. System diagnostics omit sensor names, coordinates, credentials, notes and entity IDs. Request and retry totals cover active shared cache entries. The hourly storage estimate is the serialized payload size and its change, excluding filesystem overhead.
- Incidents separates published status revisions from nearby heat associations. Loss of a record is unresolved. Locations groups matching agency IDs but keeps each distance, acknowledgement, delivery policy and quiet period separate.

### Household evidence

Use Household to review separate smoke, gas and CO inputs, actual report times, batteries and maintenance. A recovered detector needs a new report. A power or network interruption can leave a device awaiting a report until the hardware publishes again. No detector is driven by the card.

Monitor commissioning uses distinct, compatible measurements. Median cadence uses the last 32 intervals. The seven-day display includes hours before commissioning as hours without samples. Unsupported channels stay unassigned. Room comparisons use medians independent of occupancy and require 12 samples. Rises must be paired within 15 minutes. A gap longer than 30 minutes breaks recovery. Three complete pairs are needed for a median and range. Purifier runs are matched by fan, room, speed, and starting and outdoor PM2.5 bands of 10 µg/m³. Energy efficiency requires three complete metered runs. Unknown speed, energy gaps and changing ventilation limit interpretation.

## Updates in 1.7.1

Repairs map drawing when Home Assistant loads the card asynchronously and preserves scroll position during refresh and playback. Uses unrounded distances and stable ties. The overview, map and arrival triggers follow the nearest aligned group. Wind paths and frozen outdoor comparisons use the earliest conditional start. Lead events include newly qualifying groups and counts. Particle events carry the original source, sample time and current gaps. A rise cannot identify smoke. Fixes late samples, room continuity, satellite-only assessment, monitor hour counts and interrupted fan runs.

## Updates in 1.7.0

Explore the evidence behind each property, compare simultaneous wind paths and review measured particle changes. Includes a theme-aware five-section dashboard, annotated playback, satellite planning, household commissioning, delivery controls and ten new automation triggers. Conditional paths are scenarios only. No new provider credentials required.

## Review a property

Overview, Live map, Atmosphere, Household and Investigation form the primary navigation. Incidents, Locations, Notifications and System provide the detailed records. The footer brings back the five shortcuts on a narrow screen. Use the editor for layout, units, reduced motion and alternative palettes. Automatic mode inherits Home Assistant colours, typography, radius and spacing, including theme changes while open. The interface supports keyboard navigation and text equivalents for key states. No independent WCAG AAA certification is claimed.

1. Open **Overview** and expand the property review. The four shortcuts show eligible heat within six hours, conditional wind paths, current agency context and household checks. A detector alarm takes priority. The review records changes to the set of factors and the gaps affecting them. Counts are descriptive, with no numeric estimate of fire probability. A smaller count cannot establish safety. Automation comparisons require continuous evidence and pause across missing inputs or a restart.
2. In **Atmosphere**, compare up to eight groups, sorted by earliest conditional arrival. The total includes all matching groups. Each uses a nearby eligible observation and the existing surface-wind assumptions. Repeated samples of a group are not independent sources. A path is hypothetical and does not show verified smoke or fire spread.
3. With a fresh outdoor PM2.5 sensor, the first available window is stored before comparison. Only later, distinct samples inside those original bounds count. Two samples are required. A rise means at least 5 µg/m³ and at least 25% above the initial reading. These are descriptive software rules, not health limits. A new window waits an hour after the previous end. The last 60 windows are retained, with excluded cases separate. Other particle sources and incomplete sampling can affect agreement. There is no calibration against a known smoke plume.
4. **Incidents** charts the six densest retained heat groups in two-hour bins. It shows half-hour observation frequency and peak reported fire radiative power (MW) alongside agency changes. These are different timelines. They cannot establish changes in burnt area or containment.
5. Review up to 20 recurring 0.05° cells observed on at least three dates. Administrators can attach an industrial, agricultural or other interpretation. Labels are visible locally and never mute an alert. Choose Unreviewed to clear one. Up to 100 labels are kept per place.
6. In **Live map**, enable wind and the scenario layer for moving wind strokes and a widening uncertainty sector. Direction is derived from the selected surface wind. Movement is illustrative and disabled under reduced motion. No smoke concentrations are inferred. Select a date comparison to contrast filled marks today with rings from 1, 7, 30 or 90 days earlier. These are retained local dates, not full periods. The density layer also filters by three-month seasons. Standard retention is 30 days, extended retention 365, capped at 2,400 cell-days. Missing marks can reflect partial coverage.
7. **System** accepts an optional local satellite schedule sensor under Sources. Supply a current sensor with numeric latitude and longitude attributes within 0.02° of the property, plus a passes list. Each object needs a satellite name and an at timestamp with a UTC offset. For example, `{"satellite":"NOAA-21","at":"2027-01-03T10:20:00Z"}`. The card shows up to eight upcoming entries within 48 hours from a schedule reported in the last day. No orbit is guessed. Compare with [NASA FIRMS tracks](https://firms.modaps.eosdis.nasa.gov/map/) and [NASA staff guidance on satellite tracks](https://forum.earthdata.nasa.gov/viewtopic.php?t=5136). A pass is not a guarantee of clear conditions or timely publication.
8. In **Locations**, use the shared incident sequence to move between current matching agency IDs, compare distances, local alignment and watch status. Each property retains its own recipients and acknowledgement. Only places visible to the viewer participate. Acknowledging one never changes another.

## Commission and compare household equipment

Choose a device or map individual entities in the integration's Air step. Use **Household → Monitor commissioning** to review the assignment, units, cadence and seven-day report for each of four profiles. Home Assistant must expose real supported entities. No specific Tuya device or channel is assumed. Choose matching comparison areas only for co-located devices.

- An hour counts once when all channels report together. After seven days the report highlights fewer than 144 reporting hours out of the last 168, plus outstanding checks. This measures observed reporting, not continuous uptime or device accuracy.
- Missing, frozen, unsupported, duplicated and conflicting channels remain visible. The review flags sudden steps within five minutes of at least 100 µg/m³ PM2.5, 1,000 ppm CO₂, 15 displayed temperature units or 35 humidity points. Check actual measurements before interpreting a step.
- An increase in PM2.5 of at least 5 µg/m³ can record accompanying changes in other mapped channels, including VOC, CO₂, temperature and humidity. Deltas compare individual reports up to 15 minutes apart. They are context, not a cause classifier.
- Room response ranks paired outdoor-first rises by median lag and completed recoveries by median duration, after three examples each. A high room reading is at least 5 µg/m³ and 50% above its hourly baseline from five or more earlier dates.
- Purifier comparisons group runs by room and observed fan percentage. Unknown speed includes incomplete observations. The medians measure percentage points of particle reduction per hour and per Wh, with energy gaps shown separately. Occupants and outdoor conditions can affect comparisons. Use the service log below the report. The integration never operates the fan.
- Check smoke, gas and CO alarm state, batteries, maintenance and environmental inputs separately. Particle readings do not replace an alarm. A reporting status does not test the physical alarm.

## Playback and routing

In **Investigation**, choose a replay step of 5, 15, 30, 60 or 120 minutes, use the speed control and optionally pause at event changes. Set a reference while paused and advance to compare snapshots alongside the synchronised lanes. Open fullscreen using the header control. Up to 24 session bookmarks per property can contain a short annotation. They are held in the card, not written to HA storage. **Export review** saves a local JSON file with events, bookmarks through the selected time and a snapshot of wind, indoor and outdoor PM2.5 and recorded delivery decisions. Missing readings are null. The file can contain names and personal notes. Keep it private.

Under **Notifications**, use the administrator's routing replay to estimate volume before changing settings. Compare current rules with an inner-zone trial with or without a quiet-hours exception. It uses configured recipients or hypothetical device 0 when none exist. Replay applies historical snoozes, current exclusions, watch routing and simulated cooldowns to retained events. It shows up to 200 recent device decisions. The volume counts eligible events, not actual messages. Digest grouping, duplicates, delivery failures and device settings can change the result. No test sends an alert or changes a setting.

In integration options choose specific phones for inner-zone advisories during quiet hours. These standard advisories still require the category, zone and target to be enabled. Existing alarm overrides are separate. A regular reminder limit of 1–12 applies to each watched revision, with 0 preserving the old policy. The limit counts scheduled reminders, including ones suppressed at delivery. The independent two-stage escalation remains separately bounded. Acknowledge the current revision to stop reminders. A material update starts a fresh review.

### Ten additional visual triggers

The 120 triggers include the following new transitions. The new events expose time, previous evidence and current evidence. No new trigger sends a phone notification by default.

| Trigger | Transition |
|---|---|
| assessment_up / assessment_down | More or fewer property indicators with continuous coverage |
| aligned_sources | Two or more heat groups simultaneously match the wind scenario |
| source_near | A group newly falls inside the configured lead time |
| window_rise | First qualifying outdoor rise during a stored window, provisional until enough samples arrive |
| room_above | Room exceeds its personal hourly reference |
| room_slow | Current episode exceeds 1.5 times its typical completed duration |
| sensor_conflict | New channel concern or conflicting profile readings |
| fan_low | Latest measured reduction below the preceding retained range |
| readiness_drop | New household equipment or monitor concern |

## Global source review for 1.7

No new external polling is enabled. The following are review links. There is no blanket assumption of redistribution rights, machine-readable coverage or official incident resolution.

| Region | Evaluation and decision |
|---|---|
| Europe | [Meteoalarm](https://api.meteoalarm.org/) has access conditions. Retain the existing warning options and distinguish warning areas from confirmed incidents. |
| Canada | [Alberta open data](https://open.canada.ca/data/en/dataset/d3231d3f-1a83-4af3-b3d4-8c105f0e4929) offers regional status context. Verify field continuity and publication cadence before adding automated lifecycle changes. |
| Australia | [ACT Emergency Services](https://esa.act.gov.au/be-emergency-ready/warnings-alerts) publishes warning and dispatch information. Do not infer a fire or its closure solely from a dispatch. |
| New Zealand | [Fire and Emergency reports](https://www.fireandemergency.nz/incidents-and-news/incident-reports/) cover recent incidents. Keep human review pending a supported reuse arrangement. |
| Southeast Asia | [ASMC hotspot monitoring](https://asmc.asean.org/asmc-hotspot/) is observation context subject to cloud and sampling limitations. |
| Africa | [AFIS API](https://afis.co.za/afisapi/) has registration requirements. No credentials, automatic account creation or scraping added. |
| South America | [INPE open data](https://www.terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/index.html) remains a regional observation option. Publication intervals and retrospective products differ. |

### Validation scope

Tests use synthetic properties, mock services and a standalone simulation. The long-range exercise samples 1,095 dates in seven time zones. The 100-property exercise checks isolation and state size. Neither is a continuous live deployment. Browser checks include 320–5120 px layouts. Tests do not verify a handset, physical detector, orbital feed or a particular air monitor. No Fire Watch ZA component is required.

## Updates in 1.6.1

Correct the detector shortcut, zone timers, dense wind matching, reconnect handling and room-specific purifier recovery. Match satellite activity by acquisition slot and retention, capture late trends, filter stale or duplicate monitor suggestions and preserve corrected density history.

## Updates in 1.6.0

Explore conditional wind transport, satellite coverage and local incident evidence. Review personal air baselines, map recurring heat, simulate routing and replay changes with a themed command centre. Includes 110 visual triggers. New notification rules start off.

### Start with the command centre

The new Overview shows local data quality, a bearing and a 48-hour surface wind chart. Height encodes model speed, and the highlighted intervals indicate possible wind alignment. Selecting an hour opens Live map. Pick Everyday, Watch, Incident, Household or Wall display using the in-card selector. Turn on **Adaptive command centre** in the visual editor to prioritise the summary and shortcut as telemetry changes. It leaves the rest of your workspace intact. Automatic appearance inherits Home Assistant colours and typography. Manual colour modes remain available. Motion controls are user-started and respect reduced motion.

### Interpret possible transport

With optional forecasts enabled, Fire Watch checks up to 80 nearby eligible observations from the last six hours within 100 km. The first supported estimate in distance order is displayed. It assumes a hypothetical release now, then projects successive hourly surface winds at the monitored place onto the direction from that observation. It uses only the remaining part of the current hour. The configured minimum speed and alignment angle apply, with an upper angle limit of 60°. The comparison stops at a missing hour, calm or a turn outside the sector. The window requires both the faster and slower scenarios to reach the place within the available 48 hours.

The ±25% speed variation is an illustrative sensitivity test. The times do not show when smoke was released, observed or guaranteed to arrive. The calculation does not resolve terrain, plume height, emissions or weather along the route. **Never use this estimate to determine whether a place is safe.** Missing data and fewer observations cannot establish that an incident has ended.

In **Live map**, choose Animate wind or select an hour manually. The changing sectors reflect direction, gusts and turns. Now returns to the current forecast. This mode differs from Timeline, which follows archived observations. The historical density selector groups local observations into 0.05° cells. It retains the peak visible count per cell and local day, up to 2,400 cell-days within the 30-day or extended 365-day window. Select a three-month period to isolate seasonal patterns. A cell is neither an incident count nor a fire perimeter.

![Illustrative wind map and historical observations](wind-16.png)

### Compare incidents and observation coverage

- **Incidents** combines the selected agency record, retained heat groups, acquisition span, satellite sources, documented time and geometry matches, and local review history. A joint match uses a representative detection within six hours of the record and inside the published geometry. Review dismissed and manual matches separately. The agency controls its status.
- **Locations** shows shared current records among visible places, ordered by first recorded time where available. Each row includes distance and place-wide wind alignment. The order reflects collection history. It cannot demonstrate movement of fire or smoke.
- **System** compares detections on the previous two complete UTC days. Directional trends require 24 usable hours on both days, matching satellites and equal numbers of occupied half-hour acquisition blocks per satellite. A change must reach both two detections and 30% of the earlier count. Other states distinguish recurring activity, intermittent observations and insufficient comparison. Reporting delay compares the acquisition time with first receipt at this installation. These feeds cannot identify every satellite pass or establish clear skies.
- The **Coverage atlas** distinguishes potential coverage from successful feeds at your selected place. The world map works without a new provider request. Air quality can use local monitors and opt-in model data.

### Connect regional warnings

Under **Sources**, optionally select up to eight existing Home Assistant binary sensors that expose CAP warning fields. Choose sources you trust for your location. An active input needs a fresh report within one hour, an on state, Actual status, Alert or Update type, and valid timezone-aware onset or effective and expiry timestamps. Restored, cancelled, expired and malformed inputs cannot create an active warning. The dashboard shows provider attribution and event type. This bridge reads local entities. It does not authenticate the original publisher or create confirmed wildfire incidents. Existing agency feeds and MeteoAlarm handling remain independent.

The regional review keeps the following sources available for comparison. Direct polling remains gated on licensing and verified update, cancellation and closure semantics.

| Region | Evidence and integration decision |
| --- | --- |
| Europe | [Home Assistant MeteoAlarm](https://www.home-assistant.io/integrations/meteoalarm/) can supply regional warnings. Use the existing dedicated input for forest-fire warnings. |
| Canada | [Alberta wildfire status](https://open.canada.ca/data/en/dataset/d3231d3f-1a83-4af3-b3d4-8c105f0e4929) lists provincial coverage and licensing. The map alone does not validate a machine-readable closure lifecycle. |
| Australia | [ACT warning feeds](https://esa.act.gov.au/be-emergency-ready/warnings-alerts) need separation of dispatches, warnings and incident records. |
| South America | [INPE open data](https://www.terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/index.html) offers observation products at several intervals. Existing previous-day coverage continues. |
| Southeast Asia | [ASMC hotspot maps](https://asmc.asean.org/asmc-hotspot/) provide satellite context. Keep these distinct from incident records. |

### Configure a monitor and track service

In **Home safety** expand Suggested monitor mappings, then select a Home Assistant device in an empty Air profile in integration options. Automatic mapping runs when saving. It selects one numeric entity per supported channel, checking device class and units. To change the selection later, edit the individual channels. Unsupported, disabled or unavailable channels need review. Room and outdoor measurements are mapped separately. This works with entities already exposed to Home Assistant, without direct pairing or a vendor API. A consumer air monitor cannot replace a dedicated household alarm.

Air response shows the median at this local hour across previous days, for this weekday at the same hour and for this season at the same hour. Each comparison needs five prior days. Indoor timing is the median lag of retained, distinct outside-first episodes. Sources cannot be inferred from lag alone. The household view also shows battery and communication checks, purifier reduction in percentage points per hour and the difference from comparable runs. Select Record filter service and confirm after physical maintenance. One record per fan per 24 hours is allowed. A subsequent comparable session may trigger recovery after a previous decline. Manual service dates remain separate. No switch or purifier is operated.

### Edit zones and rehearse notifications

Use **Live map → Edit** to move a numbered vertex by tapping its replacement position, change colour, draw up to four interior exclusions, or copy an existing zone. Interior rings must lie within their outer polygon without touching or intersecting other rings. GeoJSON Polygon imports and exports support holes. Copies and imports start without phone recipients.

Select recipients for a positive custom zone and set a hold of 0–1,440 minutes. The visual entry trigger fires on crossing. The optional phone advisory waits for the hold, with cancellation on a coverage gap, interruption, edit or drop below threshold. Enable intelligence notices and select the intended phones in Notifications. The two new transport and coverage recovery switches start off. Rehearsal lets you choose a fictional event and local hour, then see target eligibility, sound and exclusion reasons. It never calls a notification service. Actual routing also evaluates cooldowns, duplicates, storage, profile and device policy.

### Replay and new automations

Timeline synchronises heat, agency events, particles, equipment, delivery decisions and automation events to the playback cursor. Select a lane's timestamp to jump to the most recent retained event in that lane. Archived winds and measured PM2.5 use the cursor. Missing intervals remain unknown.

![Synchronised timeline using simulated observations](sync-16.png)

| New visual trigger | Transition |
| --- | --- |
| `arrival_soon` | A supported conditional window enters the lead time, initially 120 minutes |
| `arrival_changed` | The same source's estimated arrival changes by the configured margin, initially 30 minutes |
| `activity_rising` | Increasing activity on a new comparable UTC day |
| `coverage_declined` | Satellite coverage becomes incomplete or fewer sources are reporting |
| `ingress_review` | A new sustained outdoor-first particle comparison merits review |
| `rooms_elevated` | At least two current indoor measurements show sustained elevation |
| `channel_restored` | A questionable monitor channel returns to reporting |
| `service_recovery` | A comparable run recovers following recorded maintenance |
| `shared_expanded` | Another active place joins an already shared agency record |
| `zone_coverage_restored` | Satellite reporting recovers for configured custom zones |

Testing includes synthetic inputs for 50 places, accelerated daily summaries over 730 days in eight time zones, browser widths from 320 to 3,840 pixels and mocked notification services. This does not validate handset delivery or any physical sensor model.

## Updates in 1.5.1

Refresh changed boundaries and live property membership, match wind to the air forecast, separate calendar coverage from gaps across midnight, protect weekly briefings on restart, mark incomplete zone counts, compare raw purifier efficiency, unify equipment counts, retain unaffected monitor history and refresh the calendar from live data.

## Updates in 1.5.0

Explore hourly wind corridors, evidence changes, exposure calendars and sensor health. Draw property zones, compare properties and purifier runs, replay changes, and save themed workspaces. Includes 100 visual triggers. All new phone options start off.

### Workspaces and playback

Leave the visual card editor on automatic to inherit your Home Assistant theme, including light and dark palettes. Use the workspace selector beside the place selector to switch between Everyday, Wind & zones, Incident, Household, Atmosphere, Playback, Portfolio and Wall display. In the visual editor arrange the desktop and mobile widgets, select their widths, choose a named workspace slot, set its opening page and visibility, and save the card. The six slots belong to the card and can be seen by its viewers.

In **Locations**, sort the portfolio by attention, alignment or equipment. Select a dot on the offline world map or choose Open place in the list for overlapping pins. The ring identifies the selected place. Each place keeps its own local clock, source status, monitoring area and incident acknowledgements. See the [simulated portfolio](portfolio-15.png).

In **Timeline**, choose a time range and use Play to next event to pause on a non-heat chapter. Use the timeline to inspect individual observations. Compare the cursor against a pinned time and check the archived wind, particles and sensor gaps. Export review saves the place name and listed events through the cursor to a local JSON file. Review the file for personal details before sharing. The history covers samples received by this installation. Replaying a quiet interval cannot establish that a fire went out.

### Smoke evidence and exposure

- On **Live map**, enable wind. The shaded sector widens with gusts and the change in direction between successive model hours. Use hourly controls to follow wind changes. Length is capped for display. The sector shows possible directions under surface wind assumptions. It cannot predict a plume boundary, spread, arrival or personal dose.
- Compare recent satellite heat within 100 km and six hours, conditional wind alignment, model PM2.5, elevated outdoor PM2.5 and paired rises. Each indicator can be unknown. They share inputs, so their count is neither a probability nor a fire classification. A failed input can make a comparison unavailable.
- In **Atmosphere**, choose a month and day in the exposure calendar. Durations require adjacent checks no more than three minutes apart with usable coverage. Intervals split at local midnight. The day records time aligned, time with at least one indoor elevation, peak current outdoor PM2.5, observed heat and agency counts, monitoring time and gaps. Counts are daily maxima of what was visible at a check. A blank day means no retained summary. Retention is 30 local calendar days, or 365 with extended history. Raw readings have separate limits.
- Inspect the median one-hour forecast error by local daytime (06:00–18:00), night, three-month period and compass sector. The Air option for adjusted comparison starts off. With 24 matched errors in the forecast wind sector, it subtracts the median error and floors the display at zero. The original model value remains visible and drives existing thresholds.

### Household, monitors and purifiers

In **Home safety**, check detector status, manual maintenance dates and input quality. Review timing by room and compare the most recent change and available samples. An outside-first rise is a timing clue. Indoor-only requires a sustained rise and sufficiently complete lower outdoor observations. Timing cannot identify the source. No controls operate your equipment.

Administrators can inspect candidate monitor entities grouped by HA device, then assign channels in **Air**. Add calibration notes to each of four profiles. Check reporting intervals, unsupported readings, disagreement history and constant readings (at least eight reports spanning an hour on selected channels). A stable reading can be genuine. A reporting device may still require a physical test.

Map distinct cumulative Wh or kWh meters for up to six purifiers. Use a price per kWh to display estimated session cost in your tariff currency. Zero hides cost. Consumption requires usable start and end readings without resets or long gaps. Compare percentage-point reduction per kWh and review the latest completed run against the median of at least three previous runs for the same room and fan, with duration within 25% and outdoor PM2.5 within 10 µg/m³. A review flag defaults to a drop of 20 percentage points. Set filter dates manually under **Equipment**. These checks cannot measure filter life or isolate the effect of the purifier.

### Zones and incident review

On **Live map**, an administrator can start drawing, tap at least three corners, undo mistakes, name the zone and set its threshold. Save up to 12 simple polygons of 3–64 vertices per place, within the existing monitoring radius. GeoJSON accepts a Polygon, Feature or FeatureCollection of closed single rings in longitude, latitude order. Review and save each imported zone separately. Exported coordinates are private location data.

A positive threshold checks distinct available heat observations within the past 24 hours. Zero creates an exclusion for these custom triggers only. It never suppresses agency records, detector indications or standard radius alerts. Changes, interrupted coverage and restarts require a fresh baseline. The boundary does not increase provider coverage.

In **Incidents**, inspect first and latest observation times, distance, confidence, radiative power and published boundary changes. Group comparisons use position, timing within six hours and available geometry. Processing is bounded on dense feeds. Missing overlap evidence may simply mean a comparison was skipped. Link, dismiss or restore an automatic association locally. The review log retains up to 180 changes. Local edits cannot modify official status or confirm that observations belong to the same fire.

### Notifications and visual triggers

The three new delivery settings are off by default. Choose a Monday summary at the local briefing hour, a second follow-up delay for unacknowledged tracked reports, or shared delivery of identical single-incident agency updates across places. The latter uses a five-minute in-memory window per recipient. Place-specific action buttons, household alarms and mixed messages stay separate. Existing device selection, routing and quiet-hour rules apply. A sent request cannot verify phone delivery.

The 100 visual triggers include these ten additions. Select the place when building an automation. Test with a log action before routing to a device.

| Trigger | When to use it |
| --- | --- |
| `support_gained` / `support_lost` | A change in the count of positive indications under comparable coverage |
| `outside_first` / `indoor_first` | A sustained paired or indoor-only rise worth reviewing |
| `channel_decline` | A newly questionable monitor channel or pair |
| `filter_decline` / `filter_due` | A comparable run falls below the chosen margin or a manual date is reached |
| `property_joined` | A further property joins an already shared agency report |
| `polygon_entry` | A custom zone crosses its count with new heat evidence |
| `duration_reached` | Daily alignment reaches the configured duration, initially 120 minutes |

### Regional review for 1.5

These references require manual review. No new region is polled automatically. We require a usable feed, permission to reuse it and representative incident, update, expiry and closure records before automating an incident source.

- Australia and New Zealand. [Victoria requests](https://support.emergency.vic.gov.au/hc/en-gb/articles/235717508-How-do-I-access-the-VicEmergency-data-feed), [Tasmania](https://alert.tas.gov.au/about-app), [ACT warnings](https://esa.act.gov.au/be-emergency-ready/warnings-alerts), [Northern Territory incident types](https://www.pfes.nt.gov.au/incidentmap/about.html) and [New Zealand incident reports](https://www.fireandemergency.nz/incidents-and-news/incident-reports/) need separate access or lifecycle checks. Dispatches and planned burns cannot automatically count as confirmed wildfires.
- Americas. Check access to [Alberta maps and data](https://www.alberta.ca/wildfire-maps-and-data) separately from [INPE observation exports](https://terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/). Satellite exports need observation-level validation.
- Europe and global. [EFFIS data access](https://forest-fire.emergency.copernicus.eu/downloads-instructions), [GWIS forecast products](https://gwis.jrc.ec.europa.eu/about-gwis/technical-background/fire-danger-forecast) and [MeteoAlarm services](https://api.meteoalarm.org/) serve different purposes. Map layers, danger forecasts and warnings cannot substitute for local incident closure records.
- Africa and Asia. [AFIS API access](https://www.afis.co.za/afisapi/) involves registration. [ASMC hotspot maps](https://asmc.asean.org/asmc-hotspot/) are useful for observation context only.

Validation includes simulated calendar retention across eight time zones, twenty simultaneous test places, mocked notification targets and responsive browser checks. It does not establish real-world monitor accuracy, long-term availability or physical handset delivery.

## Updates in 1.4.1

Fix forecast splits and coverage gaps, wind and outdoor sensor reconnects, multi-place alert identity, dense heat grouping, purifier threshold precision, settings history retention and dashboard revision and playback labels.

## Updates in 1.4.0

Follow forecast revisions, explore 1–48 hour model accuracy, compare four monitor profiles, investigate household and agency events, and customise the themed dashboard. Adds optional briefings, regional feed checks and 90 visual automation triggers.

### Review forecast revisions

Open **Overview → Forecast** or **Atmosphere → Forecast revisions**. Amber marks the current first window. Teal shows its earlier forecasts on the same time scale. The short code refers to a local window, never an incident. Adjacent periods stay distinct. Overlapping periods keep one identifier through a time shift. After a split only one child inherits the previous identifier. On merge an absorbed period is marked combined. Peak values are hourly model PM2.5 in µg/m³. Horizon roll-off, a source leaving the six-hour screen and interruptions in coverage do not generate withdrawals. The change log holds up to 320 revisions within the selected detailed retention. Alarm automations honour heat filters, so a filtered period may differ from the display.

![Model revision history and wind changes, simulated](atmosphere-14.png)

**Model accuracy** compares the forecast saved at each 1, 3, 6, 12, 24 and 48 hour lead with the mean of available outdoor PM2.5 samples in the completed target hour. The most recent forecast seen from the target lead up to one hour before that cut is used. Missing forecasts stay blank, including the first two days after setup. Late measured samples can revise the comparison. Bars show mean absolute error. Positive bias means the model was higher. Review sample counts before comparing horizons. Scores cover up to 30 days or 90 with extended history. No extra model requests are made.

**Wind shifts** uses the largest turn between successive usable hours in the next six hours, requiring at least two comparisons above the wind speed minimum. Change the threshold in Zones. **Outdoor reference** compares the same local hour on at least five previous dates in the same three-month season (Dec–Feb, Mar–May, Jun–Aug, Sep–Nov). The unusual reading threshold is the median plus the larger of 10 µg/m³ and 50% of the median. It is an observation comparison, independent of smoke origin.

### Map real monitor channels

In the integration options open **Air**. Assign up to four named monitor profiles with up to 12 distinct sensor entities each. Map devices after Home Assistant exposes them. No direct Tuya access or device-specific protocol is assumed. Supported channels include PM2.5, PM10, CO, CO₂, temperature, relative humidity, VOC, formaldehyde, AQI and battery, subject to device class and unit checks. Unrecognised, restored or stale samples remain unavailable. Profiles are for display and diagnostics. Keep the primary outdoor, indoor and room mappings for historical analysis and separate binary detector mappings for alarms.

Enter the same comparison area for two co-located monitors. Each needs one usable PM2.5 channel. Reports must be within five minutes. Both timestamps must advance for a new pair. Three consecutive differences at or over the margin flag disagreement. Six exactly matching pairs with changing values flag possible duplication. This cannot determine which sensor is correct.

**Home safety** includes room recovery medians after three complete comparable events and lag from paired rises. Review individual changes alongside the prior room comparison. Purifier sessions show percentage change after versus before a run, duration, during-run median and outdoor context. A zero starting value is excluded. The optional cumulative Wh or kWh sensor applies only to the first purifier. Estimates need samples within five minutes of both ends, gaps no longer than 30 minutes and no counter resets. Simultaneous equipment, ventilation and indoor sources can affect the numbers. No device control or causal inference is involved.

![Monitor comparison and session history, simulated](house-14.png)

### Reconstruct an incident

Choose a report under **Incidents**. Review the same agency identifier across monitored places, with independent distances, bearings and watch settings. The thread interleaves agency changes, watch edits, acknowledgements and notification service outcomes. The link to an observation group is geographic only. The heat history shows first and latest acquisition, observation age, largest acquisition gap and latest source confidence. Group links use a 3 km threshold between recent observations from up to 100 groups. A separation records a change in proximity. It does not imply fire movement, a merger of fires or extinguishment.

In **Timeline** use the cursor to review the last saved forecast change, equipment transition, notification decision and agency update at or before that time. Map, room graphs and weather follow the cursor. Use availability time to exclude satellite data received later. Live household status is separately labelled. The timeline can only show retained events. Interrupted collection cannot reconstruct missing changes.

### Configure layouts and briefings

In the dashboard visual editor, change desktop widget widths (full, half, third or two thirds) and use the mobile arrows for a separate order. Save and apply layouts A, B or C on each card. These include widget order, sizes, page visibility and navigation order. Save the card in Home Assistant to keep changes. Narrow dashboards stack widgets. The card inherits Home Assistant colours, typography, border, radius and spacing variables and supports live changes and reduced motion.

![Custom three-column layout with simulated observations](layout-14.png)

Under **Notifications** preview the daily briefing. Daily and forecast-change advisories start off. Enable them separately in the integration options. The briefing uses the place's local hour once per date. Startup during the hour, quiet hours, snoozing and excluded profiles can skip a delivery. Forecast notices cover new, earlier, extended or withdrawn conditional alignment. Withdrawal has no clearance meaning. In a watched report choose a one-off follow-up after 15, 30, 60, 120 or 360 minutes without acknowledgement. A material change restarts the timer. Acknowledgement or explicit closure cancels it. This uses the existing agency reminder category, separately from zone routing. It never overrides phone preferences. Service acceptance does not guarantee delivery.

### New automation triggers

| Visual event | Meaning and extra information |
| --- | --- |
| `period_new`, `period_extended`, `period_withdrawn` | Conditional alignment changes with local period identifiers. |
| `wind_variable` | The largest comparable turn crosses the configured angle. |
| `outside_unusual` | A measured outdoor reading crosses the local reference threshold. |
| `monitors_disagree` | New sustained discrepancy in one or more comparison pairs. |
| `slow_return` | An ongoing room event exceeds 1.5 times the typical return duration. |
| `fan_reduction` | A completed session reaches the selected reduction after the 30-minute post-run window. |
| `additional_place` | An agency record already observed here also appears at another current place. |
| `equipment_degraded` | A monitored input first becomes unavailable, stale or degraded. |

**System → Automation checks** shows recent transitions. Restart and evaluation gaps over three minutes establish a baseline. Diagnostics include counts without monitor names or individual readings. Changing channel assignments or comparison areas resets the related local analysis history.

### Regional checks for 1.4

[ACT Emergency Services Agency](https://esa.act.gov.au/be-emergency-ready/warnings-alerts) publishes CAP dispatch records. A sampled bushfire entry gave a resource response and no control status. A dispatch, cancellation or missing bulletin cannot establish incident confirmation or resolution. The disabled feed has a [sanitised schema sample](../tests/fixtures/act_dispatch.xml) adapted from ACT ESA under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with synthetic time, identity and location. Run `python tools/feed_review.py` offline. Updates and cancellations in tests are synthetic. The [Tasmania Fire Service](https://www.fire.tas.gov.au/Show?pageId=xmlFeedsHome) statewide XML endpoint returned HTTP 410 during review. [TasALERT](https://alert.tas.gov.au/about-app) restricts reuse. Both regions remain manual references. No extra feed is polled.

**Validation scope** includes a 180-day accelerated score-retention scenario, ten simulated places across time zones, mocked notification targets, interrupted feeds, paired monitors, replay and desktop/mobile theme changes. These tests do not validate physical sensor accuracy or actual Companion delivery.

## Updates in 1.3.1

Correct forecast window matching, immediate onset, precision and reconnect behaviour. Align multi-place events, isolate purifier runs, distinguish omitted digest details, validate saved forecast scores and include late outdoor readings against the original forecast.

## Updates in 1.3.0

Explore a conditional 48-hour smoke outlook, wind shifts and model checks, compare monitored rooms and fan sessions, and replay paired maps with agency history. Includes air monitor setup, equipment readiness, per-incident reminders, adaptive Home Assistant styling and 80 visual triggers.

### Start with the 48-hour outlook

On **Overview**, select **Now – 24 h** or **24 – 48 h**, then choose an hourly bar to open **Atmosphere**. The first column represents the current model hour. Each window shows its duration and, when available, the highest modelled PM2.5 and its time. This is conditional screening. It holds the locations of recent satellite detections fixed while the wind changes. No future detection, smoke arrival, fire growth or clearance is established.

- **Evidence quality** grades the available inputs. An unknown current alignment or fewer than 12 hours with both alignment and particles gives *Insufficient*. Local wind disagreement or at least three limitations gives *Limited*. Other limitations give *Moderate*. *Strong* requires complete input checks. Available inputs can still be inaccurate.
- **Atmosphere** lists the underlying limitations and the available satellite feeds. The last detection is the latest retained local observation. Its age does not measure the satellite revisit interval. Regional model error uses completed hours with an outdoor reading and an earlier forecast saved at least an hour ahead. Positive bias means the forecast was higher. Mean absolute error ignores direction. The 90-day option needs extended history. Low counts reduce comparability.
- On **Live map**, select the station or an hourly model wind. Shaded sectors around detections illustrate a direction and angular tolerance. Their lengths have no travel-time or plume-distance meaning. Animated wind respects reduced motion. **Locations** compares evidence, detector reporting and modelled particles using the currently selected place clock.
- Leave the card theme on automatic for Home Assistant colour, font, spacing and border settings. Keyboard focus, text, marker shapes and hatching supplement colour. The offline preview uses synthetic readings. See the [mobile dashboard](mobile-13.png) and [forecast view](atmosphere-13.png).

### Set up a monitor and compare rooms

1. Use **Home safety → Connect an air monitor → Discover** as an administrator. Pair your monitor through its own HA integration before discovery. Verify names and units against the physical display. Discovery only reads accessible entities.
2. Choose **Map** and open the integration settings. Configure the intended place. PM2.5, PM10, CO, CO₂, VOC, HCHO, temperature, humidity and manufacturer AQI are optional. Leave unsupported channels blank. Manufacturer AQI is context only. A particulate monitor cannot substitute for a dedicated alarm.
3. Choose **Verify** and check the latest readings. Review the report interval, invalid units and constant data. The dashboard counts configured detectors separately from battery and monitor sensors. No physical Tuya device has been verified for this release.
4. Compare rooms by first elevated sample, largest rise or outdoor lag. A paired rise uses time-ordered sustained readings, with a maximum two-hour lag. Indoor activity can also contribute. The personal baseline now groups observations by local date and hour, including in fractional-offset zones.
5. Fan statistics require an observed off → on → off session, comparable readings before and after, and at least two readings with no gap over 30 minutes during operation. Medians are observational. Post-run statistics can change as readings arrive. Up to 2,160 recent reports per indoor channel are retained for fan comparisons when enabled, within your configured retention. The integration never controls the purifier.

### Investigate and replay

In **Incidents**, select an agency record to compare status, distance, nearby observations, monitored places and recorded changes. For repeated heat, assign a local classification and optionally defer the next visual review by seven days. Review dates are local to this browser and user. Classifications do not establish a cause.

In **Timeline**, move to the first frame and choose **Set A**. Seek, play or enter a second UTC date and time for B. The north-up maps share a scale and location. Coastlines, observations and retained agency outlines are shown where available. A stays pinned while B follows playback. The heat receipt filter excludes observations whose receipt time is unknown. Other layers keep their individual source times. An absent outline is not a resolution.

In **Notifications**, choose a review schedule for each watched report. Use the place default, turn reminders off for this incident, or select 1, 3, 6, 12 or 24 hours. Check the routing and cooldown rules below. Acknowledgement applies to the current revision. Resolution requires an explicit agency status. A combined digest has no single notification group when it includes multiple reports. Its service result appears against the covered records. This does not verify phone receipt.

### Ten additional Home Assistant triggers

| Trigger | Condition |
| --- | --- |
| Earlier outlook | Next conditional alignment advances at least an hour |
| Wind turns | Changed model wind aligns with previously received nearby heat |
| Wind disagreement | Station and model newly disagree on alignment |
| Outdoor forecast exceeded | Reading crosses the saved model value plus the configured margin, default 10 µg/m³ |
| Timed indoor rise | A new paired rise meets the minimum delay, default 15 minutes |
| Unusual rooms | At least two indoor sensors newly exceed their personal baselines |
| Fan comparison | A finished run has sufficient comparable samples |
| Detector gap | Previously complete detector reporting becomes incomplete |
| Shared agency report | Another current place sees the same active agency and report ID |
| Evidence declines | Input quality falls to limited or insufficient |

The first evaluation and gaps over three minutes initialise the new transition checks without sending a backlog. Thresholds are under **Air and weather sensors**. These triggers do not enable phone messages. Diagnostics include sample counts and quality indicators without raw sensor histories.

### Regional review for 1.3

**System → Regional references** opens the following sources on request. No extra background polling or new automatic incident feed was introduced.

- [ACT ESA](https://esa.act.gov.au/be-emergency-ready/warnings-alerts) distinguishes CAD dispatches from warnings. [Tasmania Fire Service](https://www.fire.tas.gov.au/Show?pageId=xmlFeedsHome) requires update timestamps and a disclaimer on republished feed content. Retain references until wildfire identity, updates and explicit resolution can be verified.
- [Alberta](https://www.alberta.ca/wildfire-maps-and-data) describes account requirements for its geospatial portal. [Fire and Emergency New Zealand](https://www.fireandemergency.nz/incidents-and-news/incident-reports/) publishes seven-day reports. Neither reference enables a new live incident lifecycle.
- [EFFIS](https://forest-fire.emergency.copernicus.eu/downloads-instructions) publishes map services. [INPE](https://terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/) distinguishes hotspot downloads and provisional fire-event products. Existing optional coverage is unchanged.

## Updates in 1.2.1

Correct earlier forecast revisions, late heat arrivals, room identities, multi-incident notification groups, feed recovery timing, short fan sessions, fractional time zones, receipt-time playback and saved history validation.

## Updates in 1.2.0

Explore the conditional 24-hour smoke outlook, indoor response times, personalised baselines and read-only fan histories. Follow tracked observations, investigate boundary changes and replay satellite heat by observation or receipt time. Includes adaptive Home Assistant layouts, opt-in satellite imagery, grouped agency updates, delivery diagnostics and 70 visual automation triggers.

### Reading the 24-hour outlook

Open **Overview** and select any hourly column to inspect the corresponding wind and model PM2.5 in **Atmosphere**. Bar height represents modelled particles. Orange marks wind alignment with recent heat, conditional on that heat still being relevant. A blank wind result is unknown. Check the coverage counter, hourly details and local wind disagreement before drawing conclusions. The ranking can also take account of current outdoor readings and plume reports. The model cannot predict an exact arrival time, identify the source of particles or verify a fire.

### Comparing rooms and fan sessions

After pairing a monitor with Home Assistant, open the integration options. Map **only** the entities that actually appear, verify units, then compare reports on **Home safety** with the device display. Check the report interval, age and changes over time. Tuya availability varies by model. This workflow was tested with simulated entities. No particular monitor or gas alarm is certified by this integration.

- Compare changes in outdoor and room PM2.5 by time. A lag describes observations and does not establish infiltration or causation.
- The baseline retains the last eligible observation per local date and hour. A comparison needs at least three prior observations for that local hour. Seven days includes all days. The 30-day and optional extended 90-day medians match weekdays or weekends. An unusual reading exceeds or equals the longest available median plus the greater of 10 µg/m³ and 50% of that median.
- Optionally select up to six fan entities for purifiers. After observing off then on, Global shows PM2.5 medians from the preceding 30 minutes, the run and the following 30 minutes, where available. Gaps over three minutes and restarts interrupt observation. The five latest eligible sessions provide context only. Global never starts or stops a fan.

### Investigating a change

1. Review **Locations** for shared agency identifiers and distance ordering. In **Incidents**, compare recent and previous six-hour detection counts, the source mix and published boundary changes. Group labels such as controlled burn are local annotations. Check the filter history before relying on a quiet alert log.
2. Open **Live map** and adjust layers, opacity or distance measurements. Archive imagery is opt-in. Choose a UTC date and select **NASA satellite**. The initial date is 1 September 2025, a tested archive example. Visible tile requests disclose the viewed area and your IP to NASA. [NASA GIBS](https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/1.0.0/WMTSCapabilities.xml) provides [Terra true colour imagery](https://gis.earthdata.nasa.gov/portal/home/item.html?id=780c03ffe3dc42e8bb03ca3b07bb283e). Zooming past level 9 enlarges the same pixels. Cloud, blank tiles and delayed dates are possible. A failed tile restores the local plot. The date of the background is independent of the heat markers.
3. On **Timeline**, move the slider and mark a start, then a later end. Play the range at up to 16× or compare the selected time with a saved frame. The receipt-time option applies to satellite heat only. It hides points that arrived after the frame and older points without a recorded receipt time. Other layers retain their own timing. A gap in detection never implies extinction.

### Customising the dashboard and delivery

Leave the theme on automatic to inherit the active Home Assistant colours. Drag overview sections or use the arrow buttons in the visual editor. Check the layout on your smallest screen. The standalone preview uses simulated data and the browser colour scheme.

Grouping is optional. Related messages use a [Companion notification group](https://companion.home-assistant.io/docs/notifications/notifications-basic/#grouping) scoped to the monitored place and report or heat group where possible. Physical alarms are separate. Use the simulation before enabling phone delivery. The decision log records service outcomes, which cannot prove the handset received or sounded a notification. **System** includes the version, baseline history counts and recent growth.

The ten additional visual triggers cover an approaching alignment window within three hours, increases and decreases in exposure evidence, paired room changes with smoke context, sustained changes in multiple rooms, a return near typical indoor levels, a returning heat group after six hours, additional evidence at a watched boundary, an unreliable monitor and recovery after two healthy checks. Automation actions are yours to configure.

## Updates in 1.1.1

Keep room transitions stable on reconnect, dispatch idle filter expiry, recheck delayed evidence against its original groups or rooms, detect rapid PM2.5 changes inside a quarter hour, retain previous boundaries through gaps, track additional support per group, separate replacement monitor episodes and preserve complete forecast windows.

## Updates in 1.1.0

Investigate heat groups and replay the latest incident with synchronised particle graphs. Review independent room events, local annotations, forecast errors, daily conditions and provider health. Customise the Home Assistant themed overview, animate measured or forecast winds, compare places and use ten new automation triggers. Additional evidence notifications are opt-in.

### Using the investigation tools

Back up Home Assistant before updating. Keep the existing Global entry, restart HA and reload the dashboard. No YAML or new credentials are required. Existing phone opt-ins remain in effect. Select **Monitor only** to disable built-in phone messages. Review your own HA automations separately. Global does not load Fire Watch ZA.

1. **Smoke potential** combines surface wind alignment, recent satellite heat, overhead smoke, regional modelled particles, outdoor readings and the timing of indoor changes. Select **Why** for the evidence key. Multiple clues requires alignment or overhead smoke together with elevated model or outdoor particles. Local-hour baselines and the number of reference days are shown in Home safety. These are screening rules. A missing signal cannot establish safety.
2. **Independent episodes** start at the first observed reading at or above the configured limit. Duration covers observed samples. A later low reading is shown separately from a return to the local baseline. Gaps above 30 minutes interrupt the episode. A return requires three qualifying readings and a baseline from at least three earlier local dates.
3. **Monitor compatibility** in Home safety lists visible PM2.5, PM10, CO, CO₂, VOC, formaldehyde, temperature and humidity candidates for administrators. Check class, location, report time and unit in HA. Choose the correct entities in Configure → Air. A name match for HCHO is only a suggestion. Tuya hardware, exposed metrics and calibration have not been verified. No monitor value can generate a physical-detector alarm.
4. **Particle journal** searches rooms, dates and annotations. Inspect peaks, wind and nearby heat at the first check. The latest 256 events within the configured 1–7 days are retained. An administrator can add a possible source and a 240-character note. Other dashboard users cannot read these notes. They are stored locally in HA and may be included in backups.
5. **Atmosphere** compares the earliest retained forecast made at least an hour in advance with that hour’s mean outdoor readings. Positive bias means an overestimate. Examine absolute error, unmatched hours and forecast wind sectors. Enable extended history for 90 days of comparison. A single observation can represent an hour.
6. **Incidents** combines agency revisions, boundary snapshots, watch acknowledgement and recent place-wide notification decisions with current groups. Open a group and jump to a specific acquisition with its outdoor PM2.5 context.
7. **Corroboration** separates repeated timestamps, named source feeds and nearby reports. Multiple pixels can be part of one observation pass. A matching feed or a short distance cannot confirm a shared incident.
8. **Temporary heat filters** are available to administrators on Live map. Open the panel, select Draw circle, then select a centre within the watch radius and a second point 100 m to 10 km away. Choose 1, 6, 24 or 168 hours. Up to 20 circles remain visible to place readers. Labels are shared. Filtered observations remain on the map and can affect the displayed assessment. Their omission from heat alerts and derived triggers can hide a new event. Remove a circle to restore evaluation. At expiry, prior observations are remembered and current conditions can change other triggers.
9. **Timeline → Fire conditions calendar** groups sampled maxima, warnings, reports, alarms, gaps and particle timing by UTC date. Totals are limited to months with complete recorded coverage. Fire Weather Index depends on a configured forecast source.
10. **Regional coverage** remains opt-in. See the [feed review](#regional-feed-review) below.
11. **Overview** opens on the selected HA theme with the map, highest usable indoor reading and the current evidence strip. The briefing and forecast remain available further down.
12. **Wind layers** compare model now, selected forecast hours and a valid HA station. Wind particles and sectors show direction and relative speed only. Current heat is held fixed in forecast views. Replay uses archived model wind. Sector opacity is independent. Reduced motion disables the animation.
13. **Replay last incident** jumps to the latest retained agency change, falling back to a heat group. Chapters include monitor and phone history. Step by hour, enable automatic pauses for non-heat chapters, set comparison A and move the cursor for B. Gaps break the traces. Save up to six time, speed, zoom and pause settings per user and place in this browser. Sessions expire with history. No notification is sent by replay.
14. **Locations** supports favourites, attention or indoor PM sorting, local clocks, profiles and a shared map. Favourites are kept in this browser. Very distant sites can lie outside the local viewport. Regional observations can overlap.
15. **Visual card editor** controls map placement, height, density, forecast and smoke widgets, graph duration, speed and wall rotation. Rotation is off by default and pauses during replay, interaction, loss of connection, hidden tabs and priority or alarm states.
16. **Five kinds of phone updates** cover nearby heat, multi-source groups, agency reports, outdoor-before-indoor rises and physical alarm edges. These can occur independently. The two new evidence types require both the evidence master switch and their own opt-in. Profiles, target exclusions, snooze, quiet hours and cooldowns apply. Urgent alarm sound is reserved for separately enabled physical detector transitions.
17. **Companion review** links on eligible agency updates open the configured dashboard. Review the current revision before watching or acknowledging. Open the map, replay, household view or snooze advisories for 30 minutes from the incident page. Opening a URL cannot modify a watch. Snooze never silences the physical detector category.
18. **60 visual triggers** include paired room rise, individual monitor return, outdoor jump, multiple elevated rooms, unusable monitor, stale alarm report, extra satellite support for a watched report, a published boundary at least 100 m closer, filter expiry and sustained priority. Outdoor change defaults to 15 µg/m³ between adjacent samples. Priority defaults to 30 minutes and resets after an interruption. Trigger payloads include affected names or distances where applicable.
19. **System → Run local health check** uses cached data. Inspect recent provider status changes, latency and hits, sensor compatibility and delivery exclusions. The snapshot estimate covers serialised dashboard data only. An accepted service call cannot prove phone delivery.
20. **Validation** uses simulated feeds, legacy backup shapes, multi-year dates, clock changes, disconnected sensors, mock notification services, isolated HA Core and multiple browser engines. Physical devices and real emergencies are outside this test environment.

### Regional feed review

The following candidates were reviewed for access and reuse. This release adds no background polling for them.

| Region | Finding and integration decision |
| --- | --- |
| Europe | [EFFIS downloads](https://forest-fire.emergency.copernicus.eu/downloads-instructions) include WMS layers. Keep image layers distinct from incident records. [MeteoAlarm](https://api.meteoalarm.org/) documents public distribution and authenticated services. Keep the selected HA warning bridge. |
| Australia | [ACT ESA](https://esa.act.gov.au/be-emergency-ready/warnings-alerts) separates incident feeds and warnings and identifies CC BY 4.0 terms. Sampled CAP and GeoRSS responses did not establish a reusable wildfire lifecycle. Keep the feeds disabled pending matched fire updates and closure examples. [Tasmania Fire Service](https://www.fire.tas.gov.au/Show?pageId=xmlFeedsHome) points to alerts and RSS. [VicEmergency](https://support.emergency.vic.gov.au/hc/en-gb/articles/235717508-How-do-I-access-the-VicEmergency-data-feed) restricts feed access. |
| Canada and New Zealand | [Alberta](https://www.alberta.ca/wildfire-maps-and-data) lists maps and account-based data access. [Fire and Emergency NZ](https://www.fireandemergency.nz/incidents-and-news/incident-reports/) publishes historical incident reports. Keep these as references pending a verified reusable live source. |
| Brazil and Southern Africa | [INPE](https://terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/) offers ten-minute files. Keep conservative polling until overlap and quota tests support faster updates. [AFIS](https://afis.co.za/afisapi/) uses login and separate archive access. No account or ZA dependency is introduced. |

## Updates in 1.0.1

Track concurrent room events independently and suppress duplicate episodes on reconnect. Preserve linked warning cancellations and expiry through short gaps. Mark old active detector reports as unverified, restart satellite outage timing after missed checks and compare each particle sample with its own local-hour baseline.

## Updates in 1.0.0

Fire Watch Global 1.0 adds a guided setup, property attention levels with reasons, room and outdoor PM2.5 comparisons, an equipment review panel and six notification profiles. Inspect agency history, jump between observed events, adjust map layers and explore the 48-hour wind and particle outlook. The dashboard follows Home Assistant themes and supports compact and wall layouts. Includes 50 visual triggers, five new entities and redacted diagnostics. New regional references are informational. Validation used accelerated time, browser fixtures, a test Home Assistant Core and simulated notification services. No real phone or physical detector tests were performed.

### Start here

Add one entry per property. The setup and options screens walk through eight steps.

1. Check the property name, coordinates, country and IANA time zone. For a remote place, these may differ from Home Assistant's own settings.
2. Set the monitoring radius, advisory radius, zone limits and thresholds. Muted cells remain in the display. The derived heat, wind and attention triggers use filtered evidence.
3. Choose optional sources. Satellite monitoring runs without an API key. Open-Meteo models remain optional. Read the provider terms below before enabling them.
4. Assign any compatible physical detectors, battery entities and the next equipment review date. This is a single local calendar date. Set the next one after a review.
5. Link actual air and weather entities. Additional rooms accept up to eight distinct PM2.5 sensors. Check their units and choose enough history for comparisons.
6. Select a delivery profile, categories, phones, quiet hours and exclusions. Leave phones empty for local monitoring.
7. Choose Standard, Compact or Wall display and detailed history retention. The visual card editor can override the property layout.
8. Review the property, counts and profile before saving. If validation identifies a conflict the wizard returns to the relevant section.

Existing entries keep their entity identifiers. Existing settings default to Home and Standard unless overridden. Upgrading does not opt you into any new feed or phone. Back up Home Assistant before an upgrade. Restore the integration and its corresponding storage together if reverting. The release ZIP contains software only. Changing the monitoring centre or radius starts a new history.

### Read the dashboard

**Overview** places the property briefing, priority report and map together. Select **Why this level** for timestamps and input availability. The headline and the attention sensor reflect visible data. The attention-change automation respects muted cells and can therefore differ. The local rules do not make requests to an AI service.

| Display | Rule |
| --- | --- |
| Alarm | A selected physical detector reports an active state. Check its individual timestamp. |
| Priority | An inner-zone agency report, active linked regional warning, sustained particle threshold or paired outdoor and indoor rise. |
| Watch | Other current agency, heat or particle evidence, or at least one smoke indicator. |
| Incomplete | Satellite coverage incomplete or briefing unavailable, without a higher indication. |
| Monitoring | No listed threshold met with current satellite inputs. |

Coverage gaps remain visible alongside higher indications. These are attention labels. They cannot verify a wildfire, smoke exposure, safe conditions or extinction. A three-minute-old briefing is hidden until refreshed. A physical detector remains separate from environmental screening.

**Atmosphere** includes 48 hourly model slots. Select any column to inspect the underlying hour. Direction labels refer to the wind source. Heights are PM2.5 forecasts, amber indicates possible alignment and hatching identifies missing wind context. A blank particle bar can indicate unavailable model data. The screen assumes recent heat persists. No arrival or clearance time is asserted.

**Live map** offers per-layer opacity for heat markers, reports, smoke polygons and wind arrows. Use **Remember layers** to keep settings for this browser, account and property. Street map downloads stay opt-in. **Reset layers** restores the card defaults. Cluster counts group nearby markers at the current zoom. The representative marker uses the latest observation and lists the contributing instruments. Zoom in to inspect individual observations.

**Focus replay** enlarges the map and removes secondary panels. Combine it with fullscreen when supported. Previous and next event jump between retained heat timestamps, agency changes and local milestones. Hourly play, speed, bookmarks, archived boundary comparison and return to live remain available. Wind and PM2.5 samples follow the selected time. Blank samples and hatched hours indicate gaps. Published outlines are never interpolated. A missing or older report does not establish resolution.

**Incidents** adds an agency history per retained identifier. It records first local receipt, last local receipt, closest usable published edge and up to 32 changes for each of 160 recent identifiers. Closest and first are running values for that retained record. Detailed changes follow the configured retention. Nearby heat timestamps use current group matches and cannot establish a causal link to a report. Resolution requires an explicit agency status.

### Household evidence

The room chart covers the latest 24 hours of recorded samples. Summary values cover retained observations and show measured peak, observed duration, elevated duration and up to five episodes. Gaps over 30 minutes break a sequence. An apparent decrease without samples cannot end an episode. The typical-hour comparison is anchored to the last actual sample. Missing data and reconnecting a sensor do not generate a new return for an already recorded episode.

**Possible particle infiltration** is a screening rule. It requires a current, observed rise from below to at least the configured outdoor threshold, followed within two hours by a similar indoor transition. Both must remain elevated for at least 15 observed minutes. The indoor history must cover the outside onset, with no gap over 30 minutes. A sustained reading separately requires 30 minutes. The rule does not identify the source. Compare wind, forecast particles, plume information and the local baseline separately. Indoor activities can also produce particles. A dash indicates no qualifying pattern or insufficient data. Check the individual sensor states.

The equipment panel displays last reports, battery percentages and review date. A battery at or below 20% is marked low. A report older than one day needs review. The panel does not perform a hardware self-test. Physical alarm sound requests still require the explicit detector opt-in and a qualifying off-to-on transition.

### Delivery profiles and automations

| Profile | Eligible built-in phone categories |
| --- | --- |
| Home | All explicitly selected categories |
| Away | Home categories except escalation summaries |
| Sleep | Physical detector alerts only |
| Holiday | Agency, evidence and physical detectors |
| High attention | Home categories with highlighted advisory titles |
| Monitor only | None, including physical detectors |

A profile only restricts already selected destinations and categories. Existing quiet settings, exclusions, zone rules and cooldowns still apply. High attention never requests a critical sound for satellite heat. Profiles do not mute independent HA automations. Review those separately. The test preview and routing replay send nothing. Phone counters record service outcomes, not proof of handset delivery.

Five additional entities cover property attention, number of positive smoke indicators, possible infiltration, equipment review due and a one-hour satellite gap. The count is unavailable when all inputs are missing. Its denominator varies. Use the card to see which inputs are present.

The original 50 visual triggers include nine additions for attention changes, room threshold crossings, paired particle rises, sustained particles, persistent satellite gaps, equipment review dates, multiple indicators, recorded warning expiry and a source unusable at three successive refreshes. Room events carry the relevant room names. A warning reaching its expiry time is distinct from an explicit cancellation. Provider checks may reuse a cached response. A threshold reflects the observed data, not provider uptime.

**System** lists local setup checks, feed health and troubleshooting suggestions. The native integration diagnostics export uses an allow-list of version, counts, retention, storage flags and selected provider totals. It omits coordinates, names, room values, service identifiers and keys. Keep regular HA backups. Unreadable history can prevent startup to avoid overwriting saved data.

### Regional coverage matrix

The atlas is a directory of potential coverage. Check the timestamp and status at each place. Only configured and eligible sources are requested. The review below added references, with no new automatic polling.

| Region | Integrated coverage | Additional source reviewed for 1.0 |
| --- | --- | --- |
| Worldwide | NASA satellite detections, optional weather and modelled particles | Individual passes and forecast coverage vary |
| Europe | Optional local HA MeteoAlarm and FWI inputs | [EFFIS downloads](https://forest-fire.emergency.copernicus.eu/downloads-instructions) document WMS layers. A risk layer does not identify a confirmed incident. |
| Canada | British Columbia and optional national data | [Alberta wildfire maps and data](https://www.alberta.ca/wildfire-maps-and-data) link to GIS downloads. Provincial record matching is unverified. |
| Australia | NSW, Queensland and optional SA and WA data | [ACT Emergency Services](https://esa.act.gov.au/be-emergency-ready/warnings-alerts) lists alert feeds. Redistribution and incident mapping need verification. |
| New Zealand | Satellite and model coverage | [Fire and Emergency NZ](https://www.fireandemergency.nz/incidents-and-news/incident-reports/) offers a seven-day extract with completeness limitations. |
| South America | Optional previous-day INPE context | [INPE open data](https://terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/) also lists higher-frequency products. No additional stream is enabled. |
| Southern Africa | Global satellite and model sources | [AFIS](https://afis.co.za/afisapi/) documents authenticated data access. No credentials or Fire Watch ZA installation are required. |

The existing US agency and boundary sources, optional NOAA and NWS layers and regional restrictions are described below. Locales include English, Spanish and Brazilian Portuguese. Source material, some technical labels and generated messages may remain in English.

### Validation and limits

Automated testing covers installation, editing and unloading in temporary HA Core, a prior storage shape, backup round trips, malformed history, network and storage errors, quiet hours and simulated phone calls. Accelerated tests include seven days of minute ticks with a restore, 366 days of hourly operation with a 72-hour outage, 25 test monitors and a 1,000-report batch on one monitor. Dashboard checks cover layout, theme changes, visual comparison, opacity, event jumps and room evidence. The standalone preview uses fictional observations.

These are automated simulations. No week-long real-time deployment, physical phone or detector testing, or live production HA upgrade was performed. A complete HA backup restore and performance on a specific household system remain unverified.

## Updates in 0.9.1

Preserve inward routing through temporary storage failures, apply muted cells to derived heat and wind triggers, anchor room comparisons to reported samples and remember individual recovery episodes. Persist additional room readings and phone service outcomes across restart. No new services or phone permissions.

## Updates in 0.9.0

Read a local briefing, switch to wall display, compare four heat windows, inspect individual smoke indicators and review agency changes alongside retained measurements. Explore a country coverage atlas, configure up to eight additional PM2.5 sensors, review per-device service outcomes and replay captured advisory rules without sending anything. Includes seven new visual triggers, Home Assistant theme support and expanded Spanish and Brazilian Portuguese text. Regional references are informational. Testing used synthetic observations and simulated phone services.

### Read the briefing

**Overview** shows the nearest recent heat group, the difference between two completed six-hour windows, multi-satellite groups, agency records and individual smoke indicators. A plus sign on a report count indicates partial coverage. A dash indicates missing information. Return visits can show up to four recent milestones using the last visit on this browser. Clearing browser storage resets the visit marker. Wall display keeps the priority strip, local clock, headline numbers and map together. Select a number to inspect its evidence. The card follows the selected Home Assistant theme. The standalone preview uses sample data and browser colours.

**Timeline** compares four consecutive three-hour observation counts. A comparison needs 12 covered hours and observations in both halves. The listed instruments contributed within six hours. Satellite passes, cloud and grouping affect the counts. Multiple instruments can observe the same heat source. This does not verify a fire, its extent or an increase in fire size.

In **Incidents**, choose a time to inspect the last recorded agency state, last mapped edge, nearby observations associated with current groups, wind, available particle samples and retained routing decisions. **Open replay** transfers that time to the map. Records may have been received later than their observation time. Missing fields cannot establish a resolution.

### Air and rooms

In **Atmosphere**, compare current wind alignment, measured outdoor PM2.5, modelled PM2.5 and an overhead plume separately. The denominator counts available indicators. Indicators can share inputs and have different geographic scales. The fraction is neither an exposure probability nor a fire confidence score.

Under integration options, assign up to eight additional distinct PM2.5 entities. **Home safety** compares their values with primary indoor and outdoor measurements. The typical value is the median of daily medians for the same local hour on at least three earlier dates within seven days. Choose enough detailed retention to build that history. Samples use 15-minute buckets. A return requires an elevated reading at or above the configured threshold and more than 5 µg/m³ above typical, then three readings at or below typical plus 5 and below threshold. Gaps longer than 30 minutes break the sequence. An unchanged value for six hours warrants review. Unsupported units, stale reports and invalid values are flagged. These are descriptive checks on household data.

### Notifications and automation

Enable selected zone advisories and optionally flag inward transitions. Select **Only send zone advisories to these phones on inward transitions** to skip first entries for specific recipients. This rule only narrows zone alerts. Other categories retain their own controls. A closer mapped edge or corrected agency point can change the zone without any verified movement of a fire. Physical detector sounds remain separate.

In **Notifications**, service counters count requests accepted, errors, exclusions and duplicate suppression. A successful service call says nothing about receipt on a device. Counters may lag after an abrupt restart. Administrators can select **Check current routing** to simulate retained transitions using current phone, zone, watch, exclusion and quiet-hour settings. The simulation observes captured snoozes, assumes successful zone delivery and uses independent cooldowns. It sends no messages or automation events. Up to 200 captured events and the most recent 200 results are retained or displayed. Changing zone distances or country resets the routing history. Only heat observations eligible at capture and recorded wind transitions are available. Expanding the radius cannot recover excluded observations. Delivery failures and provider delays are outside the simulation.

There are now 41 visual triggers. The seven additions cover a new multi-satellite group, a configurable increase in detection counts, a measured return near the local baseline, more or fewer smoke indicators with the same inputs available, an explicit warning cancellation referencing the active warning, and loss of complete satellite coverage. Configure automations separately. None of these changes enables phone delivery.

### Coverage review

**System** shows a selectable country atlas and source performance. Country shading represents possible integration coverage. Check the status of your actual feeds and their last successful observation. Usable checks count local assessments of available data, including cached observations. The atlas and reference directory make no background requests.

- The [MeteoAlarm API portal](https://api.meteoalarm.org/) documents MeteoGate and API-key access. Global retains the optional local Home Assistant warning bridge. No direct authenticated stream was tested.
- [VicEmergency](https://support.emergency.vic.gov.au/hc/en-gb/articles/235717508-How-do-I-access-the-VicEmergency-data-feed) requires a feed request. [Tasmania Fire Service RSS](https://www.fire.tas.gov.au/Show?pageId=xmlFeedsHome) includes attribution, update and disclaimer requirements. The statewide XML endpoint returned HTTP 410 during the 1.4 review. The [Northern Territory incident map](https://pfes.nt.gov.au/fire-and-rescue-service/fire-incident-map) can be delayed. All three remain manual references.
- [Fire and Emergency New Zealand](https://www.fireandemergency.nz/incidents-and-news/incident-reports/) provides a limited recent report list. [IPMA](https://api.ipma.pt/) publishes municipal danger forecasts in Portugal. Neither was added as a confirmed incident feed.
- [INPE open data](https://terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/) remains optional historical satellite context. [AFIS](https://www.afis.co.za/afisapi/) is an account-based reference. Global operates independently of Fire Watch ZA.

### Verification scope

Regression tests include 366 simulated days at hourly intervals with a 72-hour outage and a storage restart, 25 isolated test monitors and a 1,000-report batch on one of them. These are synthetic checks of bounds and transitions. They do not establish long-term hardware performance. Browser tests use the standalone preview. No real Companion notification, live household detector or authenticated regional stream was used.

## Updates in 0.8.1

Restore zone re-entry after verified departures, retain watched resolution signals across settings changes and recheck queued wind and individual watch updates. Long advisories use compact summaries. Stable private device numbers survive reordering. Restored and cancelled MeteoAlarm states, station licence dates and provider freshness now have explicit checks. Historical summary exports exclude live observations and coverage gaps are flagged.

## Historical analysis in 0.8.0

### Property history

In integration options enable **Keep 365 daily summaries** for a longer calendar. The default is 30 days. Older daily counts accumulate locally from the time of use. They cannot be reconstructed after deletion. Detailed replay uses the existing one to seven day retention. Changing the centre or radius starts a new history. Reducing retention discards older rows on the next saved update.

Open **Timeline** and page through 28 UTC dates at a time. Select a date within retention to move the replay to the end of that day, then select an hour to synchronise the local map. For older days only the daily summary is available and the map stays live. An asterisk identifies incomplete feed checks. Dashes represent unavailable records. Shading compares counts within the visible period. A low count may reflect observation gaps. Daily totals retain the largest observed count for each UTC day. They are neither counts of fires nor an inventory of satellite passes.

The seasonal panel compares the last seven completed days to the median of at least four complete weeks from the preceding twelve. Each day needs 24 successful hourly checks with no known truncation. This is a recent seasonal baseline, not a year-on-year climate comparison. The recurring heat plot shows up to 80 rounded cells observed on at least three of the last 30 days. The position and scale are approximate. The centre cross is your property. Repeated heat can have many causes.

The hourly chart shows retained heat, recorded agency status changes, modelled wind and hourly means of measured indoor and outdoor PM2.5. Each series scales independently. A blank agency row has no retained transition. A quiet interval never establishes resolution. Timestamps include a UTC offset for the selected time zone. Up to eight replay bookmarks per place are stored in this browser when local storage is available.

**Export JSON** produces a local report from Timeline or Incidents. It includes source names, evidence times, confidence, coverage and the latest retained agency history for the selected incident or all reports if none is selected. Agency records are independent of the replay cursor. It omits coordinates, property names, phone identities and keys. Review time and status data before sharing because they may still identify an event.

### Smoke and forecast comparisons

In **Atmosphere**, map separate indoor and outdoor PM2.5 sensors. Time above each threshold counts intervals with two elevated samples at most 30 minutes apart. Lag pairs an outdoor threshold crossing with a later indoor crossing within two hours, subject to coverage checks. These observations do not identify a cause. Forecast evaluation compares aligned hours and other screened hours against the prior hour using at least two outdoor measurements in both hours. Only the first eligible forecast at least one hour ahead is used. An increase is at least 10 µg/m³. Review sample counts before comparing outcomes.

* Optional [OpenAQ location search](https://docs.openaq.org/using-the-api/geospatial) requires your own free key. The search sends coordinates rounded to two decimals and requests up to 100 candidates within at most 25 km once daily. Review up to ten fixed stations inside the property radius, their licence and recent location activity. Copy a location ID to integration options to enable actual readings. A location timestamp can describe a different pollutant. Search and readings were tested with simulated API responses.
* Select a regional [Home Assistant MeteoAlarm binary sensor](https://www.home-assistant.io/integrations/meteoalarm/) to display active forest-fire weather warnings with attribution, awareness type 8 and valid offset-aware effective or onset and expiry times. Confirm the area in HA. An expired or malformed warning cannot establish safety. This is a local bridge. Direct [MeteoGate](https://api.meteoalarm.org/) ingestion is disabled. No token is sent.
* For US, CA and MX places, **Atmosphere** can request a [Canadian regional smoke forecast](https://www.weather.gc.ca/firework/) from Environment and Climate Change Canada. Choose an hour to request the surface wildfire smoke plume layer and legend from GeoMet. The fixed North American extent excludes home coordinates. Your browser connects directly to the map service. Toggle the selected hour off to close it. The current RAQDPS plume layer replaced unavailable legacy FireWork layer names in our evaluation. No pixel is converted into a local measurement or alert.
* [GWIS](https://gwis.jrc.ec.europa.eu/about-gwis/technical-background/fire-danger-forecast) continues to provide the world forecast image. Its tested WMS FWI layer was not queryable and its WCS catalogue lacked a numerical FWI series. To show local numbers, select an existing trusted FWI forecast sensor. It needs an update in the last 24 hours, a dimensionless or FWI unit and a forecast attribute containing rows such as `{"datetime":"2027-01-15T12:00:00+02:00","fwi":12.5}`. Up to ten future values within ten days are shown. Verify location and source independently. The integration validates structure and timing, not the accuracy of the provider.

### Notification review

Under **Notifications**, use **Run replay** to evaluate sample heat-radius and outdoor threshold rules against retained readings with adjustable quiet hours and cooldown. Results are computed entirely in your browser. They neither send notifications nor dispatch automations. Replay uses acquisition times and single readings, so it cannot reproduce actual arrival delays, outages, state transitions or all production rules. Decision history combines the recent journal with up to 200 local evidence routing records. Service acceptance does not prove phone delivery.

For each place, choose zone exclusions, watched-only recipients and zone cooldowns in integration options. Administrators can open **Zone routing** for a watched incident to narrow recipients, choose a proximity priority and set a cooldown (0 inherits). Phone numbers correspond to the preview order. A saved rule follows the original services even when reordered. Reset to inherit place defaults. These controls only narrow zone advisories. Agency messages, local automations and opt-in physical detector notifications remain separate. Test with simulated targets before enabling delivery.

**Locations** sorts readable places by reported alarm, current warning, agency report, offline state, satellite heat and coverage issues. This is a review order, not an emergency assessment. The card inherits HA theme colours and type by default. Use the visual editor to override appearance. The calendar and charts provide labelled keyboard controls.


## Reliability in 0.7.1

Zone counts include every in-radius report before display limits. Boundary interruptions preserve the previous zone baseline. Independent incident and device cooldowns start on service acceptance. Deferred evidence is rechecked. Includes federal Canadian fallback, stricter INPE dates, incomplete coverage indicators, stale particle and timing corrections and access to all saved heat labels.

## Updates in 0.7.0

Monitor separate property zones, review agency and satellite timelines, and compare particle trends against earlier wind windows. Includes adaptive incident focus, archived wind animation, 34 visual triggers, opt-in Canadian and South Australian reports, historical INPE context, optional OpenAQ readings and retained provider diagnostics. Phone tests used simulated targets only. European, Tasmanian, Victorian and Northern Territory warnings remain manual links.

## Updates in 0.6.1

Calculate boundary distances across every exterior polygon before simplifying map geometry. Preserve timestamp order, distance baselines, tracked resolutions and acknowledgements. Prioritise changed reports in Companion links and avoid minute-by-minute storage churn. During a save failure, hold up to 20 advisory batches in memory for up to 15 minutes. Recheck quiet hours, snoozes and watched revisions on recovery. A restart clears this queue.

### Set up a place

Open the integration options in Home Assistant. All additional sources and phone categories start off. Upgrading adds no required account or key. The card follows Home Assistant by default, including the selected theme, fonts, map palette and high contrast options. The visual editor can disable **Adaptive incident focus**, disable replay particles or reduce motion. Incident focus prioritises reported household alarms, then warnings, agency reports and coincident wind and outdoor particle signals. **Locate** targets the agency point. Edge distance can differ from point distance and direction.

**Live map → Local** has independent inner, middle and outer overlays. The defaults are 5 km, 20 km and the place radius, clipped to that radius. Equal limits have no intervening band. Zone alerts use the nearer of the report point and a usable published edge. They can change with geometry revisions and apply only to returned agency records. Switching overlays on the map does not change notification settings. **Other places** marks the other readable monitoring locations inside the viewport.

**Incidents → Evidence timeline** combines retained report revisions, outline changes, recently associated satellite groups and outdoor threshold crossings. Group associations are proximity matches. **Timeline** compares the two preceding complete six-hour clock windows for each satellite, including maximum fire radiative power (MW) and distinct observation times. Compare cautiously even with continuous feed coverage. Different overpasses, cloud, land use and instrument sensitivities matter. Archive wind streaks illustrate the direction and relative speed of a single model wind, without simulating dispersion. Missing wind leaves a gap. The card respects reduced-motion preferences.

Administrators can label up to 100 recurring grid cells under **Timeline → Repeated heat**. Select an industrial, agricultural, recurring, review or other label. Choose No label to remove it. Labels are private to this installation. They cannot verify a cause and do not mute alerts.

### Source coverage and attribution

- With agency monitoring enabled, select [Canadian federal active fire listings](https://cwfis.cfs.nrcan.gc.ca/en/catalogue/results/bd641635-d30d-4b77-abc0-d6b59b1e8a00) to check the [national list](https://api.cwfif.nrcan.gc.ca/reported-fire-stats/fire-list?paginate=false&active_only=true) at most every two hours. Canadian Forest Service. Canadian Wildland Fire Information System (CWFIS), Natural Resources Canada, Canadian Forest Service, Northern Forestry Centre, Edmonton, Alberta. [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada). Status dates are day precision. Known prescribed records are excluded. Matching BC provincial incident numbers take precedence. Unmatched federal reports remain visible. Disappearance from the national list cannot establish resolution.
- Enable **Cross-border** to consider US and Canadian services whose bounds intersect the watch area, irrespective of the selected country. Enable the Canadian national option for the rest of Canada. No universal cross-border agency coverage is implied. Satellite coverage remains independent.
- With agency reports enabled, select South Australia for observed vegetation incident categories with a usable CAP location. The Government of South Australia, SA Emergency Services Fire Incident Information, [CFS CAP-AU](https://data.eso.sa.gov.au/feeds/prod/cap-au.xml), retrieved on the date shown in the card. Filtered and reformatted under [CC BY 4.0](https://cfs.sa.gov.au/home/copyright/). The polling interval is unsuitable for urgent warnings. Check [CFS](https://www.cfs.sa.gov.au/incidents) directly.
- [Victoria](https://www.emergency.vic.gov.au/), [TasALERT](https://alert.tas.gov.au/) and [Northern Territory](https://pfes.nt.gov.au/fire-and-rescue-service/fire-incident-map) remain official reference links. Victoria describes restricted [feed access](https://support.emergency.vic.gov.au/hc/en-gb/articles/235717508-How-do-I-access-the-VicEmergency-data-feed). The replacement TasALERT RSS sample lacked coordinates. No suitable NT feed was verified. [MeteoAlarm](https://api.meteoalarm.org/) direct access requires authorisation and legacy feed TLS validation failed in testing. A local HA warning sensor is optional.
- For South American places select [INPE Programa Queimadas](https://data.inpe.br/queimadas/dados-abertos/). The previous UTC day’s [GOES-19 observations](https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/diario/America_Sul/) are historical context. Early releases may be incomplete. Up to 80 observations are drawn separately from NASA. They never count towards alerts or confirmation.
- **Atmosphere** can add [CAMS dust and aerosol optical depth](https://open-meteo.com/en/docs/air-quality-api) to the existing optional non-commercial model request. Neither variable identifies a particle source.
- For an optional public monitor, select a nearby fixed location through [OpenAQ Explorer](https://explore.openaq.org/), enter its numeric location ID and your own [OpenAQ API key](https://docs.openaq.org/using-the-api/api-key). Clear both fields to disable it. Keys reside in HA config entry storage, so protect backups. Two API requests read metadata and latest values. The station must be within both 100 km and the configured radius. Readings need a matching PM2.5 sensor, known units, current licence metadata and an age of at most two hours. The card credits the data provider. Review [licence conditions](https://docs.openaq.org/resources/licenses) before reuse. This path was tested with synthetic responses only.

### Interpreting measurements and automating

**Atmosphere → Particle investigation** compares consecutive hourly mean measurements with at least two samples per hour. Upwind groups meet the existing wind screening criteria. Wind and an elevated reading can coincide for unrelated reasons. The performance summary freezes the first eligible predicted alignment for each hour in the next six model slots at least one hour in advance. It counts completed windows with paired outdoor measurements and increases of at least 10 µg/m³. This describes observed coincidence, not forecast accuracy or proof of smoke.

Ten additional visual triggers bring the total to 34. They cover a new or inward agency zone entry, inward boundary threshold crossing, sustained outdoor elevation with wind alignment, three elevated outdoor samples, an indoor jump within two hours after outdoor elevation, a watched resolution, new provider loss, recovery, phone service failure and successful storage recovery. Initial snapshots establish baselines. Official resolution requires an explicit agency status. The three outdoor samples must be consecutive, at most 30 minutes apart, and at or above the configured outdoor threshold. An indoor jump is at least 10 µg/m³ between samples no more than 30 minutes apart.

Select phones and **Enable evidence and zone phone advisories**, then opt into individual zone entries and optional provider recoveries. The new advisory channel uses its own per-category cooldown (default 60 minutes), target exclusions, normal quiet hours and snooze. Alarm sound requests stay exclusive to opted-in physical detectors. Preview **Evidence** without sending anything. Service failure is distinct from a device receipt. **System** retains failed-cycle counters, last failures, validation errors and storage recovery information. The redacted export includes aggregate failure counts.

### Validation scope

Tests use synthetic provider failures over 30 accelerated days, sample parsing, fake Companion services, HA Core setup and browser widths through 3840 pixels. No physical phone, user HA instance or real-time 30-day trial is implied.

## Incident intelligence in 0.6.0

### Start with the overview

The default theme follows Home Assistant. Leave the card theme set to Home Assistant for live changes to fonts, colours and map styling. The overview rearranges the incident summary, readings and map on narrow screens. Wall display increases the size of key figures. Household states stay current during replay.

**Since your last visit** uses a timestamp stored locally for the browser, HA user and place. Reopen the card to start a new visit. Clearing local browser storage resets this view. Heat counts use first local receipt. Agency counts are refresh cycles containing changes, so multiple changes in one poll may count once. The summary uses retained observations, the last 40 journal entries and hourly coverage records. Gaps and retention limits can hide activity. A zero does not establish absence of fire.

**Locations** gathers watchlists from readable places. Open a watched item or choose a report in **Incidents** to review its status, publication details, nearby heat groups, estimated outdoor particles and archived distances. Nearby heat and elevated particles can have unrelated origins. The chart shows available edge samples in receipt order. Check the individual snapshot times in Timeline before comparing.

### Replay or compare

1. Choose **Replay history** in the incident workspace. The map shows retained heat across the place and available published outlines. The selected report determines the incident bookmarks. The first-heat shortcut uses groups currently associated with the report. The indoor peak is for the entire place.
2. Seek with the time slider or use a bookmark. The replay panel shows archived model wind, hourly feed coverage and the latest recorded indoor and outdoor PM2.5 samples at or before that time, up to 30 minutes old. Each sensor retains the last sample per quarter hour for the configured retention period. Data collected before the upgrade cannot be reconstructed.
3. With at least two nonempty snapshots, choose **Compare boundaries**. Select A and B by local capture time. Move the divider below the map to compare the blue left and orange right outlines. The source publication time and approximate distance are shown for the selected incident where available. All archived outlines in each frame are drawn. Exit comparison to resume normal playback.
4. Check for partial coverage and publication gaps. An outline change may reflect survey revisions, mapping quality or different dates. The divider shows published geometry only. A disappearance does not establish resolution.

### Wind and particles

In integration options select both **Local station wind speed** and **Local wind from** or leave both empty. Speed supports km/h, mph, m/s, kn and knots. Direction must be numeric degrees clockwise from north, marked ° or deg. Both reports must be within 15 minutes and at most five minutes apart. The station supplements the model in Atmosphere. It never substitutes for missing forecast hours.

The six-hour transport screen assumes hypothetical emissions now from heat observed within six hours and 100 km. It sums hourly surface wind speed multiplied by the remaining time in each hour, starting at the current minute. A missing hour, insufficient speed or direction outside your configured angle ends the calculation for that observation. The highlighted hour contains the first distance crossing. Counts refer to observations. No terrain, vertical mixing, changing source strength or dispersion model is included. Use these as possible timing windows only.

The supporting signal count gives one point each for model and local wind alignment with heat, modelled PM2.5 at or above the outdoor threshold and measured outdoor PM2.5 at or above that threshold. Missing sources contribute nothing. This is neither a probability nor a smoke identification. Indoor duration sums intervals up to 30 minutes with both readings at or above the indoor threshold. Compare the covered hours before interpreting this number.

Forecast verification freezes the first available model estimate saved at least one hour ahead of its target hour. It compares each retained outdoor quarter-hour reading against the saved forecast for that hour. Mean absolute error is in µg/m³. Changing sensors clears their measurement history. Numbers compare different sampling scales.


### Notifications and automations

In **Notifications**, choose Heat, Alarm, Wind or Agency to see a fictional message and the requested sound and routing by phone number in the selection order. No notification service runs. The preview cannot verify device permissions or playback. The rolling decision journal includes baseline, quiet hours, category exclusions, snoozes, duplicate suppression, service results and storage errors. Service acceptance is not a delivery receipt. History is bounded and recent entries may be lost before the next successful save.

For optional [Companion actions](https://companion.home-assistant.io/docs/notifications/actionable-notifications/), enter the local path of a view containing the card, for example `/lovelace/fire`. Do not include a host or query string. An eligible watchlist update or reminder can open the incident, its map or a review screen for the first matching report in the batch. Opening a link changes no watch state. An administrator must confirm the displayed revision. Expired, unavailable or mismatched revisions cannot be acknowledged. Existing detector sound and quiet-hour opt-ins remain independent of advisory snoozes.

Two additional entities expose the watchlist count and nearest available published edge in kilometres. The latter is unknown without a usable edge. Three additional visual triggers bring the total to 24. They cover an alignment starting now, a previously forecast alignment moving or clearing within the lead window, and concurrent alignment with elevated measured outdoor PM2.5. A missing model hour cannot clear the forecast baseline.

**System** shows recovery and storage information. Export diagnostics downloads aggregate counts and availability to your browser. It omits names, coordinates, phone and entity IDs, measurements and raw provider responses.

## What's new in 0.5.1

Protect watched reports during feed interruptions and large incidents. Match acknowledgements to the displayed revision, preserve simultaneous reminders and official updates, and distinguish unsupported boundary coverage.

## What's new in 0.5.0

### Reading the incident briefing

The Overview highlights physical detector reports, active warning links and published agency incidents in that order. **Review** opens the relevant view. During playback, the household strip continues to show current reports. Check the source age and the connection indicator. A disconnected card cannot establish live conditions.

In **Incidents**, open **Nearby observations** to see satellite groups with a signal within 5 km in the last 24 hours. A group may extend beyond that radius. Nearby observations and agency identity remain separate. Open an observation group below the map to inspect the individual times, confidence and instrument names. Tables compare rolling 1, 6, 12 and 24 hour windows by count, distinct acquisition times and peak fire radiative power in MW. They do not measure spread. Gaps, filtering and history limits affect comparisons.

### Watchlist and notifications

A Home Assistant administrator with read access to the place can select **Watch** on a current agency report. The watchlist is shared by all users with access to the monitoring sensor. Up to 25 reports can be followed per place. Tracking needs the report to be present in the retained incident list. If it disappears, check the original source. Missing data never closes an incident.

Changes in reported status, level, explicit resolution or an approximate edge-distance change of at least 1 km create a watchlist update. **Acknowledge** stops reminders for the current version. New changes clear that acknowledgement. **Remove** stops watching. The integration options set a reminder interval of 1–24 hours, with 0 disabling reminders. Phone delivery additionally requires selected Companion recipients and agency alerts. Quiet hours and recipient exclusions apply. Scheduled messages that are suppressed are skipped. Changes are batched with up to three names per message. Watchlist reminders do not use physical alarm audio.

**Snooze 1 h** applies to built-in advisory messages for the selected place and all its recipients. **Resume** ends it early. This does not mute smoke, gas or CO detector notifications or change independently configured automations. Actions in the offline preview affect only that preview.

### Map tools and replay

Choose **Live map → Local → Measure** and select two points on the background. The result is straight-line distance on a sphere. Turn measurement off to pan. Select a preset number, then **Save view**. The three browser-local presets retain the pan, zoom and local layer switches. External tiles and fire weather images still require explicit selection. **Locate on map** highlights the selected incident and its available edge. Amber outlines are unmatched published boundaries of unknown status.

**Timeline** draws dashed outlines from the latest retained agency check at or before the selected time, for up to one configured polling interval. Each snapshot is dated by local receipt. A missing, empty or partial check cannot establish an absence of fires. These are individual snapshots with no interpolation between shapes. On first installation or after an upgrade the archive builds over time. The history respects retention and is bounded to 169 checks, 2,400 vertices per check and 24,000 vertices per place. Older frames can be evicted early. Reducing retention, changing the monitoring area or disabling agency feeds can discard history.

![Replay with simulated agency data](timeline.png)

### Smoke and particle evidence

The live evidence panel compares nearby heat groups, surface wind, simplified NOAA smoke outlines over the monitoring point, measured indoor and outdoor PM2.5 and the separate CAMS estimate. A match does not establish exposure or the source of particles. Check **Atmosphere** for the 48-hour outlook and the first eligible reversal. A change of at least 120° between consecutive model hours qualifies if both meet the configured minimum speed. The future screen assumes existing heat persists.

Map a separate outdoor PM2.5 entity with a supported microgram-per-cubic-metre unit. Missing, invalid or older-than-30-minute samples are unavailable. One latest indoor sample is retained per 15-minute bucket. Rapid increase means a rise of 10 µg/m³ or more from the prior retained bucket within 30 minutes. Sustained elevation requires three retained samples at or above your chosen threshold with adjacent times at most 30 minutes apart. The longer comparison uses the median of at least four samples aged one hour or more relative to the latest reading. These are configurable monitoring preferences or descriptive rules, not medical classifications.

Five extra visual triggers bring the total to 21. They cover watchlist changes, a rapid indoor increase, sustained indoor elevation, a wind reversal entering the configured lookahead and a change of at least 1 km in nearest reported edge distance for a matched identity. Changes in geometry quality can change distance. No trigger certifies fire movement.

### Optional coverage

- [NASA EONET v3](https://eonet.gsfc.nasa.gov/docs/v3) provides supplementary global catalogue context. The 30-day query requests up to 2,000 open wildfire-category events and filters the latest point locally. Known prescribed burns are filtered by title. Up to 40 nearest matching records are displayed. Records may be incomplete, misclassified, delayed or duplicated across sources. No catalogue entry confirms an agency incident and closure never generates a resolution.
- [Emergency WA](https://www.emergency.wa.gov.au/about#rss) supplies [public CAP AU bulletins](https://api.emergency.wa.gov.au/v1/capau). For Australian places intersecting Western Australia, the optional feed checks actual public bushfire alerts with polygons. The integration links to the original bulletin using its unmodified headline. A warning area is separate from a fire perimeter. Read the full official bulletin. Some bulletins do not specify expiry. Links require a current feed and drop when the source omits them. © State of Western Australia acting through the Department of Fire and Emergency Services. For current information go to www.emergency.wa.gov.au. [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/).
- Both options start disabled. Both requests are shared and use no home coordinates. The integration polls at the configured interval, so short-lived bulletins can be missed.
- **System → Coverage explorer** shows live provider health and manual links. [Canadian federal reporting](https://cwfis.cfs.nrcan.gc.ca/en/catalogue/results/bd641635-d30d-4b77-abc0-d6b59b1e8a00) is now an optional feed. BC remains automatic when enabled. [Alberta](https://www.alberta.ca/wildfire-status), [Manitoba](https://www.gov.mb.ca/conservation_fire/Fire-Maps/fireview/fireview.html) and [Ontario](https://www.ontario.ca/page/forest-fires) are links for manual review. [MeteoAlarm](https://api.meteoalarm.org/) and [EFFIS](https://forest-fire.emergency.copernicus.eu/) are manual references only. Existing HA MeteoAlarm entities can supply regional warning context.

The System panel shows restored observation counts, last local save and session write failures. Writes retry after a failure. While history cannot be saved, phone delivery pauses. Review Home Assistant logs if stored data cannot be read. Detailed map layers are loaded per place and revision. The observation list renders in batches of 80. Connection loss can leave historical data visible.

![Coverage explorer](system.png)

### Display and navigation

Reload the page after upgrading. Edit the Fire Watch Global card. **Follow Home Assistant** inherits the active dashboard theme and re-colours the briefing, maps, compass, charts, controls and playback while open. Light, Dark and High contrast are optional per-card overrides. The offline preview uses its own simulated light and dark palette. Fire confidence colours, warnings, agency outlines, images from third parties and the original icon keep their meanings across themes.

Use the up and down arrows to reorder navigation. Hide unused pages with the checkboxes. Overview stays available. Default layer switches govern markers, rings, wind, confidence, route sectors, smoke and reports. External tiles and GWIS images still require a deliberate action. **Reduce motion** stops animated map arrows. The operating system motion preference also stops them. Arrow speed is illustrative. The arrow points downwind.

On narrow displays scroll the bottom navigation sideways or swipe the incident cards. Use the split panel control on the right of the map to collapse or reopen details. Fullscreen is available where supported by the browser.

**Locations** compares place clocks, recent heat, nearest detections, reports and feed problems. Open a card to switch places. Overlapping areas can include the same observation. The active household strip refers to the selected place. A reported physical alarm takes priority in Overview. Forecast weather and reported agency status remain separate.

![Locations using sample data](sites.png)

### Incident evidence and source review

Report history stores the first locally observed status and up to 15 recent changes per incident. A displayed edge distance measures the nearest segment of a simplified published outer ring in a projection centred on the place. It cannot indicate which side you are on. It cannot measure the distance to a flame front. A mapped edge can cross an area where no active fire is present. Amber outlines without incident points are shown separately with unknown status. Edge triggers track boundary identities independently and rearm after a complete listing omits a boundary. The 100-report view limit is separate from tracking incident identities. A partially available perimeter feed does not suppress new points.

**Queensland** uses [Queensland Fire Department current bushfire incidents](https://www.data.qld.gov.au/dataset/queensland-fire-and-rescue-current-bushfire-incidents), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The integration selects current Information points classified as vegetation fires and excludes identified planned burns, warning polygons and smoke bulletins. Points represent general areas. The feed is polled no more than hourly.

**US fire weather alerts** is a separate opt-in for US places. It sends a point rounded to 0.01° to the [National Weather Service](https://www.weather.gov/documentation/services-web-alerts). The card displays unexpired actual Fire Weather Watch, Red Flag Warning, Extreme Red Flag Warning and Fire Warning bulletins while the source is current. No emergency audio is requested. Hourly polling can miss short bulletins. Check official channels directly.


### Atmosphere and repeated heat

The hour selector extends to 48 hours. Missing time slots remain unknown. Select an hour for wind direction, gust, alignment and PM2.5. Enable forecasts and three-point winds, then opt in to compare up to three distinct heat groups. The comparison uses each group's nearest eligible observation, a midpoint and the place. Up to two extra Open-Meteo requests per refresh disclose those rounded coordinates. This is a comparison of surface winds, never a smoke trajectory.

On Timeline review locations seen on at least three UTC days. In integration options the repeated cells selector appears when available. A muted 0.01° cell excludes all observations in the cell from satellite and wind alert calculations. This can hide a new unrelated source from alerts. The observations remain visible on maps and in history. Clear the selection to resume. Physical detectors, agency notices and particle thresholds operate independently.

### Home Safety and Notifications

Choose detector batteries in integration options. Missing or old reports require checking. The 24-hour comparison pairs the latest retained indoor sample in each hour with the forecast archived at that hour. The indoor trigger responds to crossing the user-selected concentration, independent of the descriptive median.

Five v0.4 triggers cover changing local conditions. They cover wind direction changes of at least 120 degrees between recent eligible readings, an agency edge entering the inner radius, indoor PM2.5 crossing its threshold, a detector requiring attention and a change in satellite feed count. A baseline is required. Unknown data cannot establish resolution. Coverage and reversal are automation events. Edge proximity, detector availability and indoor threshold events also participate in opt-in standard escalation.

Choose recipients first. Use the four exclusion lists to omit specific phones from heat and wind advisories, agency updates, escalation or detector messages. The standard sound exclusion suppresses the explicit sound request. The OS still controls playback. The physical alarm settings remain separate. Delivery attempts run concurrently, with separate timeouts.

![Notification preferences and silent preview](alerts.png)

### Local data

The detection sensor publishes current observations and lightweight summaries. The card retrieves archived history, published shapes and broad map cells through the local authenticated Home Assistant connection for the selected view. Each request checks read access to the detection sensor. Access to this sensor includes the household context it exposes. Restrict it accordingly. Data is cached per place and refresh in the browser. An unavailable layer does not indicate empty coverage.

### Official reports and published perimeters

Enable **Agency reports and perimeters** in the integration options for a place. Set its country code and time zone correctly, especially when moving the pin. The provider list depends on that code and intersection with coarse regional bounds. A supported country does not imply comprehensive national coverage. Unsupported places retain worldwide satellite monitoring. All new network sources and phone alert overrides default to off.

| Country code | Published sources | Coverage and attribution |
| --- | --- | --- |
| AU | [NSW Rural Fire Service](https://www.rfs.nsw.gov.au/fire-information/fires-near-me) | NSW RFS Current Incidents information by NSW Rural Fire Service, [CC BY 3.0 AU](https://creativecommons.org/licenses/by/3.0/au/). Only reported bush, grass, vegetation and forest fires are included. Non-fire incidents and burn-offs are excluded. |
| CA | [BC Wildfire Service locations](https://open.canada.ca/data/en/dataset/2790e3f7-6395-4230-8545-04efb5a18800) and [perimeters](https://catalogue.data.gov.bc.ca/dataset/bc-wildfire-fire-perimeters-current) | British Columbia only. Contains information licensed under the [Open Government Licence – British Columbia](https://www2.gov.bc.ca/gov/content?id=A519A56BC2BF44E4A008B33FCF527F61). Incident dates are calendar dates. |
| US | [NIFC WFIGS current locations](https://www.arcgis.com/home/item.html?id=4181a117dc9e43db8598533e29972015) and [interagency perimeters](https://www.arcgis.com/home/item.html?id=d1c32af3212341869b3c810f1a215824) | US wildfire records in the published service. Data is dynamic, provided without warranty and unsuitable for legal boundaries or emergency navigation. |

The service filters and simplifies published geometry. Agency lists can be incomplete or delayed. Queries for BC and the US send bounding boxes rounded outwards to whole degrees, potentially revealing the general monitoring area. NSW downloads use the state feed. The map and report list show up to 100 reports per place. Proximity checks cover all returned edges. Matching reports qualify by incident point or nearest published edge. A perimeter can be missed when its point was outside the provider query or no matching point was returned. Rings omit holes and can be simplified considerably. Only use official sources for decisions.

**Incidents** displays the source label, current or last-known status, preceding status when changed, dates and distance. The BC date represents ignition or the agency's out date. Last listed means when Global last obtained the report. A report that disappears stays marked last known for up to seven days. Cleanup, containment and inactivity never produce a resolution. An explicit published out status or out date following a previously open report can produce the resolution trigger. A nearby satellite observation within 5 km and the last 24 hours adds evidence of proximity only. It does not identify the source of the heat. Never assume an incident is extinguished from an empty map.

**Live map → Local** lets you search local agency names, IDs, satellite feeds and group identifiers. Select an agency record to zoom to the published point. Use Save view and Restore to retain one map position per place in that browser. The position uses local browser storage. Agency symbols, simplified boundaries and observed smoke are live layers and are omitted during replay. Local thresholds apply separately from agency status.

### Smoke and satellite interpretation

- Enable **NOAA satellite smoke** for the supported North American bounds (10–80° N, 50–180° W). [NOAA HMS](https://www.ospo.noaa.gov/products/land/hms.html) smoke polygons are selected from the dated [KML archive](https://www.ospo.noaa.gov/pub/Land/HMS/Smoke_Polygons/KML/). The previous UTC day is tried when today's file returns 404. Only analyses ending within 24 hours qualify. Up to 180 simplified polygons are retained. A missing analysis means unknown coverage. Smoke overhead can remain far above ground level. See [AirNow's map guide](https://document.airnow.gov/airnow-fire-and-smoke-map-getting-started.pdf#page=6).
- **Atmosphere** combines consecutive aligned model hours into conditional windows. Start and end are hourly model boundaries. They cannot predict arrival or clearance. Optional route winds send three coordinate pairs rounded to 0.01° to Open-Meteo for each selected recent signal 1–100 km away, a midpoint and the monitored place. Requires forecasts enabled. Wind agreement is contextual, never an inferred fire path.
- The **Timeline** shows up to 30 UTC days of summaries. Counts are daily peaks of retained observations, so gaps and capping matter. A heat source is flagged for review when a rounded 0.01° cell appears on three days. No alert is muted automatically. Raw replay retention is configurable from one to seven days. A change of place or radius starts a new record. The latest local detection for each feed, its age, confidence and group evidence help explain a signal. No scheduled satellite pass is assumed.
- **Geostationary evaluation** reviewed GOES, Himawari and Meteosat as potential higher-frequency sources. [NASA explains the trade-offs in resolution and sampling](https://wiki.earthdata.nasa.gov/spaces/FIRMS/blog/2024/06/25/377718041/Geostationary%2BActive%2BFire%2BDetection%2BData%2Bin%2BFIRMS). The public active-fire CSV catalogue did not provide equivalent feeds for these instruments. [FIRMS web services require a map key](https://firms.modaps.eosdis.nasa.gov/api/map_key/). Automated ingestion remains disabled. The Timeline link opens FIRMS for manual review.

### Home Safety and phone settings

**Home safety** accepts existing Home Assistant entities regardless of vendor. PM2.5 and PM10 use µg/m³, CO and CO₂ use ppm, temperature uses °C or °F, humidity uses percent, and TVOC and HCHO accept supported concentration units. Select formaldehyde manually only if that entity measures HCHO. Some monitors expose only a subset of their display readings. Unsupported units, incorrect classes, missing values and reports older than 30 minutes require checking. The PM2.5 comparison uses the median of at least four earlier samples from up to 24 hours, with one sample per 15-minute bucket. This comparison is descriptive and cannot diagnose exposure or a fire.

The notification centre includes three **silent previews**. All examples run inside the browser and use fictional messages. They never send a notification, play audio, change an entity or dispatch automation events. The journal shows the last 40 events or service outcomes. Recent updates may remain in memory until the next save. A service call is not proof of phone delivery. History, agency and mapped room data are available to users who can read the dashboard sensor. Limit access accordingly.

To enable alarm-style notifications, first select Companion phones and smoke, gas or carbon monoxide binary sensors. Then explicitly enable physical alarm alerts. Only a fresh off-to-on change of a mapped binary alarm qualifies. Unknown states, restoration, numerical air readings, satellite heat and smoke forecasts cannot request emergency audio. The normal quiet period applies unless the separate physical alarm override is selected. Pick at most one platform for each selected destination.

- iOS users must grant [critical alert permissions](https://companion.home-assistant.io/docs/notifications/critical-notifications/). Choose volume and optionally import [FireWatch.wav](https://github.com/skstussy/ha-fire-watch-global/raw/v0.6.0/custom_components/ha_fire_watch_global/www/FireWatch.wav) using the [Companion sound instructions](https://companion.home-assistant.io/docs/notifications/notification-sounds/). The original three-second double pulse is included in the ZIP and integration assets. It is 48 kHz, 32-bit IEEE float. Keep the original filename. Default sound is used unless the import option is enabled.
- Android users can opt in to the alarm stream. Configure the sound on the device. A particular sound, critical delivery and interruption of silent mode depend on the OS and settings.
- Duplicate dispatches for the same physical alarm and destination are suppressed for 30 seconds across places. Identical advisory batches for the same place are suppressed for five minutes while running. The stored satellite IDs also prevent repeats across reloads. Keep phones unselected for a silent deployment.

Four agency and recovery triggers cover new agency reports, changed agency status, explicit reported resolution and recovery of a provider. Agency phone updates require a separate opt-in. A trigger can dispatch once per change type in an evaluation, even when multiple incidents change. Independently configured automations may perform their own actions.

## Dashboard guide

**Overview** shows local heat signals from the rolling last 24 hours. Select a marker, use the observation list or step through records. Expand **Observation group** for a timeline of nearby evidence. A new observation can join a group within 3 km of the retained anchor and 12 hours of the group's time window. Group IDs survive refreshes and restarts. The inspector shows reporting feeds, repeat observations and a comparison of adjacent six-hour counts. Several feeds can observe a single heat source. One fire may also generate several groups. The counts do not measure fire size, growth or containment.

**Live map** switches between local, regional, country and world scales. Local layers include heat, confidence, distance rings, surface wind, optional street tiles and a wind sector. The sectors are schematic, drawn from up to 12 recent signals within 100 km using the monitored place's surface wind. Their length is a display choice and their angle reflects the configured tolerance. They do not model speed of spread, smoke extent or arrival time.

Enable **Download worldwide heat overview** only if you want the broad views populated with heat totals. This can add three large 24-hour FIRMS downloads per polling interval, shared across places using the same feeds. Each dot sums observations in a 2° grid cell. The location of the dot is approximate. Select a cell to read its count. The atlas shows the number of usable feeds. Broad views are snapshots, independent of local history and alerts. The country view frames a country using the configured two-letter code. It does not filter observations by sovereignty. Very small countries may be absent in the low-resolution boundaries. Natural Earth country outlines are indicative. To rebuild them use the [public domain](https://www.naturalearthdata.com/about/terms-of-use/) 110m admin-0 countries archive as `.work/countries.zip` with `python tools/borders.py`.

**Fire danger** in World view requests a dated [GWIS ECMWF Fire Weather Index](https://gwis.jrc.ec.europa.eu/about-gwis/technical-background/fire-danger-forecast) image for one, two or three days ahead in UTC. Only enable it if you accept direct browser requests to the Copernicus map service. The image uses a fixed worldwide extent and carries no home coordinates. © European Union, [GWIS services](https://gwis.jrc.ec.europa.eu/applications/data-and-services), [attribution and reuse terms](https://gwis.jrc.ec.europa.eu/about-gwis/data-license). The dashboard overlays its own map and observations. The public map layer has no point query, so no exact station FWI or official local alert is inferred from the colours. If the legend or imagery is unavailable, consult GWIS directly. No external tiles or GWIS images are requested in the offline preview.

**Atmosphere** presents the current model hour and up to 47 following hours. Select an hour to inspect wind alignment and outdoor PM2.5. This is a conditional outlook using the current set of recent heat observations, assuming persistence. The model cannot establish whether those sources remain active. Amber indicates alignment, teal no alignment and grey unknown. The indoor comparison subtracts the regional model value from the local measurement and cannot diagnose the cause of any difference. The six-hour screen uses fresh satellite evidence within the smaller of 100 km and your radius, a minimum wind speed (default 5 km/h) and a direction tolerance (default 30°). These are configurable heuristics. Weather and particles are requested with a buffer for slower refresh intervals.

**Timeline** has up to seven days of rolling local storage, 1×, 2× and 4× playback and an hourly model archive. The archive stores the forecast available at the monitored hour. Earlier hours are never populated with today's weather. Current household reports remain live. The archived wind arrow changes during replay. The earliest replay windows can be partial. A new installation cannot reconstruct missing days, and busy regions may reach the 1,500-observation limit sooner.

**System** lists source times, latency, request counts, shared cache hits and backoff. Counters are per cached URL in this process. Providers do not supply an authoritative remaining quota here. The directory uses your selected country. Confirm it for every remote place before relying on the displayed entry. XX disables the directory. Numbers apply in the listed jurisdiction, and there is no automatic dialling or assumption that you are physically present. The first verified set covers the [United States](https://www.911.gov/calling-911/frequently-asked-questions/), [United Kingdom](https://www.gov.uk/guidance/999-and-112-the-uks-national-emergency-numbers), [Australia](https://www.triplezero.gov.au/), [New Zealand](https://www.police.govt.nz/call-111), [South African mobile users](https://www.saps.gov.za/alert/safety_tips_tourist.php) and [EU member countries](https://digital-strategy.ec.europa.eu/en/policies/112). Reviewed 20 December 2026. Other countries display an unavailable message.

### Visual automation triggers and escalation

In the automation editor select Fire Watch Global and choose the monitoring device. The original seven triggers cover a new nearby observation, entry into the inner radius, six-hour count threshold, current wind alignment, upcoming alignment, outdoor PM2.5 forecast threshold and interrupted satellite coverage. A trigger reports the place and kind. The new-observation trigger batches unseen records per evaluation. The others use rising changes after a baseline. Unknown input is not an all-clear. Quiet hours apply to built-in phone messages. Independently configured HA automations run on their own schedules.

Escalation is separately opt-in for already selected phones. Set the inner radius (capped by the alert radius), count, lookahead and particle threshold. The outlook checks the next 1–47 model hours. A configured PM threshold is a user preference, not a medical or regulatory classification. Multiple reasons combine in a single dispatch. Keep phone selection empty for testing.

## Choose a place

Each configuration entry monitors one circle of 1–500 km. Setup starts from the Home Assistant location. For a remote place, move the pin and enter the corresponding IANA time zone, for example `America/Los_Angeles`. The card uses the Home Assistant theme, browser locale for times and numbers, and Home Assistant measurement preferences by default. Select Metric or US customary units in the card editor to override. Setup radii and notification distances are always in kilometres. Setup, entity labels and trigger translations support English, Spanish and Brazilian Portuguese. Navigation and key dashboard controls follow HA language. Detailed explanations, some controls and provider text remain in English or the source language.

Changing the centre or radius starts a new observation history. Removing an entry deletes its saved Fire Watch Global history. Reload the dashboard after installing or upgrading. If the card remains unavailable, check that the integration is loaded, the heat detections entity is enabled and the browser cache has refreshed.

## Interpret the map

- The turquoise dot marks the place. The rings show half and all of the watch radius. Drag to pan and use +, − and the centre control to zoom and reset. Above the street projection limit the card uses a north-up polar distance plot. The bundled coastline is approximate. Small offsets and leader lines keep nearby markers distinguishable from the station.
- Select a marker or a cluster to centre and zoom. Browse individual records under **Observations** or use the previous and next controls. Counts refer to observations. Several pixels or passes can refer to the same event. The Google Maps link shows reference imagery, which can predate an event.
- Marker colour encodes instrument confidence. VIIRS uses low, nominal or high. For the legend MODIS values are grouped below 30, 30–79 and 80 or higher. Read each original confidence in the detail panel. The cluster colour represents its leading observation. FRP in megawatts is instantaneous radiative power. It cannot establish burned area or an incident boundary.
- The hourly chart is accumulated locally from rolling 24-hour feeds, up to seven days and 1,500 observations per place. The newest are retained first. On first install and after downtime, earlier hours can be empty. Playback advances one hour per 0.8 seconds at 1× and displays the preceding 24 hours at each step. Drag the slider and release to seek. Playback preserves the map position and zoom. **Live** returns to the latest observations. Atmospheric and household panels remain current. Live screening pauses during playback. Archived wind appears only where available.

## Weather and smoke

Enabling forecasts sends latitude and longitude rounded to two decimal places to Open-Meteo. Surface wind is meteorological direction **from**. The map arrow points downwind. The wind screen checks whether a heat detection from the last six hours is within both the watch radius and 100 km, lies within the default 30° of the incoming surface wind and has modelled wind of at least 5 km/h by default at the monitored place. This heuristic omits plume height, terrain, changing weather and transport time. It cannot identify smoke origin, actual exposure, fire spread or safe air.

The PM2.5 curve starts at the current model hour and runs through the cached forecast window. CAMS global is coarse regional guidance, roughly 45 km. It can miss local conditions and includes particles from other sources. Indoor PM2.5 comes separately from an optional local sensor. The card expects a PM2.5 device class and µg/m³. Stale (over 30 minutes), invalid and unsupported reports show **Check source**. Local smoke, gas and CO binary alarms appear separately. An off report more than 24 hours old is marked for checking. Check hardware where HA does not expose fresh report times. Never use this card in place of dedicated alarms.

## Automations and messages

Under the place device use state or numeric state triggers with heat detections, nearest heat (km), modelled wind (km/h), modelled PM2.5 (µg/m³), possible wind aligned smoke and satellite feeds current. Treat unknown or unavailable separately from zero. A positive count during partial coverage is a lower bound.

Only explicitly selected `mobile_app_*` notify services receive messages. Each healthy satellite feed establishes its own baseline. New observations from that feed can trigger alerts even if another feed is offline. Modelled PM thresholds initialise independently. Failed feeds leave live analysis until recovery. Stripes on the timeline show hours with no recorded feed check, incomplete feeds or capped history. These checks cannot establish satellite overpasses. Native triggers continue in memory during a storage error. Built-in phone delivery pauses. Restarting during an outage can lose unsaved deduplication state. The cap still marks coverage as limited. New observations up to six hours old inside the alert radius and transitions into wind alignment within the smoke screening area can produce one combined message per evaluation. Cached forecast changes are checked every minute without extra downloads. Failed model requests suspend the affected estimates. The alert radius applies to new detections only. Indoor PM2.5 can trigger automations or standard escalation when enabled. Physical alarm messages require explicit opt-in. Quiet hours use the place clock and can span midnight. Equal hours disable quiet time. Quiet messages are skipped. Stored observation IDs suppress repeats across restarts. Saving fails closed for phone delivery. Failed notifications are not retried. A subsequent successful batch clears the service error. Service acceptance does not establish phone receipt. Optional sound requests normal iOS sound and an Android channel. Device settings determine actual playback. Critical sound and quiet-hour overrides require separate opt-in for physical alarms.

## Coverage, retention and providers

- [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/active_fire/) supplies public 24-hour VIIRS 375 m and MODIS 1 km near-real-time CSV products. The integration uses the smallest fitting [published download rectangle](https://firms.modaps.eosdis.nasa.gov/api/coordinates/all?format=json) by angular area, or the larger Global downloads near boundaries and the date line. Only a region is requested. We acknowledge use of data from NASA's Fire Information for Resource Management System (FIRMS), part of NASA EOSDIS. See [NASA data and citations](https://www.earthdata.nasa.gov/data/tools/firms). No NASA endorsement is implied. Clouds, revisit gaps, industrial sources, processing delays and sensor outages affect detections. Satellite data can lag by hours.
- [Open-Meteo weather](https://open-meteo.com/en/docs) and [CAMS air quality via Open-Meteo](https://open-meteo.com/en/docs/air-quality-api) are optional. The free endpoints are for [non-commercial use within provider limits](https://open-meteo.com/en/terms). Data credit Open-Meteo and Copernicus Atmosphere Monitoring Service, adapted for local display under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Neither the European Commission nor ECMWF is responsible for this use.
- The default map is local. Coastline data is simplified from [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) public domain vectors. To rebuild, save the 10m physical coastline archive as `.work/coasts.zip` and run `python tools/coast.py`. Selecting **Streets** requests visible tiles from [OpenStreetMap](https://operations.osmfoundation.org/policies/tiles/) and discloses the viewport, browser IP and referrer. No bulk downloads. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). External satellite links send the selected observation coordinates to Google on click.
- Polling is every 60–180 minutes. Simultaneous requests share a cache by URL. Failed requests back off exponentially up to one day and respect longer Retry-After values. Source health shows last successful file or fetch time and next scheduled check. A successful download does not imply a recent satellite overpass. Files older than three hours, oversized downloads, invalid data or missing metadata can reduce coverage. Cached observations age out of the live view. They can remain in history.
- Place coordinates, selected entity IDs and filtered history are available in HA to users with access to the heat detections entity. Its dashboard snapshot is excluded from recorder attributes. Protect HA access and backups. Data is not routed through a developer server.

## Limitations

This is an early awareness tool. Always follow official local warnings. No automatic incident resolution, verified fire status, evacuation advice or fire danger index is inferred. Do not use a loss of data as an all-clear. [Report an issue](https://github.com/skstussy/ha-fire-watch-global/issues) with versions and redacted source status. Omit coordinates, home names, tokens and device identifiers.

"""Visual automation triggers scoped to a Fire Watch Global device."""

import probatio as vol
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.trigger import Trigger

from .const import DOMAIN


class WatchTrigger(Trigger):
    @classmethod
    async def async_validate_config(cls, hass, config):
        return vol.Schema({vol.Required("options"): {vol.Required("device_id"): str}})(config)

    def __init__(self, hass, config):
        super().__init__(hass, config)
        self.device = config.options["device_id"]
        self.signal = DOMAIN + "_" + config.key.split(".")[-1]

    async def async_attach_runner(self, run_action, did_not_trigger=None):
        @callback
        def changed(device, place, kind, extra=None):
            if device == self.device:
                run_action(
                    {"device_id": device, "place": place, "kind": kind, **(extra or {})}, kind
                )

        return async_dispatcher_connect(self._hass, self.signal, changed)


async def async_get_triggers(hass):
    return {
        key: WatchTrigger
        for key in (
            "nearby",
            "proximity",
            "activity",
            "alignment",
            "outlook",
            "particles",
            "gap",
            "official",
            "revised",
            "resolved",
            "recovery",
            "reversal",
            "edge_near",
            "room_rise",
            "detector_lost",
            "coverage",
            "watch_update",
            "rapid",
            "sustained",
            "forecast_turn",
            "perimeter_change",
            "wind_window",
            "window_shift",
            "zone_entry",
            "edge_crossing",
            "evidence_overlap",
            "outside_high",
            "inside_after",
            "watch_resolved",
            "source_lost",
            "source_recovered",
            "delivery_failed",
            "storage_recovered",
            "particle_overlap",
            "multi_satellite",
            "heat_increase",
            "air_return",
            "smoke_stronger",
            "smoke_weaker",
            "warning_cancelled",
            "essential_loss",
            "attention_change",
            "room_elevated",
            "possible_infiltration",
            "sustained_room",
            "persistent_gap",
            "maintenance_due",
            "indicator_agreement",
            "warning_expired",
            "provider_degraded",
            "room_pair",
            "room_return",
            "outdoor_jump",
            "multiple_rooms",
            "monitor_lost",
            "alarm_stale",
            "watch_support",
            "boundary_closer",
            "suppression_expired",
            "priority_held",
            "approaching_window",
            "exposure_up",
            "exposure_down",
            "paired_context",
            "rooms_sustained",
            "typical_indoor",
            "group_return",
            "watch_combined",
            "monitor_unreliable",
            "essential_restored",
            "window_earlier",
            "wind_turns",
            "wind_disagreement",
            "forecast_exceeded",
            "timed_entry",
            "rooms_unusual",
            "fan_measured",
            "detector_gap",
            "shared_report",
            "quality_fell",
            "period_new",
            "period_extended",
            "period_withdrawn",
            "wind_variable",
            "outside_unusual",
            "monitors_disagree",
            "slow_return",
            "fan_reduction",
            "additional_place",
            "equipment_degraded",
            "support_gained",
            "support_lost",
            "outside_first",
            "indoor_first",
            "channel_decline",
            "filter_decline",
            "polygon_entry",
            "property_joined",
            "duration_reached",
            "filter_due",
            "arrival_soon",
            "arrival_changed",
            "activity_rising",
            "coverage_declined",
            "ingress_review",
            "rooms_elevated",
            "channel_restored",
            "service_recovery",
            "shared_expanded",
            "zone_coverage_restored",
            "assessment_up",
            "assessment_down",
            "aligned_sources",
            "source_near",
            "window_rise",
            "room_above",
            "room_slow",
            "fan_low",
            "sensor_conflict",
            "readiness_drop",
        )
    }

"""Offline schema checks for sanitised ACT samples. Never creates live reports."""

from datetime import datetime
from math import isfinite
from pathlib import Path
from xml.etree import ElementTree as ET

CAP = "{urn:oasis:names:tc:emergency:cap:1.2}"


def assess(data):
    """Return evidence about dispatch messages only, even for cancellation or absence."""
    events = []
    seen = set()
    for alert in ET.fromstring(data).iter(CAP + "alert"):
        uid = alert.findtext(CAP + "identifier")
        sent = datetime.fromisoformat(alert.findtext(CAP + "sent") or "")
        if not uid or not sent.tzinfo or uid in seen:
            raise ValueError("Invalid identity or time")
        seen.add(uid)
        if alert.findtext(CAP + "status") != "Actual" or alert.findtext(CAP + "scope") != "Public":
            continue
        for info in alert.findall(CAP + "info"):
            fields = {
                p.findtext(CAP + "valueName"): p.findtext(CAP + "value")
                for p in info.findall(CAP + "parameter")
            }
            if (
                info.findtext(CAP + "event") != "Bushfire"
                or fields.get("IsFire") != "Yes"
                or fields.get("IncidentType") != "GRASS AND BUSH FIRE"
            ):
                continue
            center, radius = (info.findtext(CAP + "area/" + CAP + "circle") or "").split()
            y, x = map(float, center.split(","))
            if not (
                -90 <= y <= 90
                and -180 <= x <= 180
                and isfinite(float(radius))
                and float(radius) >= 0
            ):
                raise ValueError("Invalid CAP circle")
            kind = alert.findtext(CAP + "msgType")
            if kind in ("Alert", "Update", "Cancel"):
                events.append(
                    (sent, kind, fields.get("ResourceStatus"), fields.get("ControlStatus"))
                )
    return sorted(events)


if __name__ == "__main__":
    sample = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "act_dispatch.xml"
    print(len(assess(sample.read_bytes())), "dispatch sample(s). Live feed disabled.")

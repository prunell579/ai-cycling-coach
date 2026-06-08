import math
from datetime import date, datetime, timedelta
from typing import Any

from app.database.models import TrainingWeek


def iso_week_start(d: date) -> date:
    """Return the Monday of the ISO week containing d."""
    return d - timedelta(days=d.weekday())


def group_by_week(activities: list[dict[str, Any]]) -> dict[date, list[dict[str, Any]]]:
    weeks: dict[date, list[dict[str, Any]]] = {}
    for act in activities:
        raw = act.get("start_date") or act.get("start_time")
        if not raw:
            continue
        d = datetime.fromisoformat(raw).date()
        ws = iso_week_start(d)
        weeks.setdefault(ws, []).append(act)
    return weeks


def compute_weekly_totals(activities: list[dict[str, Any]]) -> dict[str, Any]:
    total_tss = 0.0
    total_hours = 0.0
    total_distance = 0.0
    rpe_list: list[float] = []
    time_in_zones: dict[str, float] = {}
    activity_count = len(activities)

    for act in activities:
        tss = act.get("training_load") or 0
        if isinstance(tss, (int, float)):
            total_tss += tss

        duration = act.get("duration") or act.get("moving_time") or 0
        total_hours += duration / 3600

        dist = act.get("distance") or 0
        total_distance += dist

        rpe = act.get("rpe")
        if rpe is not None:
            try:
                rpe_list.append(float(rpe))
            except (ValueError, TypeError):
                pass

        tiz = act.get("time_in_zone")
        if tiz and isinstance(tiz, dict):
            for zone, seconds in tiz.items():
                if isinstance(seconds, (int, float)):
                    time_in_zones[zone] = time_in_zones.get(zone, 0) + seconds

    rpe_avg = round(sum(rpe_list) / len(rpe_list), 1) if rpe_list else None

    return {
        "total_tss": round(total_tss, 1),
        "total_hours": round(total_hours, 2),
        "total_distance_km": round(total_distance / 1000, 1),
        "activity_count": activity_count,
        "rpe_avg": rpe_avg,
        "time_in_zones": time_in_zones,
    }


def compute_pmc(
    weekly_tss_list: list[float],
    ctl_const: int = 42,
    atl_const: int = 7,
) -> tuple[float, float, float]:
    """Compute CTL, ATL, TSB from a list of weekly TSS values."""
    if not weekly_tss_list:
        return 0.0, 0.0, 0.0

    ctl = weekly_tss_list[0]
    atl = weekly_tss_list[0]

    for tss in weekly_tss_list[1:]:
        ctl = ctl + (tss - ctl) * (1 - math.exp(-1 / ctl_const))
        atl = atl + (tss - atl) * (1 - math.exp(-1 / atl_const))

    tsb = round(ctl - atl, 1)
    ctl = round(ctl, 1)
    atl = round(atl, 1)
    return ctl, atl, tsb


def build_weekly_summary(
    week_start: date,
    activities: list[dict[str, Any]],
    prior_weeks_tss: list[float] | None = None,
) -> dict[str, Any]:
    totals = compute_weekly_totals(activities)
    prior = (prior_weeks_tss or []) + [totals["total_tss"]]
    ctl, atl, tsb = compute_pmc(prior)

    return {
        "week_start": week_start.isoformat(),
        **totals,
        "ctl": ctl,
        "atl": atl,
        "tsb": tsb,
    }

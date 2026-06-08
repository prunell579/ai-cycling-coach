from datetime import date, datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import AthleteProfile, TrainingWeek, User
from app.dependencies import verify_token
from app.services.intervals_client import IntervalsClient, IntervalsApiError
from app.services.training_analyzer import build_weekly_summary, group_by_week

router = APIRouter(
    prefix="/api/training",
    tags=["training"],
    dependencies=[Depends(verify_token)],
)


def _get_athlete_id() -> str:
    return "i273685"


def _last_completed_week_start() -> date:
    today = date.today()
    end_of_last_week = today - timedelta(days=today.weekday() + 1)
    return end_of_last_week - timedelta(days=6)


@router.post("/sync")
async def sync_week(db: Session = Depends(get_db)):
    athlete_id = _get_athlete_id()
    client = IntervalsClient()

    week_start = _last_completed_week_start()
    week_end = week_start + timedelta(days=6)

    try:
        activities = await client.list_activities(
            athlete_id,
            oldest=week_start.isoformat(),
            newest=week_end.isoformat(),
            limit=200,
        )
    except IntervalsApiError as e:
        return {"error": str(e)}

    grouped = group_by_week(activities)
    if week_start not in grouped:
        return {
            "week_start": week_start.isoformat(),
            "activities": 0,
            "message": "No activities found for this week",
        }

    prior_weeks_tss = _load_prior_weeks_tss(db, week_start, count=8)
    summary = build_weekly_summary(week_start, grouped[week_start], prior_weeks_tss)

    existing = (
        db.query(TrainingWeek)
        .filter(TrainingWeek.week_start == week_start)
        .first()
    )

    if existing:
        existing.raw_data = {"activities": activities}
        existing.total_tss = summary["total_tss"]
        existing.total_hours = summary["total_hours"]
        existing.ctl = summary["ctl"]
        existing.atl = summary["atl"]
        existing.tsb = summary["tsb"]
        existing.time_in_zones = summary.get("time_in_zones")
        existing.rpe_avg = summary.get("rpe_avg")
    else:
        training_week = TrainingWeek(
            user_id=_get_or_create_user(db),
            week_start=week_start,
            raw_data={"activities": activities},
            total_tss=summary["total_tss"],
            total_hours=summary["total_hours"],
            ctl=summary["ctl"],
            atl=summary["atl"],
            tsb=summary["tsb"],
            time_in_zones=summary.get("time_in_zones"),
            rpe_avg=summary.get("rpe_avg"),
        )
        db.add(training_week)

    db.commit()

    return {
        "week_start": week_start.isoformat(),
        "activities": len(grouped[week_start]),
        **summary,
    }


@router.get("/weeks")
def list_weeks(db: Session = Depends(get_db)):
    weeks = (
        db.query(TrainingWeek)
        .order_by(TrainingWeek.week_start.desc())
        .limit(10)
        .all()
    )
    return [
        {
            "id": w.id,
            "week_start": w.week_start.isoformat(),
            "total_tss": w.total_tss,
            "total_hours": w.total_hours,
            "ctl": w.ctl,
            "atl": w.atl,
            "tsb": w.tsb,
            "activity_count": len(w.raw_data.get("activities", []))
            if w.raw_data
            else 0,
        }
        for w in weeks
    ]


@router.get("/weeks/{week_start}")
def get_week(week_start: str, db: Session = Depends(get_db)):
    ws = date.fromisoformat(week_start)
    week = (
        db.query(TrainingWeek)
        .filter(TrainingWeek.week_start == ws)
        .first()
    )
    if not week:
        return {"error": "Week not found"}
    return {
        "id": week.id,
        "week_start": week.week_start.isoformat(),
        "total_tss": week.total_tss,
        "total_hours": week.total_hours,
        "ctl": week.ctl,
        "atl": week.atl,
        "tsb": week.tsb,
        "rpe_avg": week.rpe_avg,
        "time_in_zones": week.time_in_zones,
        "activities": week.raw_data.get("activities", []) if week.raw_data else [],
    }


def _get_or_create_user(db: Session) -> str:
    user = db.query(User).first()
    if user:
        return user.id
    user = User(google_id="single-user", email="user@localhost")
    db.add(user)
    db.flush()

    profile = AthleteProfile(user_id=user.id)
    db.add(profile)
    db.flush()

    return user.id


def _load_prior_weeks_tss(
    db: Session, week_start: date, count: int = 8
) -> list[float]:
    weeks = (
        db.query(TrainingWeek)
        .filter(TrainingWeek.week_start < week_start)
        .order_by(TrainingWeek.week_start.asc())
        .limit(count)
        .all()
    )
    return [w.total_tss for w in weeks if w.total_tss is not None]

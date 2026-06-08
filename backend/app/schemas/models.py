from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class UserCreate(BaseModel):
    google_id: str
    email: str


class UserResponse(BaseModel):
    id: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class AthleteProfileResponse(BaseModel):
    id: str
    ftp: Optional[int] = None
    weight_kg: Optional[float] = None
    max_hr: Optional[int] = None
    resting_hr: Optional[int] = None
    weekly_availability_hours: Optional[float] = None

    class Config:
        from_attributes = True


class SeasonGoalCreate(BaseModel):
    a_event: Optional[str] = None
    a_event_date: Optional[date] = None
    b_events: Optional[list] = None
    season_phase: Optional[str] = None
    notes: Optional[str] = None


class SeasonGoalResponse(BaseModel):
    id: str
    a_event: Optional[str] = None
    a_event_date: Optional[date] = None
    b_events: Optional[list] = None
    season_phase: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class TrainingWeekResponse(BaseModel):
    id: str
    week_start: date
    total_tss: Optional[float] = None
    total_hours: Optional[float] = None
    ctl: Optional[float] = None
    atl: Optional[float] = None
    tsb: Optional[float] = None
    rpe_avg: Optional[float] = None

    class Config:
        from_attributes = True


class PlannedWeekResponse(BaseModel):
    id: str
    week_start: date
    plan: Optional[dict] = None
    generated_by: Optional[str] = None
    user_feedback: Optional[str] = None

    class Config:
        from_attributes = True


class ChatMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

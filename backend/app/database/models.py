import uuid
from datetime import date, datetime

from sqlalchemy import Column, String, Integer, Float, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database.connection import Base


def _uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=_uuid)
    google_id = Column(String, unique=True, nullable=False)
    email = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    profile = relationship("AthleteProfile", back_populates="user", uselist=False)
    season_goals = relationship("SeasonGoal", back_populates="user")
    training_weeks = relationship("TrainingWeek", back_populates="user")
    planned_weeks = relationship("PlannedWeek", back_populates="user")
    chat_messages = relationship("ChatMessage", back_populates="user")


class AthleteProfile(Base):
    __tablename__ = "athlete_profiles"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    ftp = Column(Integer, nullable=True)
    weight_kg = Column(Float, nullable=True)
    max_hr = Column(Integer, nullable=True)
    resting_hr = Column(Integer, nullable=True)
    weekly_availability_hours = Column(Float, nullable=True)
    intervals_api_key = Column(String, nullable=True)

    user = relationship("User", back_populates="profile")


class SeasonGoal(Base):
    __tablename__ = "season_goals"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    a_event = Column(String, nullable=True)
    a_event_date = Column(Date, nullable=True)
    b_events = Column(JSON, nullable=True)
    season_phase = Column(String, nullable=True)
    notes = Column(Text, nullable=True)

    user = relationship("User", back_populates="season_goals")


class TrainingWeek(Base):
    __tablename__ = "training_weeks"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    week_start = Column(Date, nullable=False)
    raw_data = Column(JSON, nullable=True)

    total_tss = Column(Float, nullable=True)
    total_hours = Column(Float, nullable=True)
    ctl = Column(Float, nullable=True)
    atl = Column(Float, nullable=True)
    tsb = Column(Float, nullable=True)
    time_in_zones = Column(JSON, nullable=True)
    rpe_avg = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="training_weeks")


class PlannedWeek(Base):
    __tablename__ = "planned_weeks"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    week_start = Column(Date, nullable=False)
    plan = Column(JSON, nullable=True)
    generated_by = Column(String, nullable=True)
    user_feedback = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="planned_weeks")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    context = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="chat_messages")

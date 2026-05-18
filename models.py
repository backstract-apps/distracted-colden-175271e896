from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class FocusSessions(Base):
    __tablename__ = "focus_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    task_id = Column(Integer, nullable=True)
    session_type = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    completed = Column(Integer, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MilestoneBadges(Base):
    __tablename__ = "milestone_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    badge_key = Column(String)
    badge_label = Column(String)
    earned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OnboardingResponses(Base):
    __tablename__ = "onboarding_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    work_style = Column(String, nullable=True)
    daily_focus_goal_minutes = Column(Integer, nullable=True)
    primary_use_case = Column(String, nullable=True)
    completed = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StreakHistory(Base):
    __tablename__ = "streak_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    active_date = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StreakRecords(Base):
    __tablename__ = "streak_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    current_streak_days = Column(Integer, nullable=True)
    longest_streak_days = Column(Integer, nullable=True)
    last_active_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    freeze_tokens = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TaskTags(Base):
    __tablename__ = "task_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer)
    tag_name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Tasks(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    parent_task_id = Column(Integer, nullable=True)
    title = Column(String)
    description = Column(String, nullable=True)
    priority = Column(String, nullable=True)
    status = Column(String, nullable=True)
    due_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    focus_duration_minutes = Column(Integer, nullable=True)
    short_break_minutes = Column(Integer, nullable=True)
    long_break_minutes = Column(Integer, nullable=True)
    sessions_before_long_break = Column(Integer, nullable=True)
    auto_start_breaks = Column(Integer, nullable=True)
    auto_start_focus = Column(Integer, nullable=True)
    daily_focus_goal_minutes = Column(Integer, nullable=True)
    sound_enabled = Column(Integer, nullable=True)
    ambient_sound = Column(String, nullable=True)
    notifications_enabled = Column(Integer, nullable=True)
    theme = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



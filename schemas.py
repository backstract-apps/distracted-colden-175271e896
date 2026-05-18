from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class FocusSessions(BaseModel):
    user_id: int
    task_id: Optional[Union[int, float]]=None
    session_type: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    completed: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadFocusSessions(BaseModel):
    user_id: int
    task_id: Optional[Union[int, float]]=None
    session_type: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    completed: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MilestoneBadges(BaseModel):
    user_id: int
    badge_key: str
    badge_label: str
    earned_at_dt: Optional[Any]=None


class ReadMilestoneBadges(BaseModel):
    user_id: int
    badge_key: str
    badge_label: str
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OnboardingResponses(BaseModel):
    user_id: int
    work_style: Optional[str]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    primary_use_case: Optional[str]=None
    completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadOnboardingResponses(BaseModel):
    user_id: int
    work_style: Optional[str]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    primary_use_case: Optional[str]=None
    completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StreakHistory(BaseModel):
    user_id: int
    active_date: str
    created_at_dt: Optional[Any]=None


class ReadStreakHistory(BaseModel):
    user_id: int
    active_date: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StreakRecords(BaseModel):
    user_id: int
    current_streak_days: Optional[Union[int, float]]=None
    longest_streak_days: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    freeze_tokens: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadStreakRecords(BaseModel):
    user_id: int
    current_streak_days: Optional[Union[int, float]]=None
    longest_streak_days: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    freeze_tokens: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TaskTags(BaseModel):
    task_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None


class ReadTaskTags(BaseModel):
    task_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    user_id: int
    parent_task_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    priority: Optional[str]=None
    status: Optional[str]=None
    due_date_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTasks(BaseModel):
    user_id: int
    parent_task_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    priority: Optional[str]=None
    status: Optional[str]=None
    due_date_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSettings(BaseModel):
    user_id: int
    focus_duration_minutes: Optional[Union[int, float]]=None
    short_break_minutes: Optional[Union[int, float]]=None
    long_break_minutes: Optional[Union[int, float]]=None
    sessions_before_long_break: Optional[Union[int, float]]=None
    auto_start_breaks: Optional[Union[int, float]]=None
    auto_start_focus: Optional[Union[int, float]]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    sound_enabled: Optional[Union[int, float]]=None
    ambient_sound: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserSettings(BaseModel):
    user_id: int
    focus_duration_minutes: Optional[Union[int, float]]=None
    short_break_minutes: Optional[Union[int, float]]=None
    long_break_minutes: Optional[Union[int, float]]=None
    sessions_before_long_break: Optional[Union[int, float]]=None
    auto_start_breaks: Optional[Union[int, float]]=None
    auto_start_focus: Optional[Union[int, float]]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    sound_enabled: Optional[Union[int, float]]=None
    ambient_sound: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostFocusSessions(BaseModel):
    user_id: int = Field(...)
    task_id: Optional[int]=None
    session_type: Optional[str]=None
    duration_minutes: Optional[int]=None
    completed: Optional[int]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFocusSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    task_id: Optional[int]=None
    session_type: Optional[str]=None
    duration_minutes: Optional[int]=None
    completed: Optional[int]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMilestoneBadges(BaseModel):
    user_id: int = Field(...)
    badge_key: str = Field(..., max_length=100)
    badge_label: str = Field(..., max_length=255)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStreakHistory(BaseModel):
    user_id: Union[int, float] = Field(...)
    active_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStreakHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    active_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMilestoneBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    badge_key: str = Field(..., max_length=100)
    badge_label: str = Field(..., max_length=255)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTasks(BaseModel):
    user_id: Union[int, float] = Field(...)
    parent_task_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    priority: Optional[str]=None
    status: Optional[str]=None
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    parent_task_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    priority: Optional[str]=None
    status: Optional[str]=None
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTaskTags(BaseModel):
    task_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTaskTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    task_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    focus_duration_minutes: Optional[Union[int, float]]=None
    short_break_minutes: Optional[Union[int, float]]=None
    long_break_minutes: Optional[Union[int, float]]=None
    sessions_before_long_break: Optional[Union[int, float]]=None
    auto_start_breaks: Optional[Union[int, float]]=None
    auto_start_focus: Optional[Union[int, float]]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    sound_enabled: Optional[Union[int, float]]=None
    ambient_sound: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    focus_duration_minutes: Optional[Union[int, float]]=None
    short_break_minutes: Optional[Union[int, float]]=None
    long_break_minutes: Optional[Union[int, float]]=None
    sessions_before_long_break: Optional[Union[int, float]]=None
    auto_start_breaks: Optional[Union[int, float]]=None
    auto_start_focus: Optional[Union[int, float]]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    sound_enabled: Optional[Union[int, float]]=None
    ambient_sound: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOnboardingResponses(BaseModel):
    user_id: Union[int, float] = Field(...)
    work_style: Optional[str]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    primary_use_case: Optional[str]=None
    completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOnboardingResponsesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    work_style: Optional[str]=None
    daily_focus_goal_minutes: Optional[Union[int, float]]=None
    primary_use_case: Optional[str]=None
    completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStreakRecords(BaseModel):
    user_id: Union[int, float] = Field(...)
    current_streak_days: Optional[Union[int, float]]=None
    longest_streak_days: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[str]=None
    freeze_tokens: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStreakRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    current_streak_days: Optional[Union[int, float]]=None
    longest_streak_days: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[str]=None
    freeze_tokens: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetFocusSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_focus_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFocusSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_focus_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStreakHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_streak_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMilestoneBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_milestone_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreakHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_streak_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMilestoneBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_milestone_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTaskTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_task_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTaskTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_task_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOnboardingResponsesIdQueryParams(BaseModel):
    """Query parameter validation for get_onboarding_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOnboardingResponsesIdQueryParams(BaseModel):
    """Query parameter validation for delete_onboarding_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStreakRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_streak_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreakRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_streak_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

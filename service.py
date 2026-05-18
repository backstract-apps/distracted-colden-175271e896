from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_milestone_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.MilestoneBadges)

    milestone_badges_all = query.all()
    milestone_badges_all = (
        [new_data.to_dict() for new_data in milestone_badges_all]
        if milestone_badges_all
        else milestone_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_badges_all": milestone_badges_all},
    }
    return res


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """vLQ7gi7KwGBZByr8hVw09_XLotikWA7W8TstcW5DDmA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_focus_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.FocusSessions)

    focus_sessions_all = query.all()
    focus_sessions_all = (
        [new_data.to_dict() for new_data in focus_sessions_all]
        if focus_sessions_all
        else focus_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"focus_sessions_all": focus_sessions_all},
    }
    return res


async def get_focus_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FocusSessions)
    query = query.filter(and_(models.FocusSessions.id == id))

    focus_sessions_one = query.first()

    focus_sessions_one = (
        (
            focus_sessions_one.to_dict()
            if hasattr(focus_sessions_one, "to_dict")
            else vars(focus_sessions_one)
        )
        if focus_sessions_one
        else focus_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"focus_sessions_one": focus_sessions_one},
    }
    return res


async def post_focus_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostFocusSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    task_id: Union[int, float] = raw_data.task_id
    session_type: str = raw_data.session_type
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    completed: Union[int, float] = raw_data.completed
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "task_id": task_id,
        "user_id": user_id,
        "completed": completed,
        "ended_at_dt": ended_at_dt,
        "session_type": session_type,
        "started_at_dt": started_at_dt,
        "duration_minutes": duration_minutes,
    }
    new_focus_sessions = models.FocusSessions(**record_to_be_added)
    db.add(new_focus_sessions)
    db.commit()
    db.refresh(new_focus_sessions)
    focus_sessions_inserted_record = new_focus_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"focus_sessions_inserted_record": focus_sessions_inserted_record},
    }
    return res


async def put_focus_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFocusSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    task_id: Union[int, float] = raw_data.task_id
    session_type: str = raw_data.session_type
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    completed: Union[int, float] = raw_data.completed
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.FocusSessions)
    query = query.filter(and_(models.FocusSessions.id == id))
    focus_sessions_edited_record = query.first()

    if focus_sessions_edited_record:
        for key, value in {
            "id": id,
            "task_id": task_id,
            "user_id": user_id,
            "completed": completed,
            "ended_at_dt": ended_at_dt,
            "session_type": session_type,
            "started_at_dt": started_at_dt,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(focus_sessions_edited_record, key, value)

        db.commit()

        db.refresh(focus_sessions_edited_record)

        focus_sessions_edited_record = (
            focus_sessions_edited_record.to_dict()
            if hasattr(focus_sessions_edited_record, "to_dict")
            else vars(focus_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"focus_sessions_edited_record": focus_sessions_edited_record},
    }
    return res


async def delete_focus_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FocusSessions)
    query = query.filter(and_(models.FocusSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        focus_sessions_deleted = record_to_delete.to_dict()
    else:
        focus_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"focus_sessions_deleted": focus_sessions_deleted},
    }
    return res


async def get_streak_records(
    request: Request,
    db: Session,
):

    query = db.query(models.StreakRecords)

    streak_records_all = query.all()
    streak_records_all = (
        [new_data.to_dict() for new_data in streak_records_all]
        if streak_records_all
        else streak_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_records_all": streak_records_all},
    }
    return res


async def get_streak_history(
    request: Request,
    db: Session,
):

    query = db.query(models.StreakHistory)

    streak_history_all = query.all()
    streak_history_all = (
        [new_data.to_dict() for new_data in streak_history_all]
        if streak_history_all
        else streak_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_all": streak_history_all},
    }
    return res


async def get_streak_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakHistory)
    query = query.filter(and_(models.StreakHistory.id == id))

    streak_history_one = query.first()

    streak_history_one = (
        (
            streak_history_one.to_dict()
            if hasattr(streak_history_one, "to_dict")
            else vars(streak_history_one)
        )
        if streak_history_one
        else streak_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_one": streak_history_one},
    }
    return res


async def get_milestone_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MilestoneBadges)
    query = query.filter(and_(models.MilestoneBadges.id == id))

    milestone_badges_one = query.first()

    milestone_badges_one = (
        (
            milestone_badges_one.to_dict()
            if hasattr(milestone_badges_one, "to_dict")
            else vars(milestone_badges_one)
        )
        if milestone_badges_one
        else milestone_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_badges_one": milestone_badges_one},
    }
    return res


async def post_milestone_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostMilestoneBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_key: str = raw_data.badge_key
    badge_label: str = raw_data.badge_label
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_key": badge_key,
        "badge_label": badge_label,
        "earned_at_dt": earned_at_dt,
    }
    new_milestone_badges = models.MilestoneBadges(**record_to_be_added)
    db.add(new_milestone_badges)
    db.commit()
    db.refresh(new_milestone_badges)
    milestone_badges_inserted_record = new_milestone_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_badges_inserted_record": milestone_badges_inserted_record},
    }
    return res


async def post_streak_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreakHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    active_date: str = convert_to_datetime(raw_data.active_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "active_date": active_date,
        "created_at_dt": created_at_dt,
    }
    new_streak_history = models.StreakHistory(**record_to_be_added)
    db.add(new_streak_history)
    db.commit()
    db.refresh(new_streak_history)
    streak_history_inserted_record = new_streak_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_inserted_record": streak_history_inserted_record},
    }
    return res


async def put_streak_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreakHistoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    active_date: str = convert_to_datetime(raw_data.active_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StreakHistory)
    query = query.filter(and_(models.StreakHistory.id == id))
    streak_history_edited_record = query.first()

    if streak_history_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "active_date": active_date,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(streak_history_edited_record, key, value)

        db.commit()

        db.refresh(streak_history_edited_record)

        streak_history_edited_record = (
            streak_history_edited_record.to_dict()
            if hasattr(streak_history_edited_record, "to_dict")
            else vars(streak_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_edited_record": streak_history_edited_record},
    }
    return res


async def delete_streak_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakHistory)
    query = query.filter(and_(models.StreakHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        streak_history_deleted = record_to_delete.to_dict()
    else:
        streak_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_history_deleted": streak_history_deleted},
    }
    return res


async def put_milestone_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMilestoneBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_key: str = raw_data.badge_key
    badge_label: str = raw_data.badge_label
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.MilestoneBadges)
    query = query.filter(and_(models.MilestoneBadges.id == id))
    milestone_badges_edited_record = query.first()

    if milestone_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_key": badge_key,
            "badge_label": badge_label,
            "earned_at_dt": earned_at_dt,
        }.items():
            setattr(milestone_badges_edited_record, key, value)

        db.commit()

        db.refresh(milestone_badges_edited_record)

        milestone_badges_edited_record = (
            milestone_badges_edited_record.to_dict()
            if hasattr(milestone_badges_edited_record, "to_dict")
            else vars(milestone_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_badges_edited_record": milestone_badges_edited_record},
    }
    return res


async def delete_milestone_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MilestoneBadges)
    query = query.filter(and_(models.MilestoneBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        milestone_badges_deleted = record_to_delete.to_dict()
    else:
        milestone_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_badges_deleted": milestone_badges_deleted},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    user_id: Union[int, float] = raw_data.user_id
    parent_task_id: Union[int, float] = raw_data.parent_task_id
    title: str = raw_data.title
    description: str = raw_data.description
    priority: str = raw_data.priority
    status: str = raw_data.status
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "user_id": user_id,
        "priority": priority,
        "description": description,
        "due_date_dt": due_date_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "parent_task_id": parent_task_id,
        "completed_at_dt": completed_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    parent_task_id: Union[int, float] = raw_data.parent_task_id
    title: str = raw_data.title
    description: str = raw_data.description
    priority: str = raw_data.priority
    status: str = raw_data.status
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "user_id": user_id,
            "priority": priority,
            "description": description,
            "due_date_dt": due_date_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "parent_task_id": parent_task_id,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """vLQ7gi7KwGBZByr8hVw09_XLotikWA7W8TstcW5DDmA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_task_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.TaskTags)

    task_tags_all = query.all()
    task_tags_all = (
        [new_data.to_dict() for new_data in task_tags_all]
        if task_tags_all
        else task_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_tags_all": task_tags_all},
    }
    return res


async def get_task_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaskTags)
    query = query.filter(and_(models.TaskTags.id == id))

    task_tags_one = query.first()

    task_tags_one = (
        (
            task_tags_one.to_dict()
            if hasattr(task_tags_one, "to_dict")
            else vars(task_tags_one)
        )
        if task_tags_one
        else task_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_tags_one": task_tags_one},
    }
    return res


async def post_task_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostTaskTags,
):
    task_id: Union[int, float] = raw_data.task_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "task_id": task_id,
        "tag_name": tag_name,
        "created_at_dt": created_at_dt,
    }
    new_task_tags = models.TaskTags(**record_to_be_added)
    db.add(new_task_tags)
    db.commit()
    db.refresh(new_task_tags)
    task_tags_inserted_record = new_task_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_tags_inserted_record": task_tags_inserted_record},
    }
    return res


async def put_task_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTaskTagsId,
):
    id: str = raw_data.id
    task_id: Union[int, float] = raw_data.task_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TaskTags)
    query = query.filter(and_(models.TaskTags.id == id))
    task_tags_edited_record = query.first()

    if task_tags_edited_record:
        for key, value in {
            "id": id,
            "task_id": task_id,
            "tag_name": tag_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(task_tags_edited_record, key, value)

        db.commit()

        db.refresh(task_tags_edited_record)

        task_tags_edited_record = (
            task_tags_edited_record.to_dict()
            if hasattr(task_tags_edited_record, "to_dict")
            else vars(task_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_tags_edited_record": task_tags_edited_record},
    }
    return res


async def delete_task_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaskTags)
    query = query.filter(and_(models.TaskTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        task_tags_deleted = record_to_delete.to_dict()
    else:
        task_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_tags_deleted": task_tags_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwYXZpdGFyLnJhbmFAbWF5c29uLmRldiIsICJ1c2VyX2lkIjogIjg2NDZmOTlkYmM5ZTRhYzk5NmY2NmJiZjkwODk5ZTFiIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlBhdml0YXJSYW5hIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc5Njg3MzczLCAiZXhwaXJ5X3RpbWUiOiAxNzc5Njg3MzczfSgp10Wi2VQksTYS1_QxN_BycKlWjKPDjkNrTVrEcphOF5MJBAcvjVTgb6doOhVss73T4IMa3UktufnAR5GxlQM",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_28a4e09405b94842861185adb4f4a13f",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_user_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
    return res


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    focus_duration_minutes: Union[int, float] = raw_data.focus_duration_minutes
    short_break_minutes: Union[int, float] = raw_data.short_break_minutes
    long_break_minutes: Union[int, float] = raw_data.long_break_minutes
    sessions_before_long_break: Union[int, float] = raw_data.sessions_before_long_break
    auto_start_breaks: Union[int, float] = raw_data.auto_start_breaks
    auto_start_focus: Union[int, float] = raw_data.auto_start_focus
    daily_focus_goal_minutes: Union[int, float] = raw_data.daily_focus_goal_minutes
    sound_enabled: Union[int, float] = raw_data.sound_enabled
    ambient_sound: str = raw_data.ambient_sound
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    theme: str = raw_data.theme
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "theme": theme,
        "user_id": user_id,
        "ambient_sound": ambient_sound,
        "created_at_dt": created_at_dt,
        "sound_enabled": sound_enabled,
        "updated_at_dt": updated_at_dt,
        "auto_start_focus": auto_start_focus,
        "auto_start_breaks": auto_start_breaks,
        "long_break_minutes": long_break_minutes,
        "short_break_minutes": short_break_minutes,
        "notifications_enabled": notifications_enabled,
        "focus_duration_minutes": focus_duration_minutes,
        "daily_focus_goal_minutes": daily_focus_goal_minutes,
        "sessions_before_long_break": sessions_before_long_break,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    focus_duration_minutes: Union[int, float] = raw_data.focus_duration_minutes
    short_break_minutes: Union[int, float] = raw_data.short_break_minutes
    long_break_minutes: Union[int, float] = raw_data.long_break_minutes
    sessions_before_long_break: Union[int, float] = raw_data.sessions_before_long_break
    auto_start_breaks: Union[int, float] = raw_data.auto_start_breaks
    auto_start_focus: Union[int, float] = raw_data.auto_start_focus
    daily_focus_goal_minutes: Union[int, float] = raw_data.daily_focus_goal_minutes
    sound_enabled: Union[int, float] = raw_data.sound_enabled
    ambient_sound: str = raw_data.ambient_sound
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    theme: str = raw_data.theme
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "user_id": user_id,
            "ambient_sound": ambient_sound,
            "created_at_dt": created_at_dt,
            "sound_enabled": sound_enabled,
            "updated_at_dt": updated_at_dt,
            "auto_start_focus": auto_start_focus,
            "auto_start_breaks": auto_start_breaks,
            "long_break_minutes": long_break_minutes,
            "short_break_minutes": short_break_minutes,
            "notifications_enabled": notifications_enabled,
            "focus_duration_minutes": focus_duration_minutes,
            "daily_focus_goal_minutes": daily_focus_goal_minutes,
            "sessions_before_long_break": sessions_before_long_break,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def delete_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
    }
    return res


async def get_onboarding_responses(
    request: Request,
    db: Session,
):

    query = db.query(models.OnboardingResponses)

    onboarding_responses_all = query.all()
    onboarding_responses_all = (
        [new_data.to_dict() for new_data in onboarding_responses_all]
        if onboarding_responses_all
        else onboarding_responses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"onboarding_responses_all": onboarding_responses_all},
    }
    return res


async def get_onboarding_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OnboardingResponses)
    query = query.filter(and_(models.OnboardingResponses.id == id))

    onboarding_responses_one = query.first()

    onboarding_responses_one = (
        (
            onboarding_responses_one.to_dict()
            if hasattr(onboarding_responses_one, "to_dict")
            else vars(onboarding_responses_one)
        )
        if onboarding_responses_one
        else onboarding_responses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"onboarding_responses_one": onboarding_responses_one},
    }
    return res


async def post_onboarding_responses(
    request: Request,
    db: Session,
    raw_data: schemas.PostOnboardingResponses,
):
    user_id: Union[int, float] = raw_data.user_id
    work_style: str = raw_data.work_style
    daily_focus_goal_minutes: Union[int, float] = raw_data.daily_focus_goal_minutes
    primary_use_case: str = raw_data.primary_use_case
    completed: Union[int, float] = raw_data.completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "completed": completed,
        "work_style": work_style,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "primary_use_case": primary_use_case,
        "daily_focus_goal_minutes": daily_focus_goal_minutes,
    }
    new_onboarding_responses = models.OnboardingResponses(**record_to_be_added)
    db.add(new_onboarding_responses)
    db.commit()
    db.refresh(new_onboarding_responses)
    onboarding_responses_inserted_record = new_onboarding_responses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "onboarding_responses_inserted_record": onboarding_responses_inserted_record
        },
    }
    return res


async def put_onboarding_responses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOnboardingResponsesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    work_style: str = raw_data.work_style
    daily_focus_goal_minutes: Union[int, float] = raw_data.daily_focus_goal_minutes
    primary_use_case: str = raw_data.primary_use_case
    completed: Union[int, float] = raw_data.completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OnboardingResponses)
    query = query.filter(and_(models.OnboardingResponses.id == id))
    onboarding_responses_edited_record = query.first()

    if onboarding_responses_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "completed": completed,
            "work_style": work_style,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "primary_use_case": primary_use_case,
            "daily_focus_goal_minutes": daily_focus_goal_minutes,
        }.items():
            setattr(onboarding_responses_edited_record, key, value)

        db.commit()

        db.refresh(onboarding_responses_edited_record)

        onboarding_responses_edited_record = (
            onboarding_responses_edited_record.to_dict()
            if hasattr(onboarding_responses_edited_record, "to_dict")
            else vars(onboarding_responses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "onboarding_responses_edited_record": onboarding_responses_edited_record
        },
    }
    return res


async def delete_onboarding_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OnboardingResponses)
    query = query.filter(and_(models.OnboardingResponses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        onboarding_responses_deleted = record_to_delete.to_dict()
    else:
        onboarding_responses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"onboarding_responses_deleted": onboarding_responses_deleted},
    }
    return res


async def get_streak_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakRecords)
    query = query.filter(and_(models.StreakRecords.id == id))

    streak_records_one = query.first()

    streak_records_one = (
        (
            streak_records_one.to_dict()
            if hasattr(streak_records_one, "to_dict")
            else vars(streak_records_one)
        )
        if streak_records_one
        else streak_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_records_one": streak_records_one},
    }
    return res


async def post_streak_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreakRecords,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak_days: Union[int, float] = raw_data.current_streak_days
    longest_streak_days: Union[int, float] = raw_data.longest_streak_days
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    freeze_tokens: Union[int, float] = raw_data.freeze_tokens
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "freeze_tokens": freeze_tokens,
        "updated_at_dt": updated_at_dt,
        "current_streak_days": current_streak_days,
        "last_active_date_dt": last_active_date_dt,
        "longest_streak_days": longest_streak_days,
    }
    new_streak_records = models.StreakRecords(**record_to_be_added)
    db.add(new_streak_records)
    db.commit()
    db.refresh(new_streak_records)
    streak_records_inserted_record = new_streak_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_records_inserted_record": streak_records_inserted_record},
    }
    return res


async def put_streak_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreakRecordsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak_days: Union[int, float] = raw_data.current_streak_days
    longest_streak_days: Union[int, float] = raw_data.longest_streak_days
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    freeze_tokens: Union[int, float] = raw_data.freeze_tokens
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StreakRecords)
    query = query.filter(and_(models.StreakRecords.id == id))
    streak_records_edited_record = query.first()

    if streak_records_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "freeze_tokens": freeze_tokens,
            "updated_at_dt": updated_at_dt,
            "current_streak_days": current_streak_days,
            "last_active_date_dt": last_active_date_dt,
            "longest_streak_days": longest_streak_days,
        }.items():
            setattr(streak_records_edited_record, key, value)

        db.commit()

        db.refresh(streak_records_edited_record)

        streak_records_edited_record = (
            streak_records_edited_record.to_dict()
            if hasattr(streak_records_edited_record, "to_dict")
            else vars(streak_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_records_edited_record": streak_records_edited_record},
    }
    return res


async def delete_streak_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakRecords)
    query = query.filter(and_(models.StreakRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        streak_records_deleted = record_to_delete.to_dict()
    else:
        streak_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_records_deleted": streak_records_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """vLQ7gi7KwGBZByr8hVw09_XLotikWA7W8TstcW5DDmA=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res

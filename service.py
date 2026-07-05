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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_memories(
    request: Request,
    db: Session,
):

    query = db.query(models.Memories)

    memories_all = query.all()
    memories_all = (
        [new_data.to_dict() for new_data in memories_all]
        if memories_all
        else memories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memories_all": memories_all},
    }
    return res


async def get_stories(
    request: Request,
    db: Session,
):

    query = db.query(models.Stories)

    stories_all = query.all()
    stories_all = (
        [new_data.to_dict() for new_data in stories_all] if stories_all else stories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_all": stories_all},
    }
    return res


async def get_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    stories_one = query.first()

    stories_one = (
        (
            stories_one.to_dict()
            if hasattr(stories_one, "to_dict")
            else vars(stories_one)
        )
        if stories_one
        else stories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_one": stories_one},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def post_stories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStories,
):
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    caption: str = raw_data.caption
    filter_applied: str = raw_data.filter_applied
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "user_id": user_id,
        "media_url": media_url,
        "media_type": media_type,
        "view_count": view_count,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "filter_applied": filter_applied,
    }
    new_stories = models.Stories(**record_to_be_added)
    db.add(new_stories)
    db.commit()
    db.refresh(new_stories)
    stories_inserted_record = new_stories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_inserted_record": stories_inserted_record},
    }
    return res


async def get_friendships(
    request: Request,
    db: Session,
):

    query = db.query(models.Friendships)

    friendships_all = query.all()
    friendships_all = (
        [new_data.to_dict() for new_data in friendships_all]
        if friendships_all
        else friendships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_all": friendships_all},
    }
    return res


async def get_snaps(
    request: Request,
    db: Session,
):

    query = db.query(models.Snaps)

    snaps_all = query.all()
    snaps_all = (
        [new_data.to_dict() for new_data in snaps_all] if snaps_all else snaps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snaps_all": snaps_all},
    }
    return res


async def get_snap_events(
    request: Request,
    db: Session,
):

    query = db.query(models.SnapEvents)

    snap_events_all = query.all()
    snap_events_all = (
        [new_data.to_dict() for new_data in snap_events_all]
        if snap_events_all
        else snap_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_events_all": snap_events_all},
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


async def get_snap_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapEvents)
    query = query.filter(and_(models.SnapEvents.id == id))

    snap_events_one = query.first()

    snap_events_one = (
        (
            snap_events_one.to_dict()
            if hasattr(snap_events_one, "to_dict")
            else vars(snap_events_one)
        )
        if snap_events_one
        else snap_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_events_one": snap_events_one},
    }
    return res


async def post_snap_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapEvents,
):
    snap_id: Union[int, float] = raw_data.snap_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    event_type: str = raw_data.event_type
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    record_to_be_added = {
        "snap_id": snap_id,
        "viewer_id": viewer_id,
        "event_type": event_type,
        "occurred_at_dt": occurred_at_dt,
    }
    new_snap_events = models.SnapEvents(**record_to_be_added)
    db.add(new_snap_events)
    db.commit()
    db.refresh(new_snap_events)
    snap_events_inserted_record = new_snap_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_events_inserted_record": snap_events_inserted_record},
    }
    return res


async def get_friendships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.id == id))

    friendships_one = query.first()

    friendships_one = (
        (
            friendships_one.to_dict()
            if hasattr(friendships_one, "to_dict")
            else vars(friendships_one)
        )
        if friendships_one
        else friendships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_one": friendships_one},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def post_friendships(
    request: Request,
    db: Session,
    raw_data: schemas.PostFriendships,
):
    user_id_1: Union[int, float] = raw_data.user_id_1
    user_id_2: Union[int, float] = raw_data.user_id_2
    status: str = raw_data.status
    streak_count: Union[int, float] = raw_data.streak_count
    last_snap_date_dt: str = convert_to_datetime(raw_data.last_snap_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id_1": user_id_1,
        "user_id_2": user_id_2,
        "streak_count": streak_count,
        "created_at_dt": created_at_dt,
        "last_snap_date_dt": last_snap_date_dt,
    }
    new_friendships = models.Friendships(**record_to_be_added)
    db.add(new_friendships)
    db.commit()
    db.refresh(new_friendships)
    friendships_inserted_record = new_friendships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_inserted_record": friendships_inserted_record},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def put_friendships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFriendshipsId,
):
    id: str = raw_data.id
    user_id_1: Union[int, float] = raw_data.user_id_1
    user_id_2: Union[int, float] = raw_data.user_id_2
    status: str = raw_data.status
    streak_count: Union[int, float] = raw_data.streak_count
    last_snap_date_dt: str = convert_to_datetime(raw_data.last_snap_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.id == id))
    friendships_edited_record = query.first()

    if friendships_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id_1": user_id_1,
            "user_id_2": user_id_2,
            "streak_count": streak_count,
            "created_at_dt": created_at_dt,
            "last_snap_date_dt": last_snap_date_dt,
        }.items():
            setattr(friendships_edited_record, key, value)

        db.commit()

        db.refresh(friendships_edited_record)

        friendships_edited_record = (
            friendships_edited_record.to_dict()
            if hasattr(friendships_edited_record, "to_dict")
            else vars(friendships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_edited_record": friendships_edited_record},
    }
    return res


async def put_stories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    caption: str = raw_data.caption
    filter_applied: str = raw_data.filter_applied
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))
    stories_edited_record = query.first()

    if stories_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "user_id": user_id,
            "media_url": media_url,
            "media_type": media_type,
            "view_count": view_count,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "filter_applied": filter_applied,
        }.items():
            setattr(stories_edited_record, key, value)

        db.commit()

        db.refresh(stories_edited_record)

        stories_edited_record = (
            stories_edited_record.to_dict()
            if hasattr(stories_edited_record, "to_dict")
            else vars(stories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_edited_record": stories_edited_record},
    }
    return res


async def delete_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stories_deleted = record_to_delete.to_dict()
    else:
        stories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_deleted": stories_deleted},
    }
    return res


async def get_memories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memories)
    query = query.filter(and_(models.Memories.id == id))

    memories_one = query.first()

    memories_one = (
        (
            memories_one.to_dict()
            if hasattr(memories_one, "to_dict")
            else vars(memories_one)
        )
        if memories_one
        else memories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memories_one": memories_one},
    }
    return res


async def post_memories(
    request: Request,
    db: Session,
    raw_data: schemas.PostMemories,
):
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    caption: str = raw_data.caption
    captured_at_dt: str = convert_to_datetime(raw_data.captured_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "user_id": user_id,
        "media_url": media_url,
        "media_type": media_type,
        "created_at_dt": created_at_dt,
        "captured_at_dt": captured_at_dt,
    }
    new_memories = models.Memories(**record_to_be_added)
    db.add(new_memories)
    db.commit()
    db.refresh(new_memories)
    memories_inserted_record = new_memories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memories_inserted_record": memories_inserted_record},
    }
    return res


async def put_memories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMemoriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    caption: str = raw_data.caption
    captured_at_dt: str = convert_to_datetime(raw_data.captured_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Memories)
    query = query.filter(and_(models.Memories.id == id))
    memories_edited_record = query.first()

    if memories_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "user_id": user_id,
            "media_url": media_url,
            "media_type": media_type,
            "created_at_dt": created_at_dt,
            "captured_at_dt": captured_at_dt,
        }.items():
            setattr(memories_edited_record, key, value)

        db.commit()

        db.refresh(memories_edited_record)

        memories_edited_record = (
            memories_edited_record.to_dict()
            if hasattr(memories_edited_record, "to_dict")
            else vars(memories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memories_edited_record": memories_edited_record},
    }
    return res


async def delete_memories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memories)
    query = query.filter(and_(models.Memories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        memories_deleted = record_to_delete.to_dict()
    else:
        memories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memories_deleted": memories_deleted},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    content: str = raw_data.content
    message_type: str = raw_data.message_type
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "sender_id": sender_id,
        "is_deleted": is_deleted,
        "read_at_dt": read_at_dt,
        "sent_at_dt": sent_at_dt,
        "message_type": message_type,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    content: str = raw_data.content
    message_type: str = raw_data.message_type
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "sender_id": sender_id,
            "is_deleted": is_deleted,
            "read_at_dt": read_at_dt,
            "sent_at_dt": sent_at_dt,
            "message_type": message_type,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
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

    secret_key = """VsVtMhs3Yt_Nluae_z0nQj84k-fefqGAf4-UWWi6I04="""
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


async def get_snaps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snaps)
    query = query.filter(and_(models.Snaps.id == id))

    snaps_one = query.first()

    snaps_one = (
        (snaps_one.to_dict() if hasattr(snaps_one, "to_dict") else vars(snaps_one))
        if snaps_one
        else snaps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snaps_one": snaps_one},
    }
    return res


async def post_snaps(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnaps,
):
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    filter_applied: str = raw_data.filter_applied
    caption: str = raw_data.caption
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "media_url": media_url,
        "sender_id": sender_id,
        "is_deleted": is_deleted,
        "media_type": media_type,
        "sent_at_dt": sent_at_dt,
        "recipient_id": recipient_id,
        "viewed_at_dt": viewed_at_dt,
        "created_at_dt": created_at_dt,
        "filter_applied": filter_applied,
        "duration_seconds": duration_seconds,
    }
    new_snaps = models.Snaps(**record_to_be_added)
    db.add(new_snaps)
    db.commit()
    db.refresh(new_snaps)
    snaps_inserted_record = new_snaps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snaps_inserted_record": snaps_inserted_record},
    }
    return res


async def put_snaps_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapsId,
):
    id: str = raw_data.id
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    media_url: str = raw_data.media_url
    media_type: str = raw_data.media_type
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    filter_applied: str = raw_data.filter_applied
    caption: str = raw_data.caption
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Snaps)
    query = query.filter(and_(models.Snaps.id == id))
    snaps_edited_record = query.first()

    if snaps_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "media_url": media_url,
            "sender_id": sender_id,
            "is_deleted": is_deleted,
            "media_type": media_type,
            "sent_at_dt": sent_at_dt,
            "recipient_id": recipient_id,
            "viewed_at_dt": viewed_at_dt,
            "created_at_dt": created_at_dt,
            "filter_applied": filter_applied,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(snaps_edited_record, key, value)

        db.commit()

        db.refresh(snaps_edited_record)

        snaps_edited_record = (
            snaps_edited_record.to_dict()
            if hasattr(snaps_edited_record, "to_dict")
            else vars(snaps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snaps_edited_record": snaps_edited_record},
    }
    return res


async def delete_snaps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snaps)
    query = query.filter(and_(models.Snaps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snaps_deleted = record_to_delete.to_dict()
    else:
        snaps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snaps_deleted": snaps_deleted},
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


async def put_snap_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapEventsId,
):
    id: str = raw_data.id
    snap_id: Union[int, float] = raw_data.snap_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    event_type: str = raw_data.event_type
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    query = db.query(models.SnapEvents)
    query = query.filter(and_(models.SnapEvents.id == id))
    snap_events_edited_record = query.first()

    if snap_events_edited_record:
        for key, value in {
            "id": id,
            "snap_id": snap_id,
            "viewer_id": viewer_id,
            "event_type": event_type,
            "occurred_at_dt": occurred_at_dt,
        }.items():
            setattr(snap_events_edited_record, key, value)

        db.commit()

        db.refresh(snap_events_edited_record)

        snap_events_edited_record = (
            snap_events_edited_record.to_dict()
            if hasattr(snap_events_edited_record, "to_dict")
            else vars(snap_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_events_edited_record": snap_events_edited_record},
    }
    return res


async def delete_snap_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapEvents)
    query = query.filter(and_(models.SnapEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snap_events_deleted = record_to_delete.to_dict()
    else:
        snap_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_events_deleted": snap_events_deleted},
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

    secret_key = """VsVtMhs3Yt_Nluae_z0nQj84k-fefqGAf4-UWWi6I04="""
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


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    display_name: str = raw_data.display_name
    phone_number: str = raw_data.phone_number
    avatar_url: str = raw_data.avatar_url
    snap_score: Union[int, float] = raw_data.snap_score
    privacy_settings: str = raw_data.privacy_settings
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "snap_score": snap_score,
        "display_name": display_name,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "privacy_settings": privacy_settings,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    display_name: str = raw_data.display_name
    phone_number: str = raw_data.phone_number
    avatar_url: str = raw_data.avatar_url
    snap_score: Union[int, float] = raw_data.snap_score
    privacy_settings: str = raw_data.privacy_settings
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "snap_score": snap_score,
            "display_name": display_name,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "privacy_settings": privacy_settings,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def delete_friendships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        friendships_deleted = record_to_delete.to_dict()
    else:
        friendships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_deleted": friendships_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJjaGludWppaTE0OEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJmNTZiNjliMGI3YTA0ZTM3OTVjYzJjYWI3NWM2OTc2NyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJjaGludWppaSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4Mzg2NTMzOSwgImV4cGlyeV90aW1lIjogMTc4Mzg2NTMzOX2SlYfd-KfxrznzVp1xsNe3li8unsYkZ9mWVoxetEtn2nmfkOelrek5rdbFECFnd9MiLgYYPKEG2-463p1jhsAO",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e453213353084a19bdacf337f0599b15",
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
            """VsVtMhs3Yt_Nluae_z0nQj84k-fefqGAf4-UWWi6I04=""",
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

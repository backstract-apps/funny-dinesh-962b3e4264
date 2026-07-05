from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChatMessages(BaseModel):
    sender_id: int
    recipient_id: int
    content: str
    message_type: Optional[str]=None
    sent_at_dt: Any
    read_at_dt: Optional[Any]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    sender_id: int
    recipient_id: int
    content: str
    message_type: Optional[str]=None
    sent_at_dt: Any
    read_at_dt: Optional[Any]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Friendships(BaseModel):
    user_id_1: int
    user_id_2: int
    status: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_snap_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadFriendships(BaseModel):
    user_id_1: int
    user_id_2: int
    status: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_snap_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Memories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    caption: Optional[str]=None
    captured_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadMemories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    caption: Optional[str]=None
    captured_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SnapEvents(BaseModel):
    snap_id: int
    viewer_id: int
    event_type: str
    occurred_at_dt: Optional[Any]=None


class ReadSnapEvents(BaseModel):
    snap_id: int
    viewer_id: int
    event_type: str
    occurred_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Snaps(BaseModel):
    sender_id: int
    recipient_id: int
    media_url: str
    media_type: str
    duration_seconds: Optional[Union[int, float]]=None
    filter_applied: Optional[str]=None
    caption: Optional[str]=None
    sent_at_dt: Any
    viewed_at_dt: Optional[Any]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSnaps(BaseModel):
    sender_id: int
    recipient_id: int
    media_url: str
    media_type: str
    duration_seconds: Optional[Union[int, float]]=None
    filter_applied: Optional[str]=None
    caption: Optional[str]=None
    sent_at_dt: Any
    viewed_at_dt: Optional[Any]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Stories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    caption: Optional[str]=None
    filter_applied: Optional[str]=None
    expires_at_dt: Any
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStories(BaseModel):
    user_id: int
    media_url: str
    media_type: str
    caption: Optional[str]=None
    filter_applied: Optional[str]=None
    expires_at_dt: Any
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    username: str
    display_name: Optional[str]=None
    phone_number: Optional[str]=None
    avatar_url: Optional[str]=None
    snap_score: Optional[Union[int, float]]=None
    privacy_settings: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    username: str
    display_name: Optional[str]=None
    phone_number: Optional[str]=None
    avatar_url: Optional[str]=None
    snap_score: Optional[Union[int, float]]=None
    privacy_settings: Optional[str]=None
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




class PostStories(BaseModel):
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=10)
    caption: Optional[str]=None
    filter_applied: Optional[str]=None
    expires_at_dt: str = Field(..., max_length=100)
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapEvents(BaseModel):
    snap_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=20)
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFriendships(BaseModel):
    user_id_1: Union[int, float] = Field(...)
    user_id_2: Union[int, float] = Field(...)
    status: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_snap_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFriendshipsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id_1: Union[int, float] = Field(...)
    user_id_2: Union[int, float] = Field(...)
    status: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_snap_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=10)
    caption: Optional[str]=None
    filter_applied: Optional[str]=None
    expires_at_dt: str = Field(..., max_length=100)
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMemories(BaseModel):
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=10)
    caption: Optional[str]=None
    captured_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMemoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=10)
    caption: Optional[str]=None
    captured_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    sender_id: Union[int, float] = Field(...)
    recipient_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    message_type: Optional[str]=None
    sent_at_dt: str = Field(..., max_length=100)
    read_at_dt: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_id: Union[int, float] = Field(...)
    recipient_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    message_type: Optional[str]=None
    sent_at_dt: str = Field(..., max_length=100)
    read_at_dt: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnaps(BaseModel):
    sender_id: Union[int, float] = Field(...)
    recipient_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=10)
    duration_seconds: Optional[Union[int, float]]=None
    filter_applied: Optional[str]=None
    caption: Optional[str]=None
    sent_at_dt: str = Field(..., max_length=100)
    viewed_at_dt: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnapsId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_id: Union[int, float] = Field(...)
    recipient_id: Union[int, float] = Field(...)
    media_url: str = Field(..., max_length=100)
    media_type: str = Field(..., max_length=10)
    duration_seconds: Optional[Union[int, float]]=None
    filter_applied: Optional[str]=None
    caption: Optional[str]=None
    sent_at_dt: str = Field(..., max_length=100)
    viewed_at_dt: Optional[str]=None
    is_deleted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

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



class PutSnapEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    snap_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=20)
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    display_name: Optional[str]=None
    phone_number: Optional[str]=None
    avatar_url: Optional[str]=None
    snap_score: Optional[Union[int, float]]=None
    privacy_settings: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    display_name: Optional[str]=None
    phone_number: Optional[str]=None
    avatar_url: Optional[str]=None
    snap_score: Optional[Union[int, float]]=None
    privacy_settings: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_snap_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFriendshipsIdQueryParams(BaseModel):
    """Query parameter validation for get_friendships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMemoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_memories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMemoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_memories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapsIdQueryParams(BaseModel):
    """Query parameter validation for get_snaps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snaps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snap_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFriendshipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_friendships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

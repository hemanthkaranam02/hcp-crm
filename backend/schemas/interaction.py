from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str = "Meeting"
    interaction_date: datetime
    interaction_time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[Any]] = []
    samples_distributed: Optional[List[Any]] = []
    sentiment: Optional[str] = "neutral"
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    raw_chat_input: Optional[str] = None


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[datetime] = None
    interaction_time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[Any]] = None
    samples_distributed: Optional[List[Any]] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None


class InteractionResponse(BaseModel):
    id: int
    hcp_name: str
    interaction_type: str
    interaction_date: datetime
    interaction_time: Optional[str]
    attendees: Optional[str]
    topics_discussed: Optional[str]
    ai_summary: Optional[str]
    materials_shared: Optional[List[Any]]
    samples_distributed: Optional[List[Any]]
    sentiment: Optional[str]
    outcomes: Optional[str]
    follow_up_actions: Optional[str]
    ai_suggested_followups: Optional[List[Any]]
    raw_chat_input: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    message: str
    conversation_history: Optional[List[dict]] = []


class ChatResponse(BaseModel):
    reply: str
    interaction_data: Optional[dict] = None
    action_taken: Optional[str] = None
    conversation_history: List[dict] = []

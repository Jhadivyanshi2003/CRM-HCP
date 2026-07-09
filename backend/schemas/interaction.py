from pydantic import BaseModel
from datetime import date, time, datetime
from typing import Optional

class HCPInteractionBase(BaseModel):
    hcp_name: str
    interaction_type: str
    meeting_date: date
    meeting_time: time
    attendees: Optional[str] = None
    topics_discussed: str
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    observed_hcp_sentiment: str
    outcomes: str
    follow_up_actions: Optional[str] = None
    voice_notes: Optional[str] = None

class HCPInteractionCreate(HCPInteractionBase):
    pass

class HCPInteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    meeting_date: Optional[date] = None
    meeting_time: Optional[time] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    observed_hcp_sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    voice_notes: Optional[str] = None

class HCPInteractionResponse(HCPInteractionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

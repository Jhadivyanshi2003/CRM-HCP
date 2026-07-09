from sqlalchemy import Column, Integer, String, Date, Time, Text, DateTime, func
from backend.database.db import Base

class HCPInteraction(Base):
    __tablename__ = "hcp_interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String, index=True, nullable=False)
    interaction_type = Column(String, index=True, nullable=False)  # e.g., In-Person, Video Call, Email, Phone
    meeting_date = Column(Date, nullable=False)
    meeting_time = Column(Time, nullable=False)
    attendees = Column(Text, nullable=True)  # Comma-separated or JSON
    topics_discussed = Column(Text, nullable=False)
    materials_shared = Column(Text, nullable=True)
    samples_distributed = Column(Text, nullable=True)
    observed_hcp_sentiment = Column(String, nullable=False)  # Positive, Neutral, Negative
    outcomes = Column(Text, nullable=False)
    follow_up_actions = Column(Text, nullable=True)
    voice_notes = Column(Text, nullable=True)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

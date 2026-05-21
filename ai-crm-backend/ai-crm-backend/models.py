# models.py
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from database import Base

class HCPProfile(Base):
    __tablename__ = "hcp_profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(255))
    clinic_address = Column(Text)
    prescribing_habits = Column(Text) # Contextual notes for the AI model

class InteractionLog(Base):
    __tablename__ = "interaction_logs"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255), nullable=True)
    discussion_topic = Column(String(255), nullable=True)
    follow_up_action = Column(String(255), nullable=True)
    follow_up_date = Column(String(100), nullable=True) # Kept as string to seamlessly match the LLM's text output format
    compliance_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class LeadStatus(str, Enum):
    discovered = "discovered"
    researched = "researched"
    qualified = "qualified"
    rejected = "rejected"
    personalized = "personalized"
    validated = "validated"
    validation_failed = "validation_failed"
    sent = "sent"


class Lead(BaseModel):
    company_name: str
    source_url: Optional[str] = None
    goal: Optional[str] = None
    research_summary: Optional[str] = None
    tech_signals: list[str] = Field(default_factory=list)
    score: Optional[int] = None
    score_reasoning: Optional[str] = None
    email_draft: Optional[str] = None
    recipient_email: Optional[str] = None
    validated: Optional[bool] = None
    validation_notes: Optional[str] = None
    status: LeadStatus = LeadStatus.discovered


class DiscoverRequest(BaseModel):
    goal: str
    max_results: int = 10


class DiscoverResponse(BaseModel):
    leads: list[Lead]


class ResearchRequest(BaseModel):
    lead: Lead


class ResearchResponse(BaseModel):
    lead: Lead


class QualifyRequest(BaseModel):
    lead: Lead
    # No hardcoded default: fit criteria comes from the user's own goal, so this
    # tool works for any niche (fintech, logistics, education, ...), not just
    # AI consulting. If omitted, qualify_lead() derives it from lead.goal.
    fit_criteria: Optional[str] = None


class QualifyResponse(BaseModel):
    lead: Lead


class PersonalizeRequest(BaseModel):
    lead: Lead
    # Generic neutral fallback only — real usage should always pass the
    # actual sender's own offering (set per-run in the dashboard, or via the
    # n8n workflow's "Set Config" node). Not hardcoded to any one niche.
    sender_context: str = (
        "A professional reaching out about a business opportunity relevant "
        "to the recipient's specific situation."
    )


class PersonalizeResponse(BaseModel):
    lead: Lead


class SaveRequest(BaseModel):
    lead: Lead
    goal: str


class ValidateRequest(BaseModel):
    lead: Lead


class ValidateResponse(BaseModel):
    lead: Lead


class SendRequest(BaseModel):
    lead: Lead
    recipient_email: str


class SendResponse(BaseModel):
    lead: Lead
    sent: bool

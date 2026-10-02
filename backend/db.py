import os

from dotenv import load_dotenv
from supabase import Client, create_client

from models import Lead

load_dotenv()

_client: Client | None = None


def get_client() -> Client:
    global _client
    if _client is None:
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise RuntimeError("SUPABASE_URL / SUPABASE_KEY not set in .env")
        _client = create_client(url, key)
    return _client


def save_lead(lead: Lead, goal: str) -> dict:
    """Insert a lead into the `leads` table. Returns the inserted row."""
    client = get_client()
    row = {
        "goal": goal,
        "company_name": lead.company_name,
        "source_url": lead.source_url,
        "research_summary": lead.research_summary,
        "tech_signals": lead.tech_signals,
        "score": lead.score,
        "score_reasoning": lead.score_reasoning,
        "email_draft": lead.email_draft,
        "recipient_email": lead.recipient_email,
        "validated": lead.validated,
        "validation_notes": lead.validation_notes,
        "status": lead.status.value,
    }
    response = client.table("leads").insert(row).execute()
    return response.data[0] if response.data else {}


def list_leads(limit: int = 100) -> list[dict]:
    client = get_client()
    response = (
        client.table("leads")
        .select("*")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return response.data

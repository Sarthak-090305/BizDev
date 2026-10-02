from fastapi import FastAPI, HTTPException

from agents.discovery import discover_leads
from agents.personalization import personalize_lead
from agents.qualification import qualify_lead
from agents.research import research_lead
from agents.validation import validate_lead
from db import save_lead
from models import (
    DiscoverRequest,
    DiscoverResponse,
    PersonalizeRequest,
    PersonalizeResponse,
    QualifyRequest,
    QualifyResponse,
    ResearchRequest,
    ResearchResponse,
    SaveRequest,
    SendRequest,
    SendResponse,
    ValidateRequest,
    ValidateResponse,
)
from outreach import send_email

app = FastAPI(title="AI BizDev Agent")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/discover", response_model=DiscoverResponse)
def discover(req: DiscoverRequest):
    try:
        leads = discover_leads(req.goal, max_results=req.max_results)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return DiscoverResponse(leads=leads)


@app.post("/research", response_model=ResearchResponse)
def research(req: ResearchRequest):
    try:
        lead = research_lead(req.lead)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return ResearchResponse(lead=lead)


@app.post("/qualify", response_model=QualifyResponse)
def qualify(req: QualifyRequest):
    try:
        lead = qualify_lead(req.lead, req.fit_criteria)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return QualifyResponse(lead=lead)


@app.post("/personalize", response_model=PersonalizeResponse)
def personalize(req: PersonalizeRequest):
    try:
        lead = personalize_lead(req.lead, req.sender_context)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return PersonalizeResponse(lead=lead)


@app.post("/validate", response_model=ValidateResponse)
def validate(req: ValidateRequest):
    try:
        lead = validate_lead(req.lead)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return ValidateResponse(lead=lead)


@app.post("/send", response_model=SendResponse)
def send(req: SendRequest):
    try:
        sent = send_email(req.lead, req.recipient_email)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    req.lead.recipient_email = req.recipient_email
    req.lead.status = req.lead.status.__class__.sent
    return SendResponse(lead=req.lead, sent=sent)


@app.post("/save")
def save(req: SaveRequest):
    try:
        saved = save_lead(req.lead, req.goal)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return saved

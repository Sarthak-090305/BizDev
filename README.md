# AI Business Development Agent

A multi-agent AI system that automates B2B lead generation end to end. Give
it a plain-English goal — *"find AI startups in India that may need RAG or
agentic AI consulting"* — and it autonomously discovers candidate companies,
researches each one, scores their fit, drafts a personalized outreach email,
validates that email against the research before it goes anywhere near a
send button, and dispatches it via SMTP.

**Status: working prototype, verified end-to-end.** Every component here has
been run successfully, including a full n8n-orchestrated run with real email
sends. In that same run, the validation guardrail caught a real case — a
personalized draft that overreached beyond what its own qualification
reasoning supported — and blocked it before it was sent. See
[RESUME_BULLETS.md](RESUME_BULLETS.md) for exactly what's safe to claim and
why, and [ROADMAP.md](ROADMAP.md) for the specific run that proved it.

*(Add a screenshot of the dashboard here — run it locally per the instructions
below, screenshot it, and drop it in `docs/dashboard-screenshot.png`.)*

## How it works

```
User goal (text)
      │
      ▼
┌────────────────────────────── n8n workflow (orchestrator) ───────────────────────────┐
│  Manual Trigger → Set Config → Discover Leads → Split → Loop Over Leads:              │
│    Research → Qualify → (score>=50?) → Personalize → Validate → (valid?)              │
│        → Send Email + Save   /   Save (rejected or validation-failed)                │
└────┬────────┬────────┬────────┬────────┬────────┬─────────────────────────────────────┘
     ▼        ▼        ▼        ▼        ▼        ▼
 /discover /research /qualify /personalize /validate /send   (FastAPI endpoints)
     │        │        │        │            │        │
     ▼        ▼        ▼        ▼            ▼        ▼
 SerpAPI  Firecrawl  LLM Router LLM Router  LLM Router  Gmail SMTP
           +SerpAPI  (Gemini→Groq) (Gemini→Groq) (Gemini→Groq)
                                                              │
                                                              ▼
                                                        Supabase (CRM)
                                                              │
                                                              ▼
                                                    Streamlit Dashboard
```

Discovery, Research, Qualification, Personalization, and Validation are each a
**CrewAI agent** (role, goal, backstory, tools) run behind a FastAPI endpoint.
n8n drives the overall sequence and branching (qualify → personalize only if
the score clears the bar; validate → send only if the draft is grounded).
Outreach (the actual sending) is deliberately plain code, not a CrewAI agent —
see [ARCHITECTURE.md](ARCHITECTURE.md) for why, along with the full design
rationale for every other choice here.

## The 5 agents (+ 1 plain step)

| Agent | What it does | Tools |
|---|---|---|
| **Lead Discovery** | Goal → real companies matching it | SerpAPI |
| **Research** | Company → funding/tech/growth signals | Firecrawl, SerpAPI |
| **Qualification** | Scores fit 0-100 with grounded reasoning | LLM only |
| **Personalization** | Drafts a specific, non-generic outreach email | LLM only |
| **Validation** | Fact-checks the draft against the research; blocks unsupported claims | LLM only |
| *Outreach (not an agent)* | *Sends the validated email via SMTP* | *Gmail SMTP* |

Qualification is genuinely discriminating, not rubber-stamping — in testing
it correctly rejected AI infrastructure/platform companies (e.g. Sarvam AI,
TrueFoundry, Krutrim) as competitors rather than buyers of consulting, while
qualifying real product companies with a documented reasoning trail.

Validation is proven on both sides: it passes well-grounded drafts, and it
catches fabricated claims (`test_validation_negative.py` deliberately feeds it
a fake "$50M Series C" claim, and it correctly rejects it). It's also caught a
real case in production — see the Status note above.

## Tech stack

- **Agent framework:** CrewAI (Python)
- **Orchestration:** n8n (real workflow, not just described — see `n8n/`)
- **LLM:** Gemini (primary) with Groq fallback + retry — a genuine reliability
  pattern for free-tier rate limits, detailed in ARCHITECTURE.md
- **APIs:** SerpAPI (search), Firecrawl (scraping)
- **Email:** Gmail SMTP (App Password, not OAuth — see ARCHITECTURE.md)
- **Storage:** Supabase (Postgres)
- **Backend:** FastAPI
- **Dashboard:** Streamlit

## Repo layout

```
backend/
  agents/          CrewAI agent definitions (discovery, research, qualification, personalization, validation)
  tools/            CrewAI tools wrapping SerpAPI and Firecrawl
  llm_router.py     Gemini→Groq fallback router (+ a documented CrewAI bug workaround)
  outreach.py       Plain SMTP send function — not a CrewAI agent, see ARCHITECTURE.md
  models.py         Shared Pydantic schema used by every agent and endpoint
  main.py            FastAPI app exposing each agent as an endpoint
  db.py              Supabase client
dashboard/
  app.py             Streamlit dashboard — trigger runs, browse lead history + validation/send status
n8n/
  workflow.json       Raw n8n workflow export
  workflow.sdk.ts      n8n Workflow SDK source used to build it
  migration.sql          Initial leads table
  migration_002_validation_outreach.sql  Adds validation/outreach columns
```

## Running it locally

```bash
cd backend
python3.13 -m venv .venv   # CrewAI does not yet support Python 3.14
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env  # then fill in your own API keys (all free-tier — see SETUP.md)
```

Smoke test (confirms CrewAI + the LLM router actually work):
```bash
python smoke_test.py
```

Run the full pipeline without n8n or a server (fastest way to see it work):
```bash
python test_day2.py       # Discovery -> Research -> Qualification -> Personalization
python test_day5.py       # ...through Validation, no sending
python test_day6.py       # full pipeline including real SMTP sending
python test_validation_negative.py   # proves Validation catches a fabricated claim
```

Run the API:
```bash
uvicorn main:app --reload --port 8000
```

Run the dashboard (in a second terminal, same venv):
```bash
cd ../dashboard
streamlit run app.py
```

To run the actual n8n workflow, import `n8n/workflow.json` into an n8n
instance, expose the local backend (e.g. `ngrok http 8000`), and update the
`backend_url` value in the workflow's "Set Config" node to match.

## Important honesty note on sending

This prototype has no legitimate way to find a real prospect's actual email
address (Hunter.io is explicitly out of scope — see PROJECT_BRIEF.md). All
validated emails are sent to a single configured test recipient, not to
fabricated addresses at the real companies discovered. This is a deliberate
scope boundary, not an oversight.

## What's intentionally not built (yet)

This is a scoped prototype, not a production system — see
[PROJECT_BRIEF.md](PROJECT_BRIEF.md) for the full in/out list. Notably: no
follow-up automation (reply tracking/scheduling — considered and deliberately
skipped, see ROADMAP.md), no LinkedIn/Apify scraping. These are documented as
next steps, not gaps hidden from the design.

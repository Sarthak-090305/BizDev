# Architecture

## High-level flow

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

## Why this shape

**Python agents behind FastAPI, not agent logic inside n8n directly.** n8n is
good at orchestration (sequencing, retries, visual pipeline) but painful for
anything involving real reasoning/loops/structured LLM output. Each agent is a
small FastAPI service with a single clear responsibility — easy for me to build
fast, easy for you to explain in an interview ("here's the qualification agent,
here's its prompt, here's the JSON schema it returns").

**Each agent is implemented as a CrewAI `Agent` + `Task`, not a raw LLM call.**
This is a deliberate choice to make the "multi-agent framework" resume claim
genuine — CrewAI is explicitly listed in the JD's skills table, and it's built
on LangChain primitives, so that keyword is covered too. Concretely:
- `discovery.py`, `research.py`, `qualification.py`, `personalization.py` each
  define a CrewAI `Agent` (role, goal, backstory) and a `Task` (description,
  expected_output).
- Each agent runs as its own single-task `Crew`, invoked from inside its
  FastAPI endpoint (n8n drives the overall pipeline and branching between
  endpoints; CrewAI handles agent role/task structure and tool use within
  each step). 5 agents total: Discovery, Research, Qualification,
  Personalization, Validation. Outreach (sending) is deliberately NOT a
  CrewAI agent — see below.
- CrewAI's tool-calling interface wraps the SerpAPI/Firecrawl/LLM-router calls,
  so agents "use tools" in the framework's actual sense, not just function calls
  dressed up as agents.

This costs some extra setup time (CrewAI has its own agent/task/crew
vocabulary to learn) but it's a real framework, actually used, actually
explainable — not a keyword bolted on after the fact.

**n8n calls the agents over HTTP.** This is the real, legitimate n8n usage:
webhook/manual trigger → HTTP Request nodes → conditional branching on
qualification score → loop over leads. Built via n8n's MCP tools, so it's an
actual deployed workflow you can screenshot and discuss, not a claim.

**LLM router (Gemini → Groq fallback) is a shared module**, not duplicated per
agent. Both Qualification and Personalization agents call it. On Gemini
rate-limit/error, it retries once, then falls back to Groq. This is intentionally
simple — no need to over-engineer a full LLMOps stack for a prototype — but the
pattern (fallback, retry, provider abstraction) is the real thing the JD is
asking about under "cost, latency, quality trade-offs."

**Supabase as CRM**, one table (`leads`) tracking: goal_id, company_name,
research_summary, score, score_reasoning, email_draft, status, created_at.
Free tier, real Postgres, and demonstrates "structured data management" cleanly
in a demo.

**Streamlit dashboard**, not React. For a 3-4 day prototype, Streamlit reads
directly from Supabase and renders a table + email preview in ~50 lines. React
is already well-represented elsewhere on the resume (Revenue Intelligence
Platform, DB Copilot AI) — this project's differentiation is the agent/orchestration
story, not another frontend, so time goes there instead.

**Validation Agent (5th CrewAI agent) between Personalization and Outreach.**
Added once the core 4-agent system was working ahead of schedule, specifically
to target the JD's "Quality & governance" pillar (AI output validation,
guardrails, quality gates) — a gap the original 4 agents didn't cover at all.
It fact-checks every specific claim in a personalized email draft against the
Research agent's output and rejects the email if anything isn't grounded.
Proven on both sides: it passes genuinely well-grounded drafts, and it catches
fabricated claims (tested with a deliberately fake "$50M Series C" claim — see
`test_validation_negative.py`). It also caught a real case in production: a
lead scored 65 with the honest caveat "evidence doesn't indicate they need
RAG/agentic AI," Personalization overreached anyway, and Validation blocked it
before it reached Outreach.

**Multi-domain by design, not hardcoded to AI consulting.** Qualification's
fit criteria and Personalization's sender pitch were briefly hardcoded to a
fixed "AI-native companies" / "AI consulting" filter — a shortcut that would
have locked the whole tool to one niche, caught and fixed same-day (Aug 7).
Now:
- `Lead.goal` carries the original user goal through every pipeline stage.
- `qualification._resolve_fit_criteria()`: if no explicit `fit_criteria` is
  passed, it derives one from `lead.goal` — "does this company genuinely
  match this goal" — so scoring works for any domain (fintech, logistics,
  education, AI consulting, anything) without code changes.
- `sender_context` ("what do you offer") is a required-in-spirit input,
  exposed as an editable dashboard field and an n8n Set Config value, with
  only a generic neutral fallback as default — never a specific business
  baked in.
- This is why Discovery tags `goal` onto every `Lead` it creates: it's the
  one piece of context every later stage needs and none of them should have
  to be told separately.

**Bounded retry-until-N-qualified, Python-side only (for now).**
`run_pipeline()` treats `max_results` as "how many *qualified* leads to find,"
not "how many to discover." It re-runs Discovery (excluding already-seen
companies) up to `max_discovery_rounds` (default 3) times, over-fetching each
round since not every candidate will qualify, and stops early if a round
returns nothing new. **The n8n-orchestrated workflow does not have this yet**
— it still discovers exactly N once. Rebuilding that loop inside n8n's visual
builder (conditional re-triggering of Discover+Split+Loop) is real, separate
work not done as of Aug 7 — don't claim n8n has this behavior in an interview
until it's actually built and verified there too.

**Outreach is plain code, deliberately NOT a CrewAI agent.** Sending an
already-drafted, already-validated email via SMTP is a fully deterministic
action — there's no reasoning left to do. Wrapping it in CrewAI just to pad
the agent count would be exactly the kind of dishonest framework-stuffing this
project has avoided throughout (see PROJECT_BRIEF.md's honesty constraint).
It uses Gmail SMTP with an App Password, not the Gmail API/OAuth — simpler,
free, and just as real. **Important limitation:** this prototype has no way to
find a real prospect's actual email address (Hunter.io is explicitly out of
scope), so every validated send goes to one configured test recipient, not a
fabricated "real" company email. This is a deliberate honesty boundary, not an
oversight — see RESUME_BULLETS.md for the exact language to use about it.

## Data contract between agents (kept in one shared schema file)

```
Lead = {
  company_name: str
  source_url: str
  goal: str | None            # carries the original goal through every stage
  research_summary: str | None
  tech_signals: list[str]
  score: int | None          # 0-100
  score_reasoning: str | None
  email_draft: str | None
  recipient_email: str | None
  validated: bool | None
  validation_notes: str | None
  status: "discovered" | "researched" | "qualified" | "rejected"
        | "personalized" | "validated" | "validation_failed" | "sent"
}
```

Every agent reads and writes this shape. Keeping it in one `models.py` shared by
all FastAPI services (not re-declared per service) avoids drift.

## Directory layout (planned)

```
multi-agent/
  PROJECT_BRIEF.md
  ARCHITECTURE.md
  ROADMAP.md
  RESUME_BULLETS.md
  SETUP.md
  backend/
    agents/
      discovery.py         # CrewAI Agent + Task
      research.py           # CrewAI Agent + Task
      qualification.py      # CrewAI Agent + Task
      personalization.py    # CrewAI Agent + Task
      validation.py          # CrewAI Agent + Task (guardrails)
      crew.py                 # wires all agents + outreach into one pipeline run
    tools/
      search_tool.py         # SerpAPI wrapped as a CrewAI tool
      scrape_tool.py          # Firecrawl wrapped as a CrewAI tool
    llm_router.py
    outreach.py            # plain SMTP send — NOT a CrewAI agent (see above)
    models.py
    db.py                # Supabase client
    main.py               # FastAPI app, mounts agent routers
    requirements.txt
  n8n/
    workflow.json          # exported workflow for reference/version control
    workflow.sdk.ts          # n8n Workflow SDK source used to build it
    migration.sql             # initial leads table
    migration_002_validation_outreach.sql  # adds validation/outreach columns
  dashboard/
    app.py                 # Streamlit
  README.md                 # public-facing, portfolio-ready
```

# Resume Bullets — kept in sync with what's actually built

Rule: nothing here is added until the corresponding piece is built and has been
run successfully at least once. Update this file as each roadmap item lands,
not before.

## Draft bullets (fill in / confirm as we go)

**AI Business Development Agent**
- Designed and built a domain-agnostic, 5-agent autonomous pipeline
  (Discovery, Research, Qualification, Personalization, Validation) for B2B
  lead generation using **CrewAI**, orchestrated via a real **n8n** workflow
  calling FastAPI microservices. Fit criteria and outreach pitch are derived
  from user input per run, not hardcoded to one industry — verified by
  running the same system against unrelated goals (AI startups, fintech
  fraud-detection companies, logistics firms) and confirming qualification
  reasoning correctly adapts to each.
- Implemented bounded retry logic in the discovery loop: the pipeline keeps
  searching for new candidates (deduped against prior rounds) until it finds
  the requested number of qualified leads or hits a round cap — avoids both
  infinite loops and under-delivering when most candidates don't qualify.
- Implemented an LLM provider router with fallback and retry logic (Gemini →
  Groq) to handle rate limits and provider failures, addressing cost/latency/
  reliability trade-offs in production LLM usage.
- Built structured LLM-based lead scoring (0-100, JSON output) and
  context-grounded email personalization using real-time research data from
  SerpAPI and Firecrawl, exposed as CrewAI tools.
- Built a CrewAI-based validation/guardrails agent that fact-checks each
  generated email against its source research before send, blocking
  unsupported claims — implements AI output validation and quality gates.
- Automated email dispatch via SMTP for validated leads, with results tracked
  end-to-end in Supabase (Postgres) alongside scores, reasoning, and
  validation status.
- Built a Streamlit dashboard for triggering pipeline runs and reviewing lead
  history, scores, validation outcomes, and outreach drafts.

**Key skills line to add:** CrewAI, LangChain, Multi-Agent Systems, n8n,
Agentic Workflows, LLM Orchestration, AI Guardrails/Validation, Streamlit

**Status: verified end-to-end, not just built.** A full run was executed
through the actual n8n workflow (not just the underlying Python scripts),
including real email sends, confirmed via Supabase rows and inbox delivery.
In that same run, the validation guardrail caught a real case — Qualification
scored a lead 65 with the explicit caveat "evidence does not indicate they
need RAG/agentic AI," Personalization then overreached and implied they did,
and Validation blocked the send before it went out. This is a genuine example
to describe in an interview, not a staged one.

## Interview talk-track notes (things you should be able to explain live)
- Why n8n calls Python services instead of doing agent logic natively in n8n
  (see ARCHITECTURE.md "Why this shape")
- Why Gemini+Groq fallback instead of just picking one (free-tier rate limits
  are real; this is a genuine reliability pattern, not a workaround dressed up)
- Why email sending was deliberately left out of v1 (scope discipline — see
  PROJECT_BRIEF.md's OUT list) and what Phase 2 would add
- Be ready to show: the n8n workflow screenshot/export, a Supabase table with
  real rows, and a live or recorded run

## Things NOT to claim
- Do not claim the n8n-orchestrated workflow has retry-until-N-qualified
  behavior — only the Python `run_pipeline()` (dashboard, direct testing)
  has this as of Aug 7. n8n still discovers exactly N once. If asked in an
  interview whether the whole system does this, say "the core pipeline logic
  does; extending it into the n8n workflow's visual loop is the next step,"
  not "yes" unqualified.
- Do not say "production-grade" — say "prototype" or "working prototype"
- Do not claim follow-up automation or LinkedIn/Apify scraping — deliberately
  out of scope (see PROJECT_BRIEF.md's OUT list and ROADMAP.md's Aug 7 scope
  decision), not a "ran out of time" gap
- Do not claim **LangGraph** or **AutoGen** — not used in this build. Only
  CrewAI (and LangChain, since CrewAI is built on it) are fair game
- Do not claim "Gmail API integration" for the outreach step — it uses SMTP
  with an App Password, not the Gmail API/OAuth. Say "automated email
  dispatch via SMTP" instead; it's accurate and still counts as automation
- Do not claim the system emails real discovered prospects — there's no
  legitimate way to find their actual contact emails in this prototype
  (Hunter.io out of scope). All sends go to one configured test recipient.
  Say "automated dispatch to a configured recipient," not "emails prospects"

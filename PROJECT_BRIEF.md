# AI BizDev Agent — Project Brief

## What this is
A **general-purpose, multi-domain** multi-agent AI system that automates B2B
lead generation end to end. Given a plain-English goal in *any* niche —
"find AI startups in India that need RAG consulting", "find fintech startups
that need fraud detection APIs", "find logistics companies expanding into
new markets" — it discovers candidate companies, researches them, scores
their fit **against that specific goal** (not a fixed industry filter),
drafts a personalized outreach email pitching whatever the user's own
business offers, validates the email against the research, and sends it.

**Important correction (Aug 7):** the fit-scoring and email-personalization
logic was briefly hardcoded to a single "AI-native companies" filter and an
"AI consulting" sender pitch, which would have locked the tool to one niche —
that was a shortcut I (the assistant) took, not an intentional scope
decision, and it was caught and fixed the same day. See ARCHITECTURE.md's
"Multi-domain by design" section for how fit criteria and sender context are
now derived from user input instead of hardcoded. The demo/resume framing
(an AI consultant using this for their own outreach) still uses AI-consulting
as the *example* goal and sender context, but the underlying system does not
assume that domain.

This is a **prototype**, not a production system. Scope is deliberately trimmed to
fit a 3-4 day build window (deadline: registering for Cognizant Ace Team program on
Aug 10, 2026). Extra features (real email sending, follow-up scheduling, more
agents) are documented as "Phase 2" and can be added after the deadline without
resume risk — the resume claim only covers what's actually built.

## Why this project (the resume gap it fills)
Target JD: **Cognizant Ace Frontier Engineer** (Ace Team program). Current resume
is strong on RAG/LLM/full-stack but has **zero** coverage of:
- Multi-agent systems / agentic workflows
- LangGraph / CrewAI / AutoGen
- n8n workflow orchestration
- AI validation, guardrails, reliability controls (the JD's "AI Evaluation & Ops" column)

This project directly targets those four gaps. Since resume screening is largely
keyword-driven, the framework choice matters even before any interview happens —
so agents are built with **CrewAI** (not just raw LLM calls) specifically so
"CrewAI" and "LangChain" (which CrewAI is built on) are honestly on the resume,
alongside "multi-agent" and "n8n". Every design decision is still chosen to be
genuinely defensible if asked about in an interview, not just keyword-stuffed.

## Scope: what's IN for the prototype
1. **Lead Discovery Agent** — takes a natural-language goal, searches via SerpAPI,
   returns a list of candidate companies.
2. **Research Agent** — for each candidate, pulls company info (via Firecrawl on
   the company site + search snippets) — funding stage signals, tech stack hints,
   recent news.
3. **Qualification Agent** — LLM scores each lead 0-100 against fit criteria
   **derived from the user's own goal** (not a fixed filter — see the
   correction note above), structured JSON output.
4. **Personalization Agent** — LLM drafts a personalized outreach email per
   qualified lead, pitching the user's own offering (`sender_context`,
   user-provided) and referencing real research context (not a generic
   template).
5. **Orchestration** — a real n8n workflow (built via n8n MCP tools) calls each
   agent's FastAPI endpoint in sequence and passes structured data between them.
   Each endpoint internally runs a **CrewAI** agent (role, goal, tools) for that
   pipeline stage — n8n drives the overall pipeline, CrewAI structures the
   agent's reasoning and tool use within each step.
6. **LLM reliability layer** — Gemini (primary) with Groq (fallback) router with
   retry logic, since both free tiers have real limits. This doubles as the
   "AI Evaluation & Ops" resume point.
7. **CRM storage** — Supabase Postgres table storing leads, scores, drafted
   emails, and pipeline run history.
8. **Minimal dashboard** — shows pipeline runs, lead list with scores, and
   generated email drafts (Streamlit, fastest option).
9. **Guardrails/Validation Agent** *(added Aug 7, once ahead of schedule)* — a
   CrewAI agent that checks each personalized email draft for claims not
   actually grounded in the research before it's sent. Directly targets the
   JD's "Quality & governance" pillar (AI output validation, guardrails),
   which the original 4 agents didn't cover.
10. **Outreach (real sending)** *(added Aug 7)* — sends the validated email via
    Gmail SMTP (App Password, not OAuth — simpler, still real, zero cost).
    Deliberately implemented as a plain function, not a CrewAI agent: sending
    an already-drafted email is a deterministic action with no reasoning
    involved, and wrapping it in a framework just for a resume keyword would
    be exactly the kind of padding this project has avoided throughout.
11. **Bounded retry-until-N-qualified** *(added Aug 7)* — `run_pipeline()`
    (used by the dashboard and direct testing) keeps discovering new
    candidates, deduped against what it's already seen, until it finds the
    requested number of qualified leads or hits a round cap (default 3
    rounds). **Known gap:** the n8n-orchestrated workflow does NOT yet have
    this — it still discovers exactly N once and processes each. Replicating
    a bounded retry loop in n8n's visual builder is real additional work, not
    done as of Aug 7. Do not claim n8n has this behavior until it's built and
    verified there too.

## Scope: what's OUT for the prototype (Phase 2 / "not yet built")
- Follow-up agent / reply tracking / cron scheduling — considered and
  deliberately skipped (see ROADMAP.md's Aug 7 scope decision): needs a
  scheduler watching for replies over days, hard to meaningfully test/demo in
  this window, resume value doesn't justify the risk.
- Apify / LinkedIn scraping (paid, and legally grey — explicitly avoided per the
  original blueprint's own recommendation)
- Hunter.io email-finding
- Multi-tenant / auth / production deployment

## Honesty constraint (non-negotiable)
Resume bullets and interview talk-tracks only describe what was actually built
and run. If asked to demo, the running system must reproduce what's claimed.
See [RESUME_BULLETS.md](RESUME_BULLETS.md) for the exact language to use.

## Key documents
- [ARCHITECTURE.md](ARCHITECTURE.md) — system design, data flow, tech choices and why
- [ROADMAP.md](ROADMAP.md) — day-by-day build plan for the 3-4 day window
- [RESUME_BULLETS.md](RESUME_BULLETS.md) — exact resume language, kept in sync with what's built
- [SETUP.md](SETUP.md) — accounts/API keys needed, all free-tier

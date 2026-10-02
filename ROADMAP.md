# Build Roadmap — Aug 6 → Aug 10, 2026

Registration deadline: **Aug 10**. Plan targets being demo-ready by end of Aug 9,
leaving Aug 10 morning as buffer for registration + resume polish, not more coding.

## Day 0 — Aug 6 (today, remaining time)
- [x] Read blueprint, resume, JD; scope decisions locked
- [x] Planning docs created (this set of files)
- [x] Accounts/API keys signed up (see SETUP.md)
- [x] Repo skeleton created, FastAPI app boots with a health check
- [x] `models.py` shared schema written
- [x] CrewAI installed, one throwaway "hello world" agent run successfully
      (found + worked around a real CrewAI 1.15.x bug: `cache_breakpoint` sent
      to non-Anthropic providers — see llm_router.py comment)

**Goal by end of today:** empty-but-running skeleton, all keys in `.env`, CrewAI
proven to work locally, nothing blocking tomorrow's agent work. **DONE.**

## Day 1 — Aug 7: Agents 1-2 (Discovery, Research)
- [x] `llm_router.py` — Gemini primary, Groq fallback, retry logic
- [x] `tools/search_tool.py` — SerpAPI wrapped as a CrewAI tool
- [x] `tools/scrape_tool.py` — Firecrawl wrapped as a CrewAI tool
- [x] Lead Discovery agent (CrewAI Agent+Task): goal → search tool → list of
      candidate companies
- [x] Research agent (CrewAI Agent+Task): company → scrape tool + search →
      summary
- [x] Manual test: run both agents end-to-end on 3-5 real companies via a script
      (no n8n yet — prove the Python + CrewAI works first)

**Goal by end of day:** discovery + research produce real, sane data for a real
input goal via actual CrewAI agents, saved to console/JSON for inspection.
**DONE** — see `backend/test_day1.py`, ran clean with 0 LLM fallbacks on
`gemini-3.5-flash-lite`, 5 real Indian AI startups discovered and researched
with genuine funding/tech data. Known minor gap: Firecrawl 403s on a couple of
listing-page URLs (LinkedIn/Tracxn) rather than the company's own domain —
agent degrades gracefully by using search instead. Not a blocker; could be
improved later by having Discovery resolve each lead's actual company domain.

## Day 2 — Aug 8: Agents 3-4 (Qualification, Personalization) + Supabase
- [x] Supabase project created, `leads` table migration run
- [x] Qualification agent (CrewAI): structured JSON scoring against fit criteria
- [x] Personalization agent (CrewAI): drafts email referencing real research context
- [x] `crew.py` — wires all 4 agents into a sequential pipeline (plain Python
      function, not a single CrewAI Crew object — see crew.py docstring for why)
- [x] Full 4-agent pipeline runs end-to-end as a plain Python script, writes to Supabase

**Goal by end of day:** the entire agent pipeline works without n8n. **DONE** —
see `backend/test_day2.py`. Qualification correctly rejected 3 AI-infra/platform
companies (Sarvam AI, TrueFoundry, Krutrim) as competitors-not-buyers, and
qualified 2 real product companies (Gan.ai, Gnani.ai) with grounded reasoning.
Personalized emails cite real funding/product facts, no fabrication observed.
All 5 rows confirmed written to Supabase with real IDs.

## Day 3 — Aug 9: n8n orchestration + Dashboard + Polish
- [x] Wrap the 4 agents as FastAPI endpoints (`/discover /research /qualify /personalize /save`)
- [x] Build real n8n workflow via MCP tools calling those endpoints in sequence,
      with a conditional branch on qualification score
- [x] Streamlit dashboard: pipeline run history, lead table, email draft viewer
- [x] Run a full pipeline run via n8n on a realistic goal — succeeded
- [x] Export n8n workflow JSON into the repo for version control/proof

**n8n orchestration: DONE, run end-to-end successfully.** Workflow ID
`ZjTDte10wfhpQasV` ("AI BizDev Agent"), 12 nodes: Manual Trigger -> Set Config
-> Discover Leads -> Split Leads -> Loop Over Leads (batchSize 1) -> Research
-> Qualify -> IF(status=="qualified") -> Personalize+Save / Save -> loop back.
Execution 15 completed in ~2 min, all 5 leads landed in Supabase with real
timestamps confirming the n8n-driven run (not just the Python scripts).

**Important operational finding:** n8n is remote/cloud-hosted, not on this Mac
(confirmed via ngrok inspector — requests arrived with an external source IP
through the public tunnel, not from localhost). This means:
- The backend must stay reachable via the ngrok tunnel (`ngrok http 8000`)
  for n8n to call it at all — both the FastAPI server and the tunnel need to
  be running whenever the workflow executes.
- ngrok free-tier URLs change if the tunnel restarts. If that happens before a
  demo, update the `backend_url` value in the workflow's "Set Config" node to
  the new URL (2-minute fix, one field).
- No ngrok API key available to check for a reserved static domain — worth
  getting one before demo day to remove this risk entirely, otherwise just
  keep the Mac/backend/tunnel running through Aug 9-10.

Dashboard built at `dashboard/app.py` (Streamlit) — has a form to trigger a new
pipeline run directly (calls the same `agents/crew.py` used by the backend, no
n8n needed for this path) plus a Lead History table + detail view reading live
from Supabase. Verified in-browser: table renders real rows from the n8n run
(Leena AI, Atomicwork, etc. with correct scores), detail view shows full
research/reasoning/email for a selected lead. `n8n/workflow.json` (raw export)
and `n8n/workflow.sdk.ts` (source used to build it) both committed.

**Goal by end of day:** a demoable system — run a goal, watch n8n orchestrate the
agents, see leads land in the dashboard with scores and drafted emails. **DONE —
Day 3 complete, ahead of schedule.**

## Day 4 — Aug 7 (moved up — ahead of schedule)
- [x] Write portfolio README (architecture diagram, tech stack, how to run)
- [x] Finalize resume bullets (see RESUME_BULLETS.md) — only claim what's demoed
- [x] Push to GitHub
- [ ] Record a 2-3 min screen capture as backup proof (optional but strong)
- [ ] Register for Ace Team program (deadline: Aug 10)

Finished a full day ahead of the original plan.

## Scope decision (Aug 7): what's next, and why

Considered going for the full 7-agent blueprint (adding Outreach + Follow-up).
Decided against Follow-up: it needs a scheduler watching for email replies
over days, which is hard to meaningfully build/test/demo in this window, and
its resume value doesn't justify that risk. Instead:

- **Outreach agent** (real Gmail sending) — free (SMTP + Gmail App Password,
  no OAuth needed), completes the "sends personalized emails" claim honestly.
  Implemented as a plain function/endpoint, NOT a CrewAI agent — sending an
  already-drafted email is a deterministic action with no reasoning involved,
  and forcing a framework onto it just for a resume keyword would be exactly
  the kind of dishonest padding we've been avoiding throughout this build.
- **Guardrails/Validation agent** (new, CrewAI) — checks personalized email
  drafts for hallucinated claims against the research before sending/saving.
  This directly targets the JD's "Quality & governance" pillar ("Validate
  AI-generated outputs... implement guardrails... integrate AI validation,
  testing, and quality gates"), which the original 4 agents don't cover at
  all. Chosen over Follow-up specifically because it's a JD-named gap, low
  implementation risk (pure LLM reasoning, no external scheduling/state), and
  fast to test.

**Timeline:** since the Aug 10 registration deadline is just resume
submission — technical assessment and interview rounds happen over the
following week(s), giving real time to fix anything that breaks — there's no
need to hold back a buffer day. Building through all of Aug 8-9, with Aug 10
for whatever's left plus registration itself.

## Day 5 — Aug 8: Guardrails/Validation agent + Gmail setup
- [x] `agents/validation.py` — CrewAI agent: given research_summary + tech_signals
      + email_draft, checks whether claims in the email are actually grounded
      in the research. Returns valid (bool) + notes.
- [x] Add `validated` / `validation_notes` / `recipient_email` fields to
      `models.py` Lead and the Supabase `leads` table (migration_002)
- [x] `/validate` FastAPI endpoint
- [ ] User sets up a Gmail App Password (SMTP) — waiting on this
- [x] Wire validation into `agents/crew.py` pipeline: personalize → validate →
      (only send if valid)

**DONE (validation part)** — see `backend/test_day5.py`. All 3 test leads
validated true with specific, genuine grounding reasoning (cites exact facts
checked, e.g. "$4.2M Pre-Series A round, Peak XV, NeoGPT... fully supported"),
not generic pass-through.

**Negative case also confirmed** — `backend/test_validation_negative.py` feeds
a lead with a deliberately fabricated "$50M Series C" claim against research
that explicitly says no funding was found. Validator correctly returned
`valid=False` with reasoning that named the exact fabricated claim. Both
positive and negative guardrail behavior are now provably real — safe to
describe as "catches hallucinated claims" in an interview, not just "checks
things."

**Important scope note:** no way to find real prospects' actual emails
without Hunter.io (excluded). All validated/sent emails go to a single
test/dummy recipient the user controls, not fabricated real addresses.
Resume language: "automated email dispatch via SMTP to a configured
recipient" — not "sends outreach to discovered companies," which would be
inaccurate.

## Day 6 — Aug 9 (started early, Aug 7): Outreach (real sending) + n8n update + polish
- [x] Plain SMTP send function (not a CrewAI agent — see rationale above)
- [x] `/send` FastAPI endpoint
- [x] SMTP smoke test (`test_send_smoke.py`) — confirmed real send via Gmail
      App Password auth, accepted by server
- [x] Full pipeline test with real sending (`test_day6.py`) — 2/3 leads
      validated + actually sent to test inbox, 1 correctly rejected by
      Qualification, all saved to Supabase with accurate status
- [x] Update n8n workflow: Personalize → Validate → IF(valid) → Send + Save /
      else → Save with a rejected-by-validation status
- [x] Update dashboard to show validation status and sent/not-sent state
- [x] Full pipeline test via n8n with real sending to a test inbox
- [ ] Update RESUME_BULLETS.md, ARCHITECTURE.md, README.md to reflect the
      6-piece system (only after each piece is actually run successfully)

**DONE — n8n execution 20 succeeded end-to-end with real sending.** Hit two
real bugs building this: (1) n8n's IF node boolean operator mishandled an
empty rightValue and crashed — fixed by switching to string comparison
(`String($json.lead.validated) == 'true'`), matching the pattern already
proven in the "Is Qualified?" node; (2) a couple of transient "socket hang
up" errors on the ngrok tunnel during long-running executions (backend logs
confirmed these weren't backend crashes — requests succeeded server-side,
the tunnel just dropped mid-flight) — resolved by retrying, no code fix
needed, but worth knowing this can happen on a live demo and a retry is the
right move.

**Real guardrail catch in production (not just the synthetic test):** of 5
leads in execution 20 — 3 sent (OnFinance AI, Atomicwork, RevRag.AI), 1
rejected at Qualification (Sarvam — correctly identified as AI infra, not a
buyer), 1 blocked at Validation (Meritto — Qualification honestly scored 65
with the caveat "evidence does not explicitly indicate they need RAG/agentic
AI," but Personalization then overreached and wrote a subject line implying
they did; Validation caught that exact overreach before it was sent). This is
strong, concrete interview material — a real example of the validation step
doing its job, not a contrived scenario.

Interesting/honest note: re-running the pipeline on the same goal, UnifyApps
scored 95 (qualified) on one run and 25 (rejected) on another — LLM-based
scoring has real run-to-run variance depending on what the Research agent
happens to surface. Worth mentioning if asked about reliability/consistency
in an interview — it's a genuine characteristic of this architecture, not
a bug, and matches the JD's own framing of "AI Evaluation & Ops" as an open
problem, not a solved one.

## Day 6.5 — Aug 7: Speed fix + multi-domain fix (user-reported issues)

User tried the dashboard for real and hit two real problems — both fixed and
verified same day:

**1. Runaway agent loops (40+ min, didn't finish one lead).** CrewAI's
`Agent` defaults to `max_iter=25` with no time cap, and Discovery kept
re-searching to verify each company individually instead of finalizing.
Fixed: added `max_iter` (3-4) and `max_execution_time` (60-90s) to every
agent, tightened Discovery/Research prompts to specify an exact tool-call
budget, trimmed SerpAPI's response size. **Result: 33s for Discovery alone,
41s for a full 3-lead pipeline** (was 40+ min, incomplete). Also disabled
CrewAI's interactive "view traces?" terminal prompt (`tracing=False` on every
Crew) — harmless in the dashboard (no TTY) but was making direct terminal
testing annoying.

**2. Fit criteria was hardcoded to "AI-native companies," locking the tool to
one niche.** This was a shortcut taken while building fast, not an
intentional scope decision — caught when the user tested a fintech/logistics
goal and most leads got rejected. It wasn't a search bug: Qualification was
correctly rejecting real logistics companies against an AI-consulting filter
that had nothing to do with the user's actual goal. Fixed: `Lead` now carries
`goal`; Qualification derives fit criteria from the lead's own goal when none
is explicitly given (see `qualification._resolve_fit_criteria`); Personalization's
`sender_context` (what the user offers) is now a configurable input, not a
fixed string. Updated PROJECT_BRIEF.md and ARCHITECTURE.md to record this
correction explicitly rather than silently changing the story — see
PROJECT_BRIEF.md's "Important correction (Aug 7)" note.

**3. Added bounded retry-until-N-qualified** to `run_pipeline()` (dashboard +
direct testing path): keeps discovering new candidates (deduped, up to 3
rounds) until the target number of qualified leads is hit or it runs out of
new companies. **Known gap:** the n8n-orchestrated workflow does NOT have
this yet — it still discovers exactly N once. Not claimed as working in n8n
until it's actually built and verified there.

**Verified end-to-end after all three fixes:** a logistics-domain goal
("expanding into new markets") correctly qualified real logistics companies
(Echo Global Logistics, UPS Supply Chain, scores 85-90) with reasoning tied
to that goal, in 83s for 3 leads, stopping exactly when the target qualified
count was hit — including one lead that got past Qualification but was
correctly caught by Validation, proving the guardrail generalizes across
domains too, not just the AI-consulting example.

## Day 7 — Aug 10: buffer + registration
- [ ] Fix anything outstanding
- [ ] Register for Ace Team program
- [ ] Final resume polish

## Explicit non-goals for this window
Anything in PROJECT_BRIEF.md's "OUT" list. If we're ahead of schedule, the
next things to add (in priority order) are: real Gmail sending, follow-up
scheduling, a second orchestration path in n8n for retries/error handling. Not
before the core 4-agent + n8n + dashboard loop is solid and demoable.

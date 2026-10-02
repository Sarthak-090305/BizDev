# Setup — accounts & API keys (all free-tier)

Do these first, before Day 1 coding starts, so nothing blocks agent work later.

| Service | What it's for | Free tier | Signup |
|---|---|---|---|
| Google AI Studio (Gemini) | Primary LLM | Yes, rate-limited | https://aistudio.google.com/apikey |
| Groq | Fallback LLM | Yes | https://console.groq.com/keys |
| SerpAPI | Google search results as JSON (Lead Discovery) | 100 searches/month free | https://serpapi.com/users/sign_up |
| Firecrawl | Scrape company websites into clean markdown | Free tier available | https://www.firecrawl.dev/ |
| Supabase | Postgres CRM storage | Free tier (500MB db) | https://supabase.com/ |

## What to do
1. Sign up for each, generate an API key (or DB connection string for Supabase).
2. Send me the keys when ready (or drop them directly into a `.env` file in
   `backend/` once I create it — I'll tell you the exact variable names).
3. **Never commit `.env` to git** — it'll be in `.gitignore` from the start.

## Not needed for this scope
- Gmail API / OAuth — skipped, we're drafting emails not sending them
- Apify — skipped, paid/limited and not needed given SerpAPI + Firecrawl
- Hunter.io — skipped, no email-finding needed since we're not sending

## n8n
No signup needed — it's driven via the n8n MCP server already connected in this
session. If you want to also see/edit the workflow visually later, let me know
and we can figure out whether that's self-hosted or n8n cloud on your end.

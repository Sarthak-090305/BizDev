"""Day 6 manual test: full pipeline including real sending via Gmail SMTP,
end to end. Run with: python test_day6.py
"""

import json

from agents.crew import run_pipeline
from db import save_lead

GOAL = "Find AI startups in India that may need RAG or agentic AI consulting."
RECIPIENT = "bhupendradave098@gmail.com"

if __name__ == "__main__":
    print(f"=== Running full pipeline WITH SENDING for: {GOAL!r} ===\n")
    leads = run_pipeline(GOAL, max_results=3, send_emails=True, recipient_email=RECIPIENT)

    for lead in leads:
        print(f"--- {lead.company_name} ({lead.status.value}, score={lead.score}, validated={lead.validated}) ---")
        saved = save_lead(lead, GOAL)
        print(f"Saved to Supabase: id={saved.get('id')}\n")

    print("=== Summary ===")
    print(json.dumps([lead.model_dump() for lead in leads], indent=2, default=str))

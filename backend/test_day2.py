"""Day 2 manual test: full 4-agent pipeline (Discovery -> Research ->
Qualification -> Personalization), writing results to Supabase.
Run with: python test_day2.py
"""

import json

from agents.crew import run_pipeline
from db import save_lead

GOAL = "Find AI startups in India that may need RAG or agentic AI consulting."

if __name__ == "__main__":
    print(f"=== Running full pipeline for: {GOAL!r} ===\n")
    leads = run_pipeline(GOAL, max_results=5)

    for lead in leads:
        print(f"--- {lead.company_name} ({lead.status.value}, score={lead.score}) ---")
        if lead.email_draft:
            print(f"Email draft:\n{lead.email_draft}\n")

        saved = save_lead(lead, GOAL)
        print(f"Saved to Supabase: id={saved.get('id')}\n")

    print("=== Summary ===")
    print(json.dumps([lead.model_dump() for lead in leads], indent=2, default=str))

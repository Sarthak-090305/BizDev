"""Day 5 manual test: Discovery -> Research -> Qualification -> Personalization
-> Validation (no sending yet, Gmail creds pending). Confirms the Validation
agent correctly grounds/flags claims before we wire in real sending.
Run with: python test_day5.py
"""

import json

from agents.crew import run_pipeline

GOAL = "Find AI startups in India that may need RAG or agentic AI consulting."

if __name__ == "__main__":
    print(f"=== Running pipeline (with validation) for: {GOAL!r} ===\n")
    leads = run_pipeline(GOAL, max_results=3, send_emails=False)

    for lead in leads:
        print(f"--- {lead.company_name} ({lead.status.value}, score={lead.score}) ---")
        if lead.email_draft:
            print(f"Validated: {lead.validated}")
            print(f"Validation notes: {lead.validation_notes}")
            print(f"Email draft:\n{lead.email_draft}\n")

    print("=== Summary ===")
    print(json.dumps([lead.model_dump() for lead in leads], indent=2, default=str))

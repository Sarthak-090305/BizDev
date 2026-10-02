"""Day 1 manual test: run Discovery + Research end-to-end on a real goal,
no n8n involved yet. Run with: python test_day1.py
"""

import json

from agents.discovery import discover_leads
from agents.research import research_lead

GOAL = "Find AI startups in India that may need RAG or agentic AI consulting."

if __name__ == "__main__":
    print(f"=== Discovering leads for: {GOAL!r} ===")
    leads = discover_leads(GOAL, max_results=5)
    print(f"Found {len(leads)} leads.\n")

    researched = []
    for lead in leads:
        print(f"--- Researching {lead.company_name} ---")
        lead = research_lead(lead)
        researched.append(lead)
        print(f"Summary: {lead.research_summary}")
        print(f"Tech signals: {lead.tech_signals}\n")

    print("=== Full results ===")
    print(json.dumps([lead.model_dump() for lead in researched], indent=2))

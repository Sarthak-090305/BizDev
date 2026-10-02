"""Timed test to confirm the max_iter/prompt fixes actually reduce runtime."""

import time

from agents.discovery import discover_leads

GOAL = "Find fintech startups in the US that need fraud detection APIs."

if __name__ == "__main__":
    start = time.time()
    leads = discover_leads(GOAL, max_results=5)
    elapsed = time.time() - start
    print(f"\n=== Discovery took {elapsed:.1f}s, found {len(leads)} leads ===")
    for lead in leads:
        print(f"- {lead.company_name} ({lead.source_url})")

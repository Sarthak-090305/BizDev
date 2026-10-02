"""Wires the 4 agents into a single end-to-end pipeline run.

This is plain Python sequencing (not a single CrewAI Crew object) because
each stage needs the previous stage's structured output before it can run,
and qualification results decide whether personalization even happens.
n8n drives this same sequence via HTTP calls to FastAPI endpoints that wrap
these functions one-by-one — this module is what the full pipeline looks
like as a script, useful for local testing and as the reference
implementation each endpoint calls into.

Note: the n8n-orchestrated workflow currently discovers exactly max_results
candidates once and processes each (does NOT retry-until-N-qualified like
run_pipeline() does below) — replicating a bounded retry loop in n8n's visual
builder is a separate, larger piece of work not yet done. This function is
the richer behavior; n8n is the simpler one, for now.
"""

from agents.discovery import discover_leads
from agents.personalization import personalize_lead
from agents.qualification import qualify_lead
from agents.research import research_lead
from agents.validation import validate_lead
from models import Lead
from outreach import send_email

# Generic fallback only — the fit criteria is meant to come from the user's
# own goal (see qualification._resolve_fit_criteria), not be locked to any
# one niche. This tool works for any domain: fintech, logistics, education,
# AI consulting, whatever the user's goal describes.
DEFAULT_SENDER_CONTEXT = (
    "A professional reaching out about a business opportunity relevant to "
    "the recipient's specific situation."
)


def run_pipeline(
    goal: str,
    max_results: int = 5,
    fit_criteria: str | None = None,
    sender_context: str = DEFAULT_SENDER_CONTEXT,
    qualify_only: bool = False,
    send_emails: bool = False,
    recipient_email: str | None = None,
    max_discovery_rounds: int = 3,
) -> list[Lead]:
    """Run the full pipeline for a goal, retrying Discovery (bounded) until
    max_results leads are qualified or max_discovery_rounds is hit. Returns
    every lead processed (qualified and rejected), not just the qualified
    ones — useful for seeing why leads were rejected too.

    fit_criteria: if not given, derived from the goal itself per-lead (see
    qualification._resolve_fit_criteria) — this is what makes the tool work
    for any niche instead of a hardcoded one.

    send_emails=True requires recipient_email — since this prototype has no
    way to find a real prospect's actual email (Hunter.io deliberately out of
    scope), validated+sent emails all go to a single test recipient rather
    than any fabricated address. See PROJECT_BRIEF.md.
    """
    if send_emails and not recipient_email:
        raise ValueError("recipient_email is required when send_emails=True")

    results: list[Lead] = []
    seen_companies: set[str] = set()
    qualified_count = 0

    for _round in range(max_discovery_rounds):
        if qualified_count >= max_results:
            break

        remaining_needed = max_results - qualified_count
        batch_size = max(remaining_needed * 2, 3)
        candidates = discover_leads(
            goal, max_results=batch_size, exclude=list(seen_companies)
        )
        new_candidates = [c for c in candidates if c.company_name not in seen_companies]
        if not new_candidates:
            break  # Discovery found nothing new — stop retrying, avoid an infinite loop

        for lead in new_candidates:
            seen_companies.add(lead.company_name)
            lead = research_lead(lead)
            lead = qualify_lead(lead, fit_criteria)

            if lead.status.value == "qualified" and not qualify_only:
                lead = personalize_lead(lead, sender_context)
                lead = validate_lead(lead)

                if lead.validated:
                    qualified_count += 1
                    if send_emails:
                        send_email(lead, recipient_email)
                        lead.recipient_email = recipient_email
                        lead.status = lead.status.__class__.sent

            results.append(lead)
            if qualified_count >= max_results:
                break

    return results

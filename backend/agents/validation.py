from crewai import Agent, Crew, Task
from pydantic import BaseModel

from llm_router import run_crew_with_fallback
from models import Lead, LeadStatus


class _ValidationOutput(BaseModel):
    valid: bool
    notes: str


def _build_crew(llm, lead: Lead) -> Crew:
    agent = Agent(
        role="Output Validator",
        goal="Catch hallucinated or unsupported claims in AI-generated outreach emails before they go out.",
        backstory=(
            "A meticulous fact-checker who compares an email draft line by "
            "line against the research it's supposed to be based on. Flags "
            "any specific claim (numbers, funding amounts, product names, "
            "events) that isn't actually supported by the research. Generic "
            "statements (e.g. 'I'd love to chat') are fine and don't need "
            "grounding. Errs on the side of flagging when unsure."
        ),
        llm=llm,
        verbose=True,
        max_iter=3,
        max_execution_time=60,
    )
    task = Task(
        description=(
            f"Research summary (ground truth): {lead.research_summary or 'None available.'}\n"
            f"Tech signals (ground truth): {', '.join(lead.tech_signals) or 'None found.'}\n\n"
            f"Email draft to check:\n{lead.email_draft or '(no draft)'}\n\n"
            f"Check every specific factual claim in the email draft (funding "
            f"amounts, product names, technologies, events, numbers) against "
            f"the research summary and tech signals above. If a claim in the "
            f"email is NOT supported by the research, the email is invalid. "
            f"If there is no email draft, it is invalid. Generic pleasantries "
            f"and calls to action do not need grounding — only specific "
            f"factual claims about the company."
        ),
        expected_output=(
            "valid (true/false) and notes explaining which claims, if any, "
            "are unsupported by the research."
        ),
        agent=agent,
        output_pydantic=_ValidationOutput,
    )
    return Crew(agents=[agent], tasks=[task], verbose=True, tracing=False)


def validate_lead(lead: Lead) -> Lead:
    result = run_crew_with_fallback(lambda llm: _build_crew(llm, lead))
    output: _ValidationOutput = result.pydantic

    lead.validated = output.valid
    lead.validation_notes = output.notes
    lead.status = LeadStatus.validated if output.valid else LeadStatus.validation_failed
    return lead

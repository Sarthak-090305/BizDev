from crewai import Agent, Crew, Task
from pydantic import BaseModel, Field

from llm_router import run_crew_with_fallback
from models import Lead, LeadStatus


class _QualificationOutput(BaseModel):
    score: int = Field(ge=0, le=100)
    reasoning: str


def _resolve_fit_criteria(lead: Lead, fit_criteria: str | None) -> str:
    if fit_criteria:
        return fit_criteria
    if lead.goal:
        return (
            f"The company should genuinely match this goal: '{lead.goal}'. "
            f"Score high only if there's real evidence the company fits what "
            f"the goal describes, not just tangential relevance."
        )
    return (
        "No specific fit criteria or goal provided — score based on whether "
        "the research shows a real, active, credible business (not on any "
        "specific industry)."
    )


def _build_crew(llm, lead: Lead, fit_criteria: str) -> Crew:
    agent = Agent(
        role="Lead Qualification Analyst",
        goal="Score how well a researched company fits a set of criteria.",
        backstory=(
            "A pragmatic B2B sales analyst who scores leads honestly based on "
            "evidence, not optimism. Gives low scores when evidence is thin or "
            "the company clearly doesn't fit, and explains the reasoning."
        ),
        llm=llm,
        verbose=True,
        max_iter=3,
        max_execution_time=60,
    )
    task = Task(
        description=(
            f"Fit criteria: {fit_criteria}\n\n"
            f"Company: {lead.company_name}\n"
            f"Research summary: {lead.research_summary or 'No research available.'}\n"
            f"Tech signals: {', '.join(lead.tech_signals) or 'None found.'}\n\n"
            f"Score this lead 0-100 against the fit criteria, and give a short "
            f"reasoning (2-3 sentences) citing specific evidence from the "
            f"research above. If research is thin or missing, score low and "
            f"say why — do not assume fit without evidence."
        ),
        expected_output="A score (0-100) and reasoning grounded in the research provided.",
        agent=agent,
        output_pydantic=_QualificationOutput,
    )
    return Crew(agents=[agent], tasks=[task], verbose=True, tracing=False)


def qualify_lead(lead: Lead, fit_criteria: str | None = None) -> Lead:
    resolved_criteria = _resolve_fit_criteria(lead, fit_criteria)
    result = run_crew_with_fallback(lambda llm: _build_crew(llm, lead, resolved_criteria))
    output: _QualificationOutput = result.pydantic

    lead.score = output.score
    lead.score_reasoning = output.reasoning
    lead.status = LeadStatus.qualified if output.score >= 50 else LeadStatus.rejected
    return lead

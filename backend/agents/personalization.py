from crewai import Agent, Crew, Task
from pydantic import BaseModel

from llm_router import run_crew_with_fallback
from models import Lead, LeadStatus


class _PersonalizationOutput(BaseModel):
    email_draft: str


def _build_crew(llm, lead: Lead, sender_context: str) -> Crew:
    agent = Agent(
        role="Outreach Copywriter",
        goal="Write a short, genuinely personalized cold outreach email.",
        backstory=(
            "A copywriter who writes outreach emails that reference real, "
            "specific facts about the recipient's company instead of generic "
            "flattery. Keeps emails short (under 150 words), with one clear "
            "call to action, and never fabricates details not in the research."
        ),
        llm=llm,
        verbose=True,
        max_iter=3,
        max_execution_time=60,
    )
    task = Task(
        description=(
            f"Sender context: {sender_context}\n\n"
            f"Company: {lead.company_name}\n"
            f"Research summary: {lead.research_summary or 'No research available.'}\n"
            f"Tech signals: {', '.join(lead.tech_signals) or 'None found.'}\n"
            f"Why they were qualified: {lead.score_reasoning or 'N/A'}\n\n"
            f"Write a short cold outreach email (under 150 words) to this "
            f"company. Reference at least one specific, real detail from the "
            f"research summary above — do not use generic filler like 'I came "
            f"across your company and was impressed'. Include a clear, low-"
            f"friction call to action (e.g. a short call). Do not invent facts "
            f"not present in the research."
        ),
        expected_output="A complete, ready-to-send email draft (subject + body).",
        agent=agent,
        output_pydantic=_PersonalizationOutput,
    )
    return Crew(agents=[agent], tasks=[task], verbose=True, tracing=False)


def personalize_lead(lead: Lead, sender_context: str) -> Lead:
    result = run_crew_with_fallback(lambda llm: _build_crew(llm, lead, sender_context))
    output: _PersonalizationOutput = result.pydantic

    lead.email_draft = output.email_draft
    lead.status = LeadStatus.personalized
    return lead

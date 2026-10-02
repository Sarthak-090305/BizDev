from crewai import Agent, Crew, Task
from pydantic import BaseModel

from llm_router import run_crew_with_fallback
from models import Lead, LeadStatus
from tools.search_tool import google_search


class _DiscoveredCompany(BaseModel):
    company_name: str
    source_url: str


class _DiscoveryOutput(BaseModel):
    companies: list[_DiscoveredCompany]


def _build_crew(llm, goal: str, max_results: int, exclude: list[str]) -> Crew:
    agent = Agent(
        role="Lead Discovery Specialist",
        goal="Find real companies that match a given business-development goal.",
        backstory=(
            "An expert at using web search to identify companies matching a "
            "specific profile — industry, technology, growth stage — for B2B "
            "outreach campaigns. Never invents companies; only reports ones "
            "actually found via search."
        ),
        tools=[google_search],
        llm=llm,
        verbose=True,
        max_iter=4,
        max_execution_time=90,
    )
    exclude_note = (
        f"\n\nDo NOT include these companies — already covered in a previous "
        f"round: {', '.join(exclude)}."
        if exclude
        else ""
    )
    task = Task(
        description=(
            f"Goal: '{goal}'\n\n"
            f"Use the Google Search tool EXACTLY 2 times (2 different queries) to "
            f"find up to {max_results} real companies matching this goal. After "
            f"those 2 searches, pick your best {max_results} candidates from the "
            f"results you already have and finalize your answer immediately. Do "
            f"NOT run additional searches to verify or research individual "
            f"companies one by one — that happens in a later stage, not here. "
            f"For each company, report its name and a source URL (its website, "
            f"or the page you found it mentioned on). Only include companies you "
            f"actually found via search — do not invent or guess companies."
            f"{exclude_note}"
        ),
        expected_output=(
            "A structured list of companies, each with company_name and source_url."
        ),
        agent=agent,
        output_pydantic=_DiscoveryOutput,
    )
    return Crew(agents=[agent], tasks=[task], verbose=True, tracing=False)


def discover_leads(
    goal: str, max_results: int = 10, exclude: list[str] | None = None
) -> list[Lead]:
    result = run_crew_with_fallback(
        lambda llm: _build_crew(llm, goal, max_results, exclude or [])
    )
    output: _DiscoveryOutput = result.pydantic

    return [
        Lead(
            company_name=c.company_name,
            source_url=c.source_url,
            goal=goal,
            status=LeadStatus.discovered,
        )
        for c in output.companies
    ]

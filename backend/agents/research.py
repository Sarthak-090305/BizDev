from crewai import Agent, Crew, Task
from pydantic import BaseModel

from llm_router import run_crew_with_fallback
from models import Lead, LeadStatus
from tools.scrape_tool import scrape_website
from tools.search_tool import google_search


class _ResearchOutput(BaseModel):
    research_summary: str
    tech_signals: list[str]


def _build_crew(llm, lead: Lead) -> Crew:
    agent = Agent(
        role="Company Researcher",
        goal="Gather concrete, useful context about a company for B2B outreach.",
        backstory=(
            "A thorough researcher who reads company websites and recent news "
            "to understand what a company builds, how it's growing, and what "
            "technology signals suggest it might need AI/RAG/agentic AI "
            "consulting. Reports only what was actually found, not guesses."
        ),
        tools=[scrape_website, google_search],
        llm=llm,
        verbose=True,
        max_iter=4,
        max_execution_time=90,
    )
    task = Task(
        description=(
            f"Research the company '{lead.company_name}' (source URL: "
            f"{lead.source_url}).\n\n"
            f"1. Use the Scrape Website tool on {lead.source_url} ONCE to read "
            f"their site content.\n"
            f"2. Run Google Search ONCE for '{lead.company_name} funding news' "
            f"to find recent signals.\n"
            f"3. Summarize what the company builds/does, any funding or growth "
            f"signals, and any specific technologies mentioned (frameworks, "
            f"cloud providers, AI tools).\n\n"
            f"Use at most those 2 tool calls total, then finalize your answer "
            f"immediately with whatever you found — do not keep searching for "
            f"more detail. If the website can't be scraped or has little "
            f"content, say so plainly in the summary rather than inventing "
            f"details."
        ),
        expected_output=(
            "A research_summary (2-4 sentences) and a list of tech_signals "
            "(specific technologies/tools/frameworks mentioned)."
        ),
        agent=agent,
        output_pydantic=_ResearchOutput,
    )
    return Crew(agents=[agent], tasks=[task], verbose=True, tracing=False)


def research_lead(lead: Lead) -> Lead:
    result = run_crew_with_fallback(lambda llm: _build_crew(llm, lead))
    output: _ResearchOutput = result.pydantic

    lead.research_summary = output.research_summary
    lead.tech_signals = output.tech_signals
    lead.status = LeadStatus.researched
    return lead

"""Day 0 sanity check: confirms CrewAI + the LLM router work before any real
agents are built on top of them. Run with: python smoke_test.py
"""

from crewai import Agent, Crew, Task

from llm_router import run_crew_with_fallback


def build_crew(llm):
    agent = Agent(
        role="Greeter",
        goal="Say a short, friendly hello and confirm you are working.",
        backstory="A minimal test agent used only to verify the setup works.",
        llm=llm,
        verbose=True,
    )
    task = Task(
        description="Reply with a one-sentence greeting confirming the agent pipeline is working.",
        expected_output="A single friendly sentence.",
        agent=agent,
    )
    return Crew(agents=[agent], tasks=[task], verbose=True)


if __name__ == "__main__":
    result = run_crew_with_fallback(build_crew)
    print("\n--- RESULT ---")
    print(result)

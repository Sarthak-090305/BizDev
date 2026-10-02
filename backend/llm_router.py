"""LLM provider router: rotates across multiple free-tier Gemini keys, then
falls back to Groq. CrewAI (via litellm) accepts "<provider>/<model>" strings,
so each candidate is a ready-to-use CrewAI LLM instance.

Usage:
    from llm_router import run_crew_with_fallback

    def build_crew(llm):
        agent = Agent(..., llm=llm)
        task = Task(...)
        return Crew(agents=[agent], tasks=[task])

    result = run_crew_with_fallback(build_crew)
"""

import logging
import os

from crewai import LLM
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("llm_router")

# --- Workaround for a CrewAI 1.15.x bug ---
# crewai.llms.cache.mark_cache_breakpoint() stamps every message with a
# "cache_breakpoint" key meant for Anthropic's prompt-caching API. Only the
# Anthropic provider adapter knows to strip that key before sending the
# request; every other provider (Gemini, Groq, ...) passes it straight
# through, and providers that don't recognize the field (e.g. Groq) reject
# the request outright. crewai.llms.cache.strip_cache_breakpoint exists but
# is never called anywhere in the library (confirmed by grepping the
# installed package - it's dead code). Since call sites do
# `from crewai.llms.cache import mark_cache_breakpoint` inside function
# bodies (late-bound at call time), patching the module attribute here is
# enough to fix it everywhere. Safe to remove once upstream fixes this.
import crewai.llms.cache as _crewai_cache  # noqa: E402

_crewai_cache.mark_cache_breakpoint = lambda message: dict(message)

GEMINI_MODEL = "gemini/gemini-3.5-flash-lite"
GROQ_MODEL = "groq/llama-3.3-70b-versatile"


def _gemini_keys() -> list[str]:
    keys = []
    for i in range(1, 6):
        key = os.getenv(f"GEMINI_API_KEY_{i}")
        if key:
            keys.append(key)
    return keys


def _candidates() -> list[LLM]:
    """Ordered list of LLM instances to try: all Gemini keys, then Groq."""
    candidates = [LLM(model=GEMINI_MODEL, api_key=key) for key in _gemini_keys()]

    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key:
        candidates.append(LLM(model=GROQ_MODEL, api_key=groq_key))

    if not candidates:
        raise RuntimeError(
            "No LLM API keys found. Set at least GEMINI_API_KEY_1 or GROQ_API_KEY in .env"
        )
    return candidates


def run_crew_with_fallback(build_crew):
    """Try each available LLM (Gemini keys in order, then Groq) until one works.

    build_crew: callable(llm: LLM) -> Crew
    Returns the crew's kickoff() result from the first candidate that succeeds.
    """
    candidates = _candidates()
    last_error: Exception | None = None

    for i, llm in enumerate(candidates):
        try:
            crew = build_crew(llm)
            return crew.kickoff()
        except Exception as exc:  # noqa: BLE001 - deliberately broad, we fall through
            last_error = exc
            logger.warning(
                "LLM candidate %d/%d (%s) failed: %s — trying next",
                i + 1,
                len(candidates),
                llm.model,
                exc,
            )
            continue

    raise RuntimeError(
        f"All {len(candidates)} LLM candidates failed. Last error: {last_error}"
    ) from last_error

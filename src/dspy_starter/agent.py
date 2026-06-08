from __future__ import annotations

import dspy

from .settings import AgentSettings, load_settings
from .tools import get_wikipedia_page, python_interpreter, wikipedia_search


class StarterAgentSignature(dspy.Signature):
    """Answer complex questions by combining search, computation, and concise synthesis."""

    question: str = dspy.InputField(desc="The user's research or computation question.")
    answer: str = dspy.OutputField(
        desc="A clear final answer with key facts, calculations, and any important caveats."
    )


def configure_dspy(settings: AgentSettings) -> dspy.LM:
    """Configure DSPy to use Nebius through its OpenAI-compatible endpoint."""
    lm = dspy.LM(
        model=settings.dspy_model,
        api_key=settings.nebius_api_key,
        api_base=settings.api_base,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        cache=True,
    )
    dspy.configure(lm=lm)
    return lm


def build_agent(settings: AgentSettings | None = None) -> dspy.ReAct:
    """Build the ReAct agent with Wikipedia and Python tools."""
    resolved_settings = settings or load_settings()
    configure_dspy(resolved_settings)
    return dspy.ReAct(
        StarterAgentSignature,
        tools=[wikipedia_search, get_wikipedia_page, python_interpreter],
        max_iters=resolved_settings.max_iters,
    )


def answer_question(question: str, settings: AgentSettings | None = None) -> dspy.Prediction:
    """Run the starter agent for one question."""
    agent = build_agent(settings)
    return agent(question=question)


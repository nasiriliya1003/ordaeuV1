
"""
Critic Agent
Responsibility: evaluate responses for groundedness, hallucination, task completion.
Feeds the adaptation engine with quantitative metrics.
"""
import re
from .base import BaseAgent
from ..utils.llm import get_llm


class CriticAgent(BaseAgent):
    """Computes 5 evaluation metrics after each interaction."""

    def __init__(self):
        super().__init__("critic")
        self.llm = get_llm(temperature=0)

    def process(self, user_input: str, context: dict) -> dict:
        """
        Evaluate the agent response.
        context must contain: response, source_docs, tool_calls, expected_tools
        """
        response       = context.get("response", "")
        source_docs    = context.get("source_docs", [])
        tool_calls     = context.get("tool_calls", [])
        expected_tools = context.get("expected_tools", [])
        tool_failures  = context.get("tool_failures", 0)
        iterations     = context.get("iterations", 1)

        metrics = {
            "groundedness":    self._score_groundedness(response, source_docs),
            "tool_accuracy":   self._score_tool_accuracy(tool_calls, expected_tools),
            "task_completion": self._score_task_completion(user_input, response),
            "hallucination":   self._score_hallucination(response, source_docs),
            "tool_failures":   tool_failures,
            "iterations":      iterations,
            "confidence":      self._score_confidence(response),
        }
        return self._ok("Evaluation complete", metrics=metrics)

    # ── Scoring ────────────────────────────────────────────────────────

    def _score_groundedness(self, response: str, source_docs: list) -> float:
        """LLM judge: is the response supported by source docs?"""
        if not source_docs or not response:
            return 1.0   # No sources to contradict = not ungrounded
        sources_text = " ".join(source_docs[:3])[:1000]
        prompt = (
            "Rate how well this response is supported by the provided sources. "
            "Score from 0 (not supported) to 1 (fully supported). Respond with only a number.\n\n"
            f"Sources: {sources_text}\n\nResponse: {response[:500]}\n\nScore:"
        )
        try:
            score_str = self.llm.invoke(prompt).content.strip()
            score = float(re.search(r'\d+\.?\d*', score_str).group())
            return min(1.0, max(0.0, score))
        except Exception:
            return 0.85   # Conservative default

    def _score_tool_accuracy(self, actual: list, expected: list) -> float:
        """F1 score of tool selection."""
        if not expected:
            return 1.0   # No expectations = can't be wrong
        actual_set   = set(actual)
        expected_set = set(expected)
        if not actual_set:
            return 0.0
        precision = len(actual_set & expected_set) / len(actual_set)
        recall    = len(actual_set & expected_set) / len(expected_set)
        if precision + recall == 0:
            return 0.0
        return round(2 * precision * recall / (precision + recall), 3)

    def _score_task_completion(self, user_input: str, response: str) -> float:
        """Simple heuristic: does the response address the user query?"""
        if not response or len(response) < 20:
            return 0.0
        # Check for error indicators
        if any(w in response.lower() for w in ("error", "cannot", "unable", "failed")):
            return 0.5
        if len(response) > 100:
            return 1.0
        return 0.7

    def _score_hallucination(self, response: str, source_docs: list) -> float:
        """
        Simple entity-based hallucination proxy.
        Counts numeric claims in response not found in sources.
        """
        if not source_docs:
            return 0.0
        numbers_in_response = set(re.findall(r'\b\d+\.?\d*\b', response))
        sources_text = " ".join(source_docs)
        numbers_in_sources = set(re.findall(r'\b\d+\.?\d*\b', sources_text))
        if not numbers_in_response:
            return 0.0
        unsupported = numbers_in_response - numbers_in_sources
        return round(len(unsupported) / len(numbers_in_response), 3)

    def _score_confidence(self, response: str) -> float:
        """Heuristic: hedge words reduce confidence score."""
        hedges = ["might", "maybe", "possibly", "not sure", "unclear",
                  "i think", "uncertain", "approximately"]
        lower = response.lower()
        hedge_count = sum(1 for h in hedges if h in lower)
        return max(0.4, 1.0 - hedge_count * 0.15)

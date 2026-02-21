
"""
Adaptation Engine — Threshold-Based Trigger Monitoring
Reads metrics from Critic Agent and fires corrective actions.
Implements cooldown to prevent rapid re-triggering.
"""
from ..utils.config_loader import get_config


class AdaptationEngine:
    """
    Five triggers (matching paper Table 4):
    1. Low groundedness     → query_expansion
    2. Tool failures        → exponential_backoff
    3. High iterations      → simplification
    4. Hallucination spike  → stricter_grounding
    5. Low confidence       → clarification_request
    """

    def __init__(self):
        cfg = get_config()["adaptation"]
        self.thresholds = cfg["thresholds"]
        self.cooldown   = cfg["cooldown_turns"]
        # Tracks turns since last trigger of each type (None = never triggered)
        self._last_trigger: dict[str, int] = {}
        self._turn = 0
        # Log of all triggered events
        self.history: list[dict] = []

    def tick(self):
        """Call once per ORDAEU cycle to advance the cooldown counter."""
        self._turn += 1

    def check(self, metrics: dict) -> list[dict]:
        """
        Evaluate all thresholds. Return list of triggered adaptations.
        Each adaptation: {type, reason, action}
        """
        t = self.thresholds
        adaptations = []

        self._maybe_trigger(adaptations, metrics,
            name="query_expansion",
            condition=metrics.get("groundedness", 1.0) < t["groundedness"],
            reason=f"groundedness={metrics.get('groundedness'):.2f} < {t['groundedness']}",
            action="Re-retrieve with query expansion")

        self._maybe_trigger(adaptations, metrics,
            name="exponential_backoff",
            condition=metrics.get("tool_failures", 0) > t["tool_failures"],
            reason=f"tool_failures={metrics.get('tool_failures')} > {t['tool_failures']}",
            action="Retry with exponential backoff")

        self._maybe_trigger(adaptations, metrics,
            name="simplification",
            condition=metrics.get("iterations", 0) > t["max_iterations"],
            reason=f"iterations={metrics.get('iterations')} > {t['max_iterations']}",
            action="Simplify task and reduce scope")

        self._maybe_trigger(adaptations, metrics,
            name="stricter_grounding",
            condition=metrics.get("hallucination", 0.0) > t["hallucination"],
            reason=f"hallucination={metrics.get('hallucination'):.2f} > {t['hallucination']}",
            action="Apply stricter grounding constraints")

        self._maybe_trigger(adaptations, metrics,
            name="clarification_request",
            condition=metrics.get("confidence", 1.0) < t["confidence"],
            reason=f"confidence={metrics.get('confidence'):.2f} < {t['confidence']}",
            action="Request user clarification")

        return adaptations

    def log_result(self, trigger_type: str, success: bool):
        """Record outcome of an adaptation for reporting."""
        for entry in reversed(self.history):
            if entry["type"] == trigger_type and "success" not in entry:
                entry["success"] = success
                break

    def summary(self) -> dict:
        """Aggregate stats for paper Table 7."""
        from collections import defaultdict
        counts  = defaultdict(int)
        success = defaultdict(int)
        for h in self.history:
            counts[h["type"]] += 1
            if h.get("success"):
                success[h["type"]] += 1
        return {
            t: {"count": counts[t],
                "success_rate": success[t]/counts[t] if counts[t] else 0}
            for t in counts
        }

    # ── Private ────────────────────────────────────────────────────────

    def _maybe_trigger(self, results: list, metrics: dict,
                       name: str, condition: bool, reason: str, action: str):
        if not condition:
            return
        # Cooldown check
        last = self._last_trigger.get(name)
        if last is not None and (self._turn - last) < self.cooldown:
            return
        # Fire
        entry = {"type": name, "reason": reason, "action": action, "turn": self._turn}
        results.append(entry)
        self.history.append(entry)
        self._last_trigger[name] = self._turn

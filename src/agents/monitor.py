
"""
Monitor Agent
Responsibility: financial health checks, goal progress, overspending alerts.
"""
from .base import BaseAgent


class MonitorAgent(BaseAgent):
    """Tracks financial health and triggers alerts."""

    def __init__(self):
        super().__init__("monitor")

    def process(self, user_input: str, context: dict) -> dict:
        profile = context.get("user_profile") or {}
        if not profile:
            return self._ok("No profile found. Please register or log in first.")

        income   = float(profile.get("income", 0)) / 12
        expenses = float(profile.get("expenses", 0))
        debt     = float(profile.get("debt", 0))
        goals    = profile.get("goals", [])

        alerts = []
        health_score = 100

        # Expense ratio check
        if income > 0:
            expense_ratio = expenses / income
            if expense_ratio > 0.9:
                alerts.append("🔴 Critical: expenses exceed 90% of income.")
                health_score -= 30
            elif expense_ratio > 0.7:
                alerts.append("🟡 Warning: expenses are over 70% of income.")
                health_score -= 15

        # Debt-to-income check
        annual_income = income * 12
        if annual_income > 0 and debt / annual_income > 0.4:
            alerts.append(f"🟡 Debt-to-income ratio is high ({debt/annual_income:.0%}).")
            health_score -= 20

        # No savings capacity
        if income - expenses <= 0:
            alerts.append("🔴 No monthly surplus for savings.")
            health_score -= 25

        summary = f"Financial Health Score: {max(0,health_score)}/100"
        if alerts:
            summary += "\n" + "\n".join(alerts)
        else:
            summary += "\n✅ Everything looks healthy!"

        if goals:
            summary += f"\n\nActive Goals: {', '.join(str(g) for g in goals)}"

        return self._ok(summary, data={
            "health_score": max(0, health_score),
            "alerts": alerts,
            "expense_ratio": round(expenses/income, 2) if income else None,
        })

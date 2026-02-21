
"""
Market Research Agent
Responsibility: product searches, affordability checks, comparison.
"""
from .base import BaseAgent
from ..utils.llm import get_llm


class MarketResearchAgent(BaseAgent):
    """Handles product research and affordability analysis."""

    def __init__(self):
        super().__init__("market_research")
        self.llm = get_llm()

    def process(self, user_input: str, context: dict) -> dict:
        profile = context.get("user_profile") or {}
        income   = float(profile.get("income", 0)) / 12
        expenses = float(profile.get("expenses", 0))
        monthly_surplus = max(0, income - expenses)

        # Extract price from input
        import re
        price_match = re.search(r'\$?([\d,]+)', user_input)
        item_price = float(price_match.group(1).replace(",","")) if price_match else None

        if item_price:
            return self._affordability_check(user_input, item_price, monthly_surplus, profile)
        else:
            return self._general_research(user_input, profile)

    def _affordability_check(self, user_input: str, price: float,
                              monthly_surplus: float, profile: dict) -> dict:
        months_needed = (price / monthly_surplus) if monthly_surplus > 0 else 999
        can_afford_now = monthly_surplus >= price
        affordable_in_3mo = months_needed <= 3
        debt = float(profile.get("debt", 0))

        advice = []
        if can_afford_now:
            advice.append(f"You CAN afford ${price:,.2f} from this month's surplus.")
        elif affordable_in_3mo:
            advice.append(f"Save for {months_needed:.1f} months to afford ${price:,.2f}.")
        else:
            advice.append(
                f"${price:,.2f} would take {months_needed:.0f} months to save. "
                "Consider delaying or finding a lower-cost alternative."
            )

        if debt > 0 and not can_afford_now:
            advice.append(f"With ${debt:,.2f} in debt, prioritising payoff may be wiser.")

        data = {
            "item_price": price,
            "monthly_surplus": round(monthly_surplus, 2),
            "months_to_save": round(months_needed, 1),
            "can_afford_now": can_afford_now,
        }
        return self._ok(" ".join(advice), data=data, data_type="purchase_decision")

    def _general_research(self, user_input: str, profile: dict) -> dict:
        prompt = (
            "You are a financial shopping assistant. Give practical, concise advice "
            f"about: {user_input}. Mention value-for-money considerations. (2-3 sentences)"
        )
        response = self.llm.invoke(prompt).content
        return self._ok(response, data_type="casual_conversation")

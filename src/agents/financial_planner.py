
"""
Financial Planner Agent
Responsibility: budgets, debt calculations, savings projections, loan amortization.
Uses the LLM for qualitative advice; pure Python for all calculations.
"""
from .base import BaseAgent
from ..utils.llm import get_llm


class FinancialPlannerAgent(BaseAgent):
    """Handles all financial planning calculations and advice."""

    def __init__(self):
        super().__init__("financial_planner")
        self.llm = get_llm()

    def process(self, user_input: str, context: dict) -> dict:
        # Normalise: context["user_profile"] may be None for guest users
        profile = context.get("user_profile") or {}
        intent  = self._classify_intent(user_input)

        if intent == "budget":
            return self._create_budget(profile, user_input)
        elif intent == "debt":
            return self._debt_plan(profile, user_input)
        elif intent == "savings":
            return self._savings_projection(profile, user_input)
        elif intent == "loan":
            return self._loan_amortization(user_input)
        else:
            return self._general_advice(user_input, profile)

    # ── Calculations (no LLM needed) ────────────────────────────────────

    def _create_budget(self, profile: dict, user_input: str = "") -> dict:
        income   = float(profile.get("income", 0)) / 12  # monthly
        expenses = float(profile.get("expenses", 0))
        if not income:
            return self._general_advice(user_input or "What is a budget and how do I make one?", profile)
        savings  = max(0, income - expenses)
        budget = {
            "monthly_income": round(income, 2),
            "monthly_expenses": round(expenses, 2),
            "monthly_savings_capacity": round(savings, 2),
            "savings_rate": round(savings / income * 100, 1) if income else 0,
        }
        msg = (
            f"Monthly Income: ${budget['monthly_income']:,.2f}\n"
            f"Monthly Expenses: ${budget['monthly_expenses']:,.2f}\n"
            f"Available for Savings: ${budget['monthly_savings_capacity']:,.2f} "
            f"({budget['savings_rate']}% savings rate)"
        )
        return self._ok(msg, data=budget, data_type="financial_commitment")

    def _debt_plan(self, profile: dict, user_input: str = "") -> dict:
        debt     = float(profile.get("debt", 0))
        income   = float(profile.get("income", 0)) / 12
        expenses = float(profile.get("expenses", 0))
        monthly_payment = max(0, (income - expenses) * 0.5)

        # No profile — answer the general question instead
        if not income and not debt:
            return self._general_advice(
                user_input or "Explain debt: what it is, common types, and how to pay it off faster.",
                profile
            )

        if monthly_payment <= 0 or debt <= 0:
            return self._ok("No surplus available for debt repayment. Consider reducing expenses.", data={})

        monthly_rate = 0.06 / 12
        if monthly_payment > debt * monthly_rate:
            try:
                import math
                n_months = math.ceil(
                    math.log(monthly_payment / (monthly_payment - debt * monthly_rate))
                    / math.log(1 + monthly_rate)
                )
            except Exception:
                n_months = int(debt / monthly_payment)
        else:
            n_months = int(debt / monthly_payment)

        data = {"debt": debt, "monthly_payment": round(monthly_payment, 2),
                "estimated_payoff_months": n_months}
        msg = (
            f"Debt: ${debt:,.2f}\n"
            f"Suggested monthly payment: ${monthly_payment:,.2f}\n"
            f"Estimated payoff: {n_months} months ({round(n_months/12, 1)} years)"
        )
        return self._ok(msg, data=data, data_type="financial_commitment")

    def _savings_projection(self, profile: dict, user_input: str) -> dict:
        # Extract target from user input if possible
        import re
        match = re.search(r'\$([\d,]+)', user_input)
        target = float(match.group(1).replace(",","")) if match else 5000.0

        income   = float(profile.get("income", 60000)) / 12
        expenses = float(profile.get("expenses", 3000))
        monthly  = max(0, income - expenses) * 0.8  # 80% of surplus to savings

        months = (int(target / monthly) + 1) if monthly > 0 else 999
        data = {"target": target, "monthly_contribution": round(monthly, 2),
                "months_to_goal": months}
        msg = (
            f"Savings Goal: ${target:,.2f}\n"
            f"Monthly Contribution: ${monthly:,.2f}\n"
            f"Time to Reach Goal: {months} months ({round(months/12,1)} years)"
        )
        return self._ok(msg, data=data, data_type="goal_update")

    def _loan_amortization(self, user_input: str) -> dict:
        import re, math
        # Try to parse principal and rate from input
        nums = re.findall(r'[\d,]+\.?\d*', user_input)
        principal = float(nums[0].replace(",","")) if nums else 10000.0
        rate_pct  = float(nums[1]) if len(nums) > 1 else 5.0
        years     = int(float(nums[2])) if len(nums) > 2 else 5

        r = rate_pct / 100 / 12
        n = years * 12
        if r > 0:
            payment = principal * r * (1 + r)**n / ((1 + r)**n - 1)
        else:
            payment = principal / n
        total = payment * n
        data = {"principal": principal, "rate_pct": rate_pct, "years": years,
                "monthly_payment": round(payment, 2), "total_paid": round(total, 2)}
        msg = (
            f"Loan: ${principal:,.2f} at {rate_pct}% for {years} years\n"
            f"Monthly Payment: ${payment:,.2f}\n"
            f"Total Paid: ${total:,.2f} (interest: ${total-principal:,.2f})"
        )
        return self._ok(msg, data=data, data_type="financial_commitment")

    def _general_advice(self, user_input: str, profile: dict) -> dict:
        """LLM for qualitative questions — not calculations."""
        context_str = ""
        if profile:
            context_str = (
                f"User profile: income=${profile.get('income','?')}/yr, "
                f"expenses=${profile.get('expenses','?')}/mo, "
                f"debt=${profile.get('debt','?')}, goals={profile.get('goals','?')}"
            )
        prompt = (
            f"You are a financial advisor assistant. Give concise, actionable advice.\n"
            f"{context_str}\n\nUser: {user_input}\n\nAdvice (2-3 sentences):"
        )
        response = self.llm.invoke(prompt).content
        return self._ok(response, data_type="casual_conversation")

    def _classify_intent(self, user_input: str) -> str:
        lower = user_input.lower()
        if any(w in lower for w in ("budget", "expenses", "spending", "afford")):
            return "budget"
        if any(w in lower for w in ("debt", "loan repay", "pay off")):
            return "debt"
        if any(w in lower for w in ("save", "saving", "savings goal", "invest")):
            return "savings"
        if any(w in lower for w in ("loan", "mortgage", "amortiz", "borrow")):
            return "loan"
        return "general"

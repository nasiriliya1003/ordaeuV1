
"""
Financial health monitoring tools.
Called by MonitorAgent to score health and detect alerts.
"""


def compute_health_score(
    monthly_income: float,
    monthly_expenses: float,
    total_debt: float,
) -> dict:
    """
    Score overall financial health 0-100.
    Deductions: high expense ratio, high debt-to-income, no surplus.
    """
    score  = 100
    alerts = []

    if monthly_income > 0:
        expense_ratio = monthly_expenses / monthly_income
        if expense_ratio > 0.9:
            score -= 30
            alerts.append(f"🔴 Expenses exceed 90% of income ({expense_ratio:.0%}).")
        elif expense_ratio > 0.7:
            score -= 15
            alerts.append(f"🟡 Expenses are {expense_ratio:.0%} of income (target: < 70%).")
    else:
        score -= 40
        alerts.append("🔴 No income recorded.")

    annual_income = monthly_income * 12
    if annual_income > 0:
        dti = total_debt / annual_income
        if dti > 0.4:
            score -= 20
            alerts.append(f"🟡 Debt-to-income ratio is {dti:.0%} (target: < 40%).")

    surplus = monthly_income - monthly_expenses
    if surplus <= 0:
        score -= 25
        alerts.append("🔴 No monthly surplus — unable to save or invest.")

    return {
        "health_score":   max(0, score),
        "alerts":         alerts,
        "monthly_surplus": round(surplus, 2),
        "expense_ratio":  round(monthly_expenses / monthly_income, 3) if monthly_income else None,
        "dti_ratio":      round(total_debt / (monthly_income * 12), 3) if monthly_income else None,
    }


def check_goal_progress(goals: list, profile: dict) -> dict:
    """
    Simple progress check for each goal string.
    Returns a dict of {goal: status_string}.
    """
    income   = float(profile.get("income", 0)) / 12
    expenses = float(profile.get("expenses", 0))
    surplus  = max(0, income - expenses)
    results  = {}

    for goal in goals:
        g = str(goal).lower()
        if "save" in g:
            import re
            match = re.search(r'\$?([\d,]+)', g)
            if match:
                target = float(match.group(1).replace(",", ""))
                months = round(target / surplus, 1) if surplus > 0 else None
                results[str(goal)] = (
                    f"On track — {months} months at current surplus (${surplus:,.0f}/mo)"
                    if months else "Insufficient surplus to progress toward this goal."
                )
            else:
                results[str(goal)] = "Active savings goal."
        elif "debt" in g or "pay off" in g or "loan" in g:
            debt = float(profile.get("debt", 0))
            results[str(goal)] = (
                f"Outstanding debt: ${debt:,.2f}. "
                f"Allocating 50% of surplus (${surplus*0.5:,.0f}/mo) to repayment."
                if debt > 0 else "Debt cleared ✅"
            )
        else:
            results[str(goal)] = "Goal recorded — no automatic progress metric available."

    return {"goal_progress": results, "monthly_surplus": round(surplus, 2)}


"""
Financial calculation tools.
Pure Python functions — no LLM, no side effects.
Called by FinancialPlannerAgent to compute budgets, loans, savings projections.
"""
import math


def create_budget(income_annual: float, expenses_monthly: float) -> dict:
    """Compute monthly budget breakdown from annual income and monthly expenses."""
    monthly_income = round(income_annual / 12, 2)
    surplus = round(monthly_income - expenses_monthly, 2)
    savings_rate = round(surplus / monthly_income * 100, 1) if monthly_income else 0.0
    return {
        "monthly_income":           monthly_income,
        "monthly_expenses":         round(expenses_monthly, 2),
        "monthly_surplus":          surplus,
        "savings_rate_pct":         savings_rate,
        "annual_savings_capacity":  round(max(0, surplus) * 12, 2),
    }


def calculate_loan(principal: float, annual_rate_pct: float, years: int) -> dict:
    """Standard loan amortization (fixed monthly payment)."""
    r = annual_rate_pct / 100 / 12
    n = years * 12
    if r > 0:
        payment = principal * r * (1 + r) ** n / ((1 + r) ** n - 1)
    else:
        payment = principal / n
    total_paid    = round(payment * n, 2)
    total_interest = round(total_paid - principal, 2)
    return {
        "principal":        round(principal, 2),
        "annual_rate_pct":  annual_rate_pct,
        "years":            years,
        "monthly_payment":  round(payment, 2),
        "total_paid":       total_paid,
        "total_interest":   total_interest,
    }


def project_savings(
    target: float,
    monthly_contribution: float,
    annual_rate_pct: float = 0.0,
) -> dict:
    """
    Months to reach a savings target with optional interest.
    Uses compound interest formula when rate > 0.
    """
    if monthly_contribution <= 0:
        return {"months_to_goal": None, "error": "No surplus available for savings."}

    if annual_rate_pct <= 0:
        months = math.ceil(target / monthly_contribution)
    else:
        r = annual_rate_pct / 100 / 12
        # Solve: target = C * ((1+r)^n - 1) / r  →  n = log(1 + target*r/C) / log(1+r)
        try:
            months = math.ceil(math.log(1 + target * r / monthly_contribution) / math.log(1 + r))
        except (ValueError, ZeroDivisionError):
            months = math.ceil(target / monthly_contribution)

    return {
        "target":               round(target, 2),
        "monthly_contribution": round(monthly_contribution, 2),
        "months_to_goal":       months,
        "years_to_goal":        round(months / 12, 1),
    }


def debt_payoff_plan(
    debt: float,
    monthly_surplus: float,
    annual_rate_pct: float = 6.0,
    payment_fraction: float = 0.5,
) -> dict:
    """
    Estimate months to pay off debt, allocating payment_fraction of surplus.
    Defaults to 6% APR (typical student loan rate) and 50% of surplus.
    """
    payment = round(monthly_surplus * payment_fraction, 2)
    if payment <= 0 or debt <= 0:
        return {"error": "Insufficient surplus or no debt to repay."}

    r = annual_rate_pct / 100 / 12
    if r > 0 and payment > debt * r:
        try:
            n = math.ceil(math.log(payment / (payment - debt * r)) / math.log(1 + r))
        except (ValueError, ZeroDivisionError):
            n = math.ceil(debt / payment)
    else:
        n = math.ceil(debt / payment)

    return {
        "debt":                    round(debt, 2),
        "monthly_payment":         payment,
        "annual_rate_pct":         annual_rate_pct,
        "estimated_payoff_months": n,
        "estimated_payoff_years":  round(n / 12, 1),
    }

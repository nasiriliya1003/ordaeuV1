
"""
Market research and affordability tools.
Called by MarketResearchAgent.
"""


def check_affordability(
    item_price: float,
    monthly_surplus: float,
    existing_debt: float = 0.0,
) -> dict:
    """
    Determine whether the user can afford an item and provide guidance.
    Returns structured affordability assessment.
    """
    can_afford_immediately  = monthly_surplus >= item_price
    months_to_save          = round(item_price / monthly_surplus, 1) if monthly_surplus > 0 else None
    debt_concern            = existing_debt > 0 and not can_afford_immediately

    if can_afford_immediately:
        verdict  = "affordable_now"
        guidance = (
            f"You can afford ${item_price:,.2f} from this month's surplus "
            f"(${monthly_surplus:,.2f} available)."
        )
    elif months_to_save and months_to_save <= 3:
        verdict  = "affordable_soon"
        guidance = (
            f"Save for {months_to_save} month(s) to afford ${item_price:,.2f}. "
            "Consider delaying the purchase."
        )
    else:
        verdict  = "not_affordable"
        guidance = (
            f"${item_price:,.2f} would require {months_to_save} months of saving. "
            "Recommend exploring lower-cost alternatives or deferring the purchase."
        )

    if debt_concern:
        guidance += (
            f" Note: you carry ${existing_debt:,.2f} in debt—"
            "prioritising debt reduction may yield better long-term outcomes."
        )

    return {
        "item_price":              round(item_price, 2),
        "monthly_surplus":         round(monthly_surplus, 2),
        "months_to_save":          months_to_save,
        "can_afford_immediately":  can_afford_immediately,
        "debt_concern":            debt_concern,
        "verdict":                 verdict,
        "guidance":                guidance,
    }


def search_products(query: str, max_price: float | None = None) -> dict:
    """
    Product search stub.
    In production: integrate with a real product search API (e.g., Google Shopping).
    Returns structured search metadata for the agent to relay to the user.
    """
    return {
        "query":     query,
        "max_price": max_price,
        "note":      (
            "Live product search requires a product API integration. "
            "Recommendations are based on general market knowledge."
        ),
    }

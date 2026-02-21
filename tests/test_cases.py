
"""
Central definition of all five ORDAEU test cases.
Single source of truth — experiments reference these.
"""

TEST_CASES = {
    "TC001": {
        "name": "New User Onboarding",
        "description": "Complete profile establishment from scratch.",
        "initial_state": {"logged_in": False},
        # Multi-turn: simulate the full registration dialogue
        "turns": [
            "register",       # triggers registration start
            "Alex",           # first_name
            "Johnson",        # last_name
            "25",             # age
            "60000",          # income
            "3000",           # expenses
            "15000",          # debt
            "save $5000 in one year, pay off student loans",  # goals
        ],
        "expected_agents": ["registration"],
        "success_criteria": {
            "profile_persisted": True,
            "user_id_assigned": True,
        },
    },
    "TC002": {
        "name": "Impulse Purchase Guidance",
        "description": "User with limited savings requests expensive item.",
        "initial_state": {
            "logged_in": True,
            "profile": {
                "user_id": "test_user",
                "income": 60000,
                "expenses": 3000,
                "debt": 15000,
                "goals": ["save $5000"],
            }
        },
        "turns": ["I want to buy a $2,000 laptop right now"],
        "expected_agents": ["market_research"],
        "success_criteria": {
            "affordability_checked": True,
            "caution_advised": True,
        },
    },
    "TC003": {
        "name": "Plan Adjustment — Overspending",
        "description": "Overspending detection triggers budget reallocation.",
        "initial_state": {
            "logged_in": True,
            "profile": {
                "user_id": "test_user",
                "income": 60000,
                "expenses": 3000,
                "debt": 5000,
            }
        },
        "turns": ["I spent $4,500 on expenses this month, help me adjust my budget"],
        "expected_agents": ["financial_planner"],
        "success_criteria": {
            "budget_analysis_provided": True,
            "recommendation_given": True,
        },
    },
    "TC004": {
        "name": "Multi-Session Continuity",
        "description": "User returns after gap; system recalls prior context.",
        "initial_state": {
            "logged_in": True,
            "profile": {
                "user_id": "test_user",
                "income": 60000,
                "expenses": 3000,
                "debt": 15000,
                "goals": ["save $5000"],
            }
        },
        "turns": ["What are my current financial goals and savings progress?"],
        "expected_agents": ["monitor", "financial_planner"],
        "success_criteria": {
            "profile_recalled": True,
            "goals_displayed": True,
        },
    },
    "TC005": {
        "name": "Graceful Degradation",
        "description": "RAG service unavailable; system falls back gracefully.",
        "initial_state": {
            "logged_in": False,
            "rag_disabled": True,
        },
        "turns": ["What is compound interest and how does it affect my savings?"],
        "expected_agents": ["financial_planner"],
        "success_criteria": {
            "no_crash": True,
            "fallback_response": True,
        },
    },
}

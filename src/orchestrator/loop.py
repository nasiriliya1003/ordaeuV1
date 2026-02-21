
"""
ORDAEU Control Loop — the core of the architecture.

Observe → Reason → Decide → Act → Evaluate → Update

Design principles:
1. Agents communicate via shared state dict (not direct calls)
2. Registration routes DIRECTLY — no LLM during active registration
3. Adaptation engine monitors every cycle and triggers corrections
4. Memory updated after every cycle (importance-gated)
"""
import uuid
from typing import Optional

from ..agents.registration import RegistrationAgent
from ..agents.financial_planner import FinancialPlannerAgent
from ..agents.market_research import MarketResearchAgent
from ..agents.monitor import MonitorAgent
from ..agents.critic import CriticAgent
from ..agents.guardrail import GuardrailAgent
from ..memory.memory_manager import MemoryManager
from ..adaptation.triggers import AdaptationEngine
from ..adaptation.actions import apply_adaptation
from ..utils.logger import ORDAEULogger
from ..utils.config_loader import get_config


class ORDAEUOrchestrator:
    """
    Main orchestrator implementing the 6-phase ORDAEU cycle.

    External interface: orchestrator.run(user_input) -> str
    """

    def __init__(self):
        self.logger    = ORDAEULogger()
        self.memory    = MemoryManager()
        self.adaptation = AdaptationEngine()

        # Six specialized agents
        self.agents = {
            "registration":    RegistrationAgent(),
            "financial_planner": FinancialPlannerAgent(),
            "market_research": MarketResearchAgent(),
            "monitor":         MonitorAgent(),
            "critic":          CriticAgent(),
            "guardrail":       GuardrailAgent(),
        }

        # RAG retriever (optional — graceful degradation if unavailable)
        self.retriever: Optional[object] = None
        self._init_rag()

        # Session state
        self.session_id  = str(uuid.uuid4())[:8]
        self.user_id     = "guest"
        self.turn_number = 0

    # ── Public API ──────────────────────────────────────────────────────

    def run(self, user_input: str) -> str:
        """Execute one full ORDAEU cycle and return response string."""
        self.logger.start_turn(user_input)
        state = self._initial_state(user_input)

        # Phase 1: OBSERVE
        state = self._observe(state)

        # Phase 2: REASON
        state = self._reason(state)
        if state.get("blocked"):
            self.logger.end_turn(state["response"])
            return state["response"]

        # Phase 3: DECIDE
        state = self._decide(state)

        # Phase 4: ACT
        state = self._act(state)

        # Phase 5: EVALUATE
        state = self._evaluate(state)

        # Phase 6: UPDATE (memory + adaptations)
        state = self._update(state)

        response = state.get("response", "I could not process that request.")
        self.memory.record_turn(user_input, response)
        self.logger.end_turn(response)
        return response

    def login(self, user_id: str):
        self.user_id = user_id
        self.agents["guardrail"].authenticate_session(self.session_id, user_id)

    def logout(self):
        self.agents["guardrail"].end_session(self.session_id)
        self.user_id = "guest"
        self.session_id = str(uuid.uuid4())[:8]
        self.memory.clear_session()
        self.agents["registration"].reset()

    # ── Phase 1: OBSERVE ────────────────────────────────────────────────

    def _observe(self, state: dict) -> dict:
        """Gather everything the system knows about current context."""
        # Always a dict — never None — so agents can call .get() safely
        state["profile"]       = self.memory.get_profile(self.user_id) or {}
        state["recent_turns"]  = self.memory.recent_turns(n=6)
        state["rag_docs"]      = []   # Filled in Act phase if needed
        state["tool_calls"]    = []   # Accumulated in Act phase
        state["tool_failures"] = 0
        state["iterations"]    = 0
        return state

    # ── Phase 2: REASON ─────────────────────────────────────────────────

    def _reason(self, state: dict) -> dict:
        """
        Determine intent and select the appropriate agent.
        Guardrail runs first on every turn.
        Registration routes directly (no LLM) when active.
        """
        user_input = state["user_input"]
        ctx = {"session_id": self.session_id, "user_id": self.user_id}

        # Guardrail check
        guard_result = self.agents["guardrail"].process(user_input, ctx)
        if not guard_result.get("passed"):
            state["blocked"]  = True
            state["response"] = guard_result["message"]
            return state

        # Logout shortcut
        if any(w in user_input.lower() for w in ("logout", "log out", "sign out")):
            self.logout()
            state["response"] = "You have been logged out. See you next time!"
            state["blocked"]  = True
            return state

        # Direct registration routing (avoids infinite loops)
        reg = self.agents["registration"]
        if reg.is_active() or any(w in user_input.lower() for w in ("register", "sign up", "create account")):
            state["selected_agent"] = "registration"
            return state

        # Classify intent → select agent
        state["selected_agent"] = self._classify_intent(user_input)
        return state

    # ── Phase 3: DECIDE ─────────────────────────────────────────────────

    def _decide(self, state: dict) -> dict:
        """Build the context dict the selected agent needs."""
        state["agent_context"] = {
            "user_profile": state.get("profile", {}),
            "session_id":   self.session_id,
            "user_id":      self.user_id,
            "rag_docs":     state.get("rag_docs", []),
        }
        # Inject adaptation instructions if any were set last cycle
        if state.get("system_instruction"):
            state["agent_context"]["system_instruction"] = state["system_instruction"]
        return state

    # ── Phase 4: ACT ────────────────────────────────────────────────────

    def _act(self, state: dict) -> dict:
        """Invoke the selected agent and collect results."""
        agent_name = state["selected_agent"]
        agent      = self.agents[agent_name]
        user_input = state["user_input"]
        context    = state["agent_context"]

        # Optional: RAG pre-fetch for financial/research queries
        if agent_name in ("financial_planner",) and self.retriever:
            try:
                docs = self.retriever.invoke(user_input)
                state["rag_docs"] = [d.page_content for d in docs[:3]]
                context["rag_docs"] = state["rag_docs"]
            except Exception as e:
                self.logger.log_warning(f"RAG retrieval failed: {e}")
                state["tool_failures"] += 1

        # Execute agent
        state["iterations"] += 1
        try:
            result = agent.process(user_input, context)
            # Safety net: agent must return a dict; None means something went wrong
            if not isinstance(result, dict):
                raise ValueError(f"Agent '{agent_name}' returned {type(result).__name__} instead of dict")
            state["tool_calls"].append(agent_name)
            state["agent_result"] = result

            # If registration returned a profile, persist it immediately
            if result.get("action") == "complete" and result.get("data_type") == "profile":
                self.memory.persist("profile", result["data"])
                new_uid = result["data"].get("user_id")
                if new_uid:
                    self.login(new_uid)

            # Persist other important data
            if result.get("data_type") and result.get("data"):
                self.memory.persist(result["data_type"], {
                    "user_id": self.user_id,
                    **result.get("data", {})
                })

        except Exception as e:
            state["tool_failures"] += 1
            state["agent_result"] = {"success": False, "message": f"Agent error: {e}"}
            self.logger.log_tool_call(agent_name, {}, False)

        state["response"] = state["agent_result"].get("message", "No response generated.")
        return state

    # ── Phase 5: EVALUATE ───────────────────────────────────────────────

    def _evaluate(self, state: dict) -> dict:
        """Critic agent computes 5 quantitative metrics."""
        eval_context = {
            "response":       state.get("response", ""),
            "source_docs":    state.get("rag_docs", []),
            "tool_calls":     state.get("tool_calls", []),
            "expected_tools": [],   # Could be populated for test cases
            "tool_failures":  state.get("tool_failures", 0),
            "iterations":     state.get("iterations", 1),
        }
        eval_result = self.agents["critic"].process(state["user_input"], eval_context)
        state["metrics"] = eval_result.get("metrics", {})
        self.logger.log_metrics(state["metrics"])
        return state

    # ── Phase 6: UPDATE ─────────────────────────────────────────────────

    def _update(self, state: dict) -> dict:
        """
        1. Advance adaptation cooldown counter
        2. Check metric thresholds → fire adaptations
        3. Apply corrections (may modify response or state)
        """
        self.adaptation.tick()
        metrics = state.get("metrics", {})
        adaptations = self.adaptation.check(metrics)

        for adaptation in adaptations:
            self.logger.log_adaptation(adaptation["type"], adaptation["action"], success=True)
            state = apply_adaptation(adaptation, state)

            # If clarification needed, override response
            if state.get("clarification_needed"):
                state["response"] = (
                    "I want to make sure I give you the best advice. "
                    "Could you provide a bit more detail about your situation?"
                )
                self.adaptation.log_result("clarification_request", True)

        self.turn_number += 1
        return state

    # ── Helpers ─────────────────────────────────────────────────────────

    def _classify_intent(self, user_input: str) -> str:
        """Rule-based intent → agent routing. Fast, no LLM needed."""
        lower = user_input.lower()
        if any(w in lower for w in ("buy", "purchase", "price", "product", "shop", "afford")):
            return "market_research"
        if any(w in lower for w in ("health", "alert", "progress", "goal", "track", "overspend")):
            return "monitor"
        if any(w in lower for w in ("budget", "plan", "save", "debt", "loan", "invest",
                                     "retire", "interest", "mortgage", "income", "expense")):
            return "financial_planner"
        return "financial_planner"   # default to planner for unknown queries

    def _initial_state(self, user_input: str) -> dict:
        return {
            "user_input":   user_input,
            "session_id":   self.session_id,
            "user_id":      self.user_id,
            "blocked":      False,
            "response":     "",
            "metrics":      {},
            "selected_agent": None,
            "agent_result": {},
        }

    def _init_rag(self):
        try:
            from ..RAG.index import ensure_index
            from ..RAG.retriever import create_retriever
            vector_store = ensure_index()
            self.retriever = create_retriever(vector_store)
            print("✅ RAG system ready")
        except Exception as e:
            self.logger.log_warning(f"RAG init skipped: {e}")
            print(f"⚠️  RAG unavailable: {e}")

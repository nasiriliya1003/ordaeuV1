# ORDAEU: Self-Improving Multi-Agent Architecture for Financial Assistants

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
cp .env.example .env
# Edit .env: set OPENAI_API_KEY=your_key

# 4. (Optional) Add PDF documents for RAG
# Drop PDF files into: src/docs/

# 5. Launch the web interface  ← recommended
python server.py
# Then open: http://localhost:5000

# 6. Or use the CLI
python src/main.py
```

---

# Run experiments (n=5 per test case)
python experiments/run_all.py

# Generate paper tables
python experiments/analyze.py

# Run tests
pytest tests/ -v

## Web Interface

`server.py` starts a Flask server on port 5000 serving `ui/chat.html`.

Features:
- Agent (ORDAEU) and human icons on every message
- Three-dot processing animation while the backend runs
- Spinning ring + cycling status text while the LLM reasons
- Gold-highlighted dollar amounts and percentages
- 🔴 🟡 ✅ alert lines auto-styled in responses
- Quick-action buttons for common flows
- Session status bar showing logged-in user

---

## Architecture: ORDAEU Control Loop

```
User Input
    │
    ▼
┌─────────────────────────────────────────────┐
│  1. OBSERVE  – load profile, history, docs  │
│  2. REASON   – guardrail + intent routing   │
│  3. DECIDE   – build agent context          │
│  4. ACT      – invoke specialized agent     │
│  5. EVALUATE – Critic computes 5 metrics    │
│  6. UPDATE   – persist memory + adapt       │
└─────────────────────────────────────────────┘
    │
    ▼
Response → UI
```

## Six Specialized Agents

| Agent | Responsibility |
|-------|---------------|
| Registration | Deterministic state machine — no LLM, no infinite loops |
| Financial Planner | Budgets, debt, savings, loan calculations |
| Market Research | Affordability checks, purchase guidance |
| Monitor | Financial health scores, alerts, goal tracking |
| Critic | Computes 5 evaluation metrics per cycle |
| Guardrail | Input validation, injection prevention |

## Three-Tier Memory

| Tier | Storage | Scope |
|------|---------|-------|
| Ephemeral | Python dict | Single turn |
| Short-Term | deque(50) | Session |
| Long-Term | SQLite + ChromaDB | Persistent |

## Project Structure

```
ordaeu/
├── server.py               ← Flask web server (start here)
├── ui/chat.html            ← Beautiful web chat interface
├── config/config.yaml      ← All thresholds and settings
├── src/
│   ├── agents/             ← 6 specialized agents
│   ├── memory/             ← 3-tier memory
│   ├── orchestrator/       ← ORDAEU control loop
│   ├── adaptation/         ← Triggers + corrective actions
│   ├── tools/              ← Pure financial calculation tools
│   ├── RAG/                ← ChromaDB indexer + cached retriever
│   └── utils/              ← LLM factory, logger, config
├── src/docs/               ← PUT YOUR PDF DOCUMENTS HERE
├── tests/                  ← TC001–TC005
└── data/                   ← SQLite DB + ChromaDB (auto-created)
```

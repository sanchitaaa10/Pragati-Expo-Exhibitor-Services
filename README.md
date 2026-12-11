# 103 Pragati Expo Exhibitor Services: Is Agentic RAG Worth It?

**Course:** LLMs, RAG & Agentic AI (B.Tech CSE 2024–28, ITM Skills University / School of Future Tech)  
**Industry:** Events — Trade Fair Management (`CO3`)  
**Scale:** `4,000` Exhibitors | `500`-Query Benchmark | `60,000` Queries / Fair Month  

---

## Project Overview

Pragati Expo's helpdesk answers `60,000` exhibitor questions every fair month about stall rules, power load, badges, logistics, invoices, and live hall schedules.

- **Classic RAG** only searches static PDF rulebooks (`Rs. 0.40/query`, `2.575 s` avg). It fails on live SQL invoices (`20%` acc) and today's schedule (`15%` acc), creating `22,050` wrong answers per month (`Rs. 6,61,500` in human staff escalations at `Rs. 30` each).
- **Agentic RAG** adds a **Router**, **Retrieval Tool**, **Evidence Grader**, **Query Rewriter**, **Read-Only SQL Tool**, and **Live Schedule API**. Overall accuracy jumps from **`63.25%` to `87.95%` (`+24.70 pp`)**, cutting monthly total cost from **`Rs. 6,85,500` to `Rs. 2,78,400`** — saving **`Rs. 4,07,100` (`Rs. 4.071 lakh`) per month**.
- **Selective Hybrid Design (Variant B, no separate router fee):** Keeps Simple Rule Lookups (`50%` of traffic) on fast Classic RAG and routes the rest to Agentic RAG, lowering monthly cost further to **`Rs. 2,72,400`** (`4.875 s` avg latency, `87.45%` accuracy).

---

## Key Results at a Glance

| Architecture | Accuracy | Avg Latency | Monthly AI Gen | Wrong Queries | Human Escalation (`Rs. 30`) | Total Monthly Cost |
|---|---:|---:|---:|---:|---:|---:|
| Classic RAG | 63.25% | **2.575 s** | Rs. 24,000 | 22,050 | Rs. 6,61,500 | **Rs. 6,85,500** (`Rs. 6.855 lakh`) |
| Full Agentic RAG | **87.95%** | 6.625 s | Rs. 61,500 | **7,230** | **Rs. 2,16,900** | **Rs. 2,78,400** (`Rs. 2.784 lakh`) |
| Selective Variant A (Router on all) | 86.75% | 5.325 s | Rs. 60,000 | 7,950 | Rs. 2,38,500 | **Rs. 2,98,500** (`Rs. 2.985 lakh`) |
| Selective Variant A (No separate router fee) | 86.75% | 4.825 s | Rs. 45,000 | 7,950 | Rs. 2,38,500 | **Rs. 2,83,500** (`Rs. 2.835 lakh`) |
| Selective Variant B (No separate router fee) | 87.45% | 4.875 s | Rs. 46,500 | 7,530 | Rs. 2,25,900 | **Rs. 2,72,400** (`Rs. 2.724 lakh`) |
| Selective Variant B (With separate router fee) | 87.45% | 5.375 s | Rs. 61,500 | 7,530 | Rs. 2,25,900 | **Rs. 2,87,400** (`Rs. 2.874 lakh`) |

---

## Per-Query-Type Breakdown (500-Query Benchmark)

| Query Type | Share | Classic Acc | Agentic Acc | Gain (`pp`) | Extra LLM Calls | Net Value / Query |
|---|---:|---:|---:|---:|---:|---:|
| Simple rule lookup | 50% | 90% | 91% | +1 pp | 2 | **-Rs. 0.20** |
| Needs invoice / account data | 15% | 20% | 85% | +65 pp | 3 | **+Rs. 18.75** |
| Live schedule | 10% | 15% | 88% | +73 pp | 2 | **+Rs. 21.40** |
| Multi-part (rules + account data) | 15% | 45% | 78% | +33 pp | 5 | **+Rs. 8.65** |
| Out of scope / small talk | 10% | 70% | 92% | +22 pp | 1 | **+Rs. 6.35** |

---

## Architecture & Safety Features

1. **6 Agentic Components (`agentic_rag/`):**
   - **Router** (`llm.py`) — Classifies intent into `simple_rule`, `invoice`, `schedule`, `multi_part`, or `small_talk`.
   - **Retrieval Tool** (`rules_kb.py`) — TF-IDF cosine search over static Pragati Expo exhibitor rules.
   - **Evidence Grader** (`llm.py`) — Checks `PASS` / `FAIL` before generating an answer.
   - **Query Rewriter** (`llm.py`) — Expands failed queries with manual keywords (`max_retries = 2`).
   - **Read-Only SQL Tool** (`invoice_db.py`) — Uses `PRAGMA query_only = ON`, regex validation (`EXH-XXXX`), and parameterized SQL (`WHERE exhibitor_id = ?`) to block SQL injection.
   - **Live Schedule API Tool** (`schedule_api.py`) — `2.0 s` timeout with TTL cache and stale-cache fallback.

2. **Loop Control & Bilingual Escalation (`pipeline.py`, `loop_control_spec.md`):**
   - Hard caps: `max_retries = 2` (`3` attempts max), `15.0 s` latency cap, `Rs. 3.00` cost cap, `2.0 s` API timeout.
   - Never hallucinates when evidence is missing — stops, creates Priority Ticket `PE-XXXXXX` (`15`-min SLA), outputs **English + Hindi** escalation messages, and generates a structured staff handoff summary.

3. **100% Offline-First:**
   - Runs completely offline using `MockExpoLLM` (no paid API key required).
   - Includes an optional `AnthropicLLM` wrapper in `agentic_rag/llm.py` if you ever set `ANTHROPIC_API_KEY`.

---

## Quick Start

```bash
# 1. Clone and enter the repository
git clone https://github.com/sanchitaaa10/Pragati-Expo-Exhibitor-Services.git
cd Pragati-Expo-Exhibitor-Services

# 2. Create virtual environment and install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Run unit & pipeline tests (9 tests)
pytest -v

# 4. Run 500-trial Monte Carlo simulation (60,000 queries/month)
python simulate.py

# 5. Launch the interactive HTML dashboard (http://localhost:8000)
python dashboard/server.py
```

### Interactive Dashboard (`dashboard/`)
- **Minimal Web UI (`dashboard/index.html` + `dashboard/server.py`):** Adjust monthly volume, escalation cost, LLM costs, and router latency with live sliders; compare Selective Variant A vs B; and test **Classic RAG vs Agentic RAG** live using one-click sample pills or custom questions.
- *(Optional Streamlit UI is also available via `streamlit run dashboard/app.py`.)*

---

## Visuals & Diagrams Preview

| Architecture Diagrams (`diagrams/`) | Analysis Charts (`charts/`) |
|---|---|
| `classic_flow.png` / `.svg` / `.mmd` | `accuracy_by_query_type.png` |
| `agentic_flow.png` / `.svg` / `.mmd` | `latency_by_query_type.png` |
| `selective_router_flow.png` / `.svg` / `.mmd` | `net_value_per_query.png` |
| `retry_state_machine.png` / `.svg` / `.mmd` | `monthly_cost_stacked.png` |
| | `designs_comparison.png` |
| | `sensitivity_tornado.png` |

---

## Deliverable Coverage Matrix

| Task | Requirement | Deliverable File(s) |
|---|---|---|
| **123.1** | 6 Agentic RAG components + diagrams | `agentic_rag/`, `diagrams/`, `scripts/generate_diagrams.py` |
| **123.2** | Overall comparison & monthly math | `analysis/calc.py`, `analysis/test_calc.py`, `simulate.py` |
| **123.3** | Where the gain comes from (Net Value) | `charts/net_value_per_query.png`, `analysis/calc.py` |
| **123.4** | Selective Hybrid Design (Variant A & B) | `cost_benefit_model.xlsx`, `charts/designs_comparison.png`, `dashboard/` |
| **123.5** | Loop control, caps & EN/HI escalation | `loop_control_spec.md`, `agentic_rag/pipeline.py`, `diagrams/retry_state_machine.png` |
| **Report & Viva** | Easy-English report, slides & viva Q&A | `Pragati_Expo_Agentic_RAG_Report.docx`, `Pragati_Expo_Agentic_RAG_Report.pdf`, `Pragati_Expo_Presentation.pptx`, `viva_guide.md` |

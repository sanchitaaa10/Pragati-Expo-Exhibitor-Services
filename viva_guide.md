# Viva & Presentation Cheat Sheet (`viva_guide.md`)

> **How to use this sheet:** Read these 10 short Q&As before your viva or class presentation. Every answer is 2 simple lines you can speak aloud naturally.

### 1. What is the main difference between Classic RAG and Agentic RAG?
**Answer:** Classic RAG only searches static PDF rulebooks and makes one LLM call (`Rs. 0.40`), so it fails on live invoices and today's schedule. Agentic RAG adds a Router, SQL/API tools, an Evidence Grader, and Query Rewriting, boosting overall accuracy from **63.25% to 87.95%**.

### 2. Why is Agentic RAG worth the higher generation cost?
**Answer:** Even though Agentic generation costs **Rs. 61,500/month** vs Classic's **Rs. 24,000/month**, it cuts wrong answers from **22,050 to 7,230**. Because every wrong answer costs **Rs. 30** for human staff escalation, Agentic RAG saves **Rs. 4,07,100 per month** (`Rs. 4.071 lakh`).

### 3. Which query types benefit the most from Agentic RAG, and why?
**Answer:** **Live schedule** (`+73 pp`, net value `+Rs. 21.40/query`) and **Invoice/Account** (`+65 pp`, net value `+Rs. 18.75/query`) gain the most. Static PDFs cannot see live hall timings or SQL billing tables, so Classic RAG fails 80–85% of the time on them.

### 4. Why does Agentic RAG lose money on Simple Rule Lookups?
**Answer:** Classic RAG already gets **90%** accuracy on simple rule lookups, and Agentic only reaches **91%** (`+1 pp`). That tiny gain saves `Rs. 0.30` in escalation, but the 2 extra LLM calls cost `Rs. 0.50`, giving a net loss of **-Rs. 0.20 per query** and adding **3.5 seconds** of wait time.

### 5. What is a Router, and what is the difference between Selective Variant A and Variant B?
**Answer:** A **Router** is a traffic-police step that checks a question's type first—for example, sending *"extra power cost"* to Classic RAG and *"invoice EXH-1088"* to Agentic RAG. **Variant A** routes small talk to a polite decline (`86.75%` acc, `Rs. 2,98,500/month` with router fee on all), while **Variant B** sends only simple rules to Classic and everything else to Agentic (`87.45%` acc, `Rs. 2,72,400/month` without a separate router fee).

### 6. Which design is the cheapest, fastest, and most accurate overall?
**Answer:** **Classic RAG** is fastest (`2.575 s`) and cheapest on LLM bills, but **most expensive overall** (`Rs. 6,85,500/month`). **Full Agentic** is most accurate (`87.95%`), while **Selective Variant B (no separate router fee)** is the **cheapest overall** (`Rs. 2,72,400/month`) and much faster (`4.875 s`) than Full Agentic (`6.625 s`).

### 7. What is a Document/Evidence Grader?
**Answer:** An **Evidence Grader** is a quality-check step that verifies whether the retrieved rules, SQL row, or schedule actually answer the exhibitor's question before replying. For example, if a search returns fire-safety rules for a truck-timing question, the Grader says `FAIL` and triggers a rewrite.

### 8. How do you protect the SQL Invoice tool from hacking or data leaks?
**Answer:** We open SQLite in **read-only mode** (`PRAGMA query_only = ON`), validate the exhibitor ID format (`EXH-XXXX`), and use **parameterized SQL** (`WHERE exhibitor_id = ?`) instead of string concatenation. That blocks SQL injection like `EXH-1088; DROP TABLE invoices;--`.

### 9. What happens if the Live Schedule API goes down during the expo?
**Answer:** The tool has a **2.0-second timeout** and a local TTL cache. If the live API times out, it returns the last cached hall schedule clearly marked as a cached fallback; if no cache exists, it escalates to human staff immediately.

### 10. How does Loop Control prevent infinite retries and hallucinations?
**Answer:** We cap retries at `max_retries = 2` (3 attempts max), latency at `15.0 s`, and cost at `Rs. 3.00`. If all 3 attempts fail or any cap is hit, the agent stops immediately without guessing, creates a `PE-XXXXXX` ticket with a **15-minute SLA**, and sends an English + Hindi escalation message.

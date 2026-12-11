# Task 123.5 — Loop Control Specification (Pragati Expo Helpdesk)

> **Why Loop Control Matters:** If an AI agent keeps retrying a failing search forever, it wastes money, makes exhibitors wait too long, and might start guessing wrong answers. Loop control sets strict safety limits.

## 1. Hard Caps & Parameters
| Parameter | Value | Simple Meaning (Pragati Expo Example) |
|---|---:|---|
| `max_retries` | **2** | At most **3 total attempts** (1 initial try + 2 rewritten retries). |
| `MAX_LATENCY_S` | **15.0 s** | Stop immediately if total wait time hits 15 seconds so the exhibitor is not stuck. |
| `MAX_COST_INR` | **Rs. 3.00** | Stop immediately if LLM calls reach Rs. 3.00 on a single question. |
| `API_TIMEOUT_S` | **2.0 s** | Live Schedule API must reply within 2 seconds, else use cached data or escalate. |
| `SLA_MINUTES` | **15 min** | Human helpdesk officer contacts the exhibitor within 15 minutes of escalation. |

## 2. What Happens After 2 Failed Retries (or Any Cap Hit)
1. **Stop immediately** — do not make a 4th attempt.
2. **Never guess or hallucinate** — never invent stall heights, power fees, or invoice numbers.
3. **Create a Priority Ticket** (`PE-XXXXXX`) with a **15-minute SLA**.
4. **Send Bilingual Escalation Message** (English + Hindi) to the exhibitor.
5. **Send Staff Handoff Summary** (original query, detected route, attempts made, failure reason, and tools tried) to the human helpdesk queue so staff do not repeat the same work.

## 3. Exact Bilingual Escalation Messages
- **English:**  
  *"I could not verify a complete answer from our records right now, and I will not guess. I have created priority support ticket PE-XXXXXX. A Pragati Expo helpdesk officer will call or message you within 15 minutes."*
- **Hindi:**  
  *"मैं अभी हमारे रिकॉर्ड से पूरा और पक्का उत्तर सत्यापित नहीं कर पाया हूँ, और मैं अनुमान नहीं लगाऊँगा। मैंने आपका प्राथमिकता सहायता टिकट PE-XXXXXX बना दिया है। प्रगति एक्सपो हेल्पडेस्क अधिकारी 15 मिनट के भीतर आपसे संपर्क करेंगे।"*

## 4. Tool Failure Handling
- **SQL Invoice Tool:** Rejects any non-`EXH-XXXX` ID (blocks SQL injection), runs in `PRAGMA query_only = ON`, and asks for a valid ID or escalates if missing.
- **Live Schedule API:** Uses a `2.0 s` timeout. If the API is slow or down, it falls back to the last cached schedule (labeled *"cached fallback"*). If no cache exists, it escalates immediately.

## 5. Simple Pseudocode
```python
for attempt in range(1, MAX_RETRIES + 2):   # attempts 1, 2, 3
    if elapsed_time >= 15.0 or cost >= 3.00:
        return escalate(reason="Hard cap reached")
    evidence = run_tools(route, current_query, timeout=2.0)
    if grader_passes(query, evidence):
        return generate_verified_answer(query, evidence)
    if attempt <= MAX_RETRIES:
        current_query = rewrite_query(current_query, attempt)
return escalate(reason="Exhausted 2 retries without verified evidence")
```

## 6. Worked Failing-Query Example
- **Query:** *"Can I bring a live elephant mascot into Hall 99?"*
- **Attempt 1:** Router sends to `simple_rule` -> Rules search finds 0 matching docs -> Grader: `FAIL` -> Rewriter adds *"pragati expo exhibitor manual rules"*.
- **Attempt 2:** Rules search finds 0 matching docs -> Grader: `FAIL` -> Rewriter adds *"stall power badge logistics guidelines"*.
- **Attempt 3:** Rules search finds 0 matching docs -> Grader: `FAIL` -> `max_retries = 2` reached.
- **Result:** System stops without guessing, creates ticket `PE-XXXXXX`, sends English + Hindi message with 15-min SLA, and attaches the 3-attempt trace for staff.

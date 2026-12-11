"""Agentic RAG state machine with Router, Tools, Grader, Rewriter, and Loop Control."""

from dataclasses import dataclass, field
import time
import uuid
from typing import List

from agentic_rag.invoice_db import ReadOnlyInvoiceDB
from agentic_rag.llm import BaseExpoLLM, MockExpoLLM
from agentic_rag.rules_kb import RulesKnowledgeBase
from agentic_rag.schedule_api import LiveScheduleAPI


MAX_RETRIES = 2           # max 3 attempts total (initial + 2 retries)
MAX_LATENCY_S = 15.0        # hard latency cap
MAX_COST_INR = 3.00         # hard cost cap per query
API_TIMEOUT_S = 2.0         # live schedule API timeout
SLA_MINUTES = 15


def build_escalation_messages(ticket_id: str) -> dict:
    """Return exact English and Hindi escalation messages with Ticket ID and 15-min SLA."""
    en = (
        f"I could not verify a complete answer from our records right now, and I will not guess. "
        f"I have created priority support ticket {ticket_id}. "
        f"A Pragati Expo helpdesk officer will call or message you within {SLA_MINUTES} minutes."
    )
    hi = (
        f"मैं अभी हमारे रिकॉर्ड से पूरा और पक्का उत्तर सत्यापित नहीं कर पाया हूँ, और मैं अनुमान नहीं लगाऊँगा। "
        f"मैंने आपका प्राथमिकता सहायता टिकट {ticket_id} बना दिया है। "
        f"प्रगति एक्सपो हेल्पडेस्क अधिकारी {SLA_MINUTES} मिनट के भीतर आपसे संपर्क करेंगे।"
    )
    return {"en": en, "hi": hi}


@dataclass
class QueryResult:
    query: str
    route: str
    answer: str
    escalated: bool
    ticket_id: str | None = None
    escalation_en: str = ""
    escalation_hi: str = ""
    handoff_summary: dict = field(default_factory=dict)
    attempts: int = 1
    llm_calls: int = 1
    cost_inr: float = 0.40
    latency_s: float = 0.0
    trace: List[str] = field(default_factory=list)


class AgenticRAG:
    """State-machine Agentic RAG with safe tools and strict loop-control caps."""

    def __init__(
        self,
        kb: RulesKnowledgeBase | None = None,
        invoice_db: ReadOnlyInvoiceDB | None = None,
        schedule_api: LiveScheduleAPI | None = None,
        llm: BaseExpoLLM | None = None,
    ):
        self.kb = kb or RulesKnowledgeBase()
        self.invoice_db = invoice_db or ReadOnlyInvoiceDB()
        self.schedule_api = schedule_api or LiveScheduleAPI(timeout_s=API_TIMEOUT_S)
        self.llm = llm or MockExpoLLM()

    def _escalate(
        self,
        query: str,
        route: str,
        reason: str,
        attempts: int,
        llm_calls: int,
        cost_inr: float,
        start_t: float,
        trace: List[str],
    ) -> QueryResult:
        ticket_id = f"PE-{uuid.uuid4().hex[:6].upper()}"
        msgs = build_escalation_messages(ticket_id)
        trace.append(f"ESCALATE ({reason}) -> Ticket {ticket_id}")
        handoff = {
            "ticket_id": ticket_id,
            "sla_minutes": SLA_MINUTES,
            "original_query": query,
            "detected_route": route,
            "attempts_made": attempts,
            "failure_reason": reason,
            "tools_tried": list(trace),
        }
        return QueryResult(
            query=query,
            route=route,
            answer=msgs["en"],
            escalated=True,
            ticket_id=ticket_id,
            escalation_en=msgs["en"],
            escalation_hi=msgs["hi"],
            handoff_summary=handoff,
            attempts=attempts,
            llm_calls=llm_calls,
            cost_inr=round(cost_inr, 2),
            latency_s=round(time.perf_counter() - start_t, 4),
            trace=trace,
        )

    def answer(self, query: str) -> QueryResult:
        t0 = time.perf_counter()
        trace: List[str] = []
        llm_calls = 1
        cost = 0.40  # Base call

        # 1. Router
        route = self.llm.route(query)
        llm_calls += 1
        cost += 0.25
        trace.append(f"ROUTE -> {route}")

        # Polite decline for small talk / out-of-scope
        if route == "small_talk":
            ans = (
                "Hello! I am the Pragati Expo Exhibitor Helpdesk assistant. "
                "I can help with stall rules, power load, badges, invoices, and live hall schedules."
            )
            trace.append("RESPOND -> Polite scope guidance")
            return QueryResult(
                query=query,
                route=route,
                answer=ans,
                escalated=False,
                attempts=1,
                llm_calls=llm_calls,
                cost_inr=round(cost, 2),
                latency_s=round(time.perf_counter() - t0, 4),
                trace=trace,
            )

        current_query = query
        for attempt in range(1, MAX_RETRIES + 2):
            # Enforce hard caps before starting an attempt
            elapsed = time.perf_counter() - t0
            if elapsed >= MAX_LATENCY_S:
                return self._escalate(
                    query, route, "Latency cap (15.0 s) reached", attempt - 1, llm_calls, cost, t0, trace
                )
            if cost >= MAX_COST_INR:
                return self._escalate(
                    query, route, "Cost cap (Rs. 3.00) reached", attempt - 1, llm_calls, cost, t0, trace
                )

            evidence_parts: List[str] = []

            # 2. Tool execution by route
            if route in ("simple_rule", "multi_part"):
                docs = self.kb.search(current_query, top_k=2)
                if docs:
                    for d in docs:
                        evidence_parts.append(f"[Rule: {d['title']}] {d['text']}")
                    trace.append(f"RETRIEVE_RULES (attempt {attempt}) -> {len(docs)} doc(s)")
                else:
                    trace.append(f"RETRIEVE_RULES (attempt {attempt}) -> 0 docs")

            if route in ("invoice", "multi_part"):
                exh_id = self.invoice_db.extract_exhibitor_id(query)
                if not exh_id:
                    return self._escalate(
                        query, route, "Missing Exhibitor ID (EXH-XXXX)", attempt, llm_calls, cost, t0, trace
                    )
                try:
                    inv = self.invoice_db.get_invoice(exh_id)
                except ValueError as exc:
                    return self._escalate(query, route, str(exc), attempt, llm_calls, cost, t0, trace)
                if inv:
                    evidence_parts.append(
                        f"[Invoice {inv['exhibitor_id']}] {inv['company_name']} ({inv['stall_no']}): "
                        f"Total Rs. {inv['total_amount']:,.0f}, Paid Rs. {inv['paid_amount']:,.0f}, "
                        f"Balance Due Rs. {inv['balance_due']:,.0f}, Status: {inv['status']} (Due {inv['due_date']})."
                    )
                    trace.append(f"SQL_INVOICE -> {exh_id} ({inv['status']})")
                else:
                    return self._escalate(
                        query, route, f"Invoice {exh_id} not found", attempt, llm_calls, cost, t0, trace
                    )

            if route == "schedule":
                try:
                    sched = self.schedule_api.fetch_hall_schedule(current_query)
                    d = sched["data"]
                    note = " (cached fallback)" if sched["stale"] else ""
                    evidence_parts.append(
                        f"[Live Schedule{note}] {d['hall']} ({d['gate']}): {d['open_time']}, "
                        f"Status: {d['status']}, Next: {d['next_session']}."
                    )
                    trace.append(f"SCHEDULE_API -> {d['hall']} ({sched['source']})")
                except TimeoutError as exc:
                    return self._escalate(query, route, str(exc), attempt, llm_calls, cost, t0, trace)

            combined_evidence = "\n".join(evidence_parts) if evidence_parts else "NO_EVIDENCE"

            # 3. Document / Evidence Grader
            is_relevant = self.llm.grade(query, combined_evidence)
            llm_calls += 1
            cost += 0.25
            trace.append(f"GRADE (attempt {attempt}) -> {'PASS' if is_relevant else 'FAIL'}")

            if is_relevant:
                final_ans = self.llm.generate(query, combined_evidence)
                trace.append("GENERATE -> Verified answer")
                return QueryResult(
                    query=query,
                    route=route,
                    answer=final_ans,
                    escalated=False,
                    attempts=attempt,
                    llm_calls=llm_calls,
                    cost_inr=round(cost, 2),
                    latency_s=round(time.perf_counter() - t0, 4),
                    trace=trace,
                )

            # 4. Query Rewriter (if retries remain)
            if attempt <= MAX_RETRIES:
                if cost + 0.25 > MAX_COST_INR:
                    return self._escalate(
                        query, route, "Cost cap (Rs. 3.00) reached before rewrite", attempt, llm_calls, cost, t0, trace
                    )
                current_query = self.llm.rewrite(current_query, attempt)
                llm_calls += 1
                cost += 0.25
                trace.append(f"REWRITE (attempt {attempt}) -> {current_query}")

        # Exhausted max_retries = 2 (3 attempts)
        return self._escalate(
            query,
            route,
            f"Exhausted max_retries={MAX_RETRIES} (3 attempts) without verified evidence",
            MAX_RETRIES + 1,
            llm_calls,
            cost,
            t0,
            trace,
        )

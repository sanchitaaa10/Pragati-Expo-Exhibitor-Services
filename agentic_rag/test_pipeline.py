"""Tests for ClassicRAG, AgenticRAG, SQL injection guard, schedule fallback, and loop control."""

import pytest

from agentic_rag.classic_rag import ClassicRAG
from agentic_rag.invoice_db import ReadOnlyInvoiceDB
from agentic_rag.pipeline import AgenticRAG
from agentic_rag.schedule_api import LiveScheduleAPI


def test_simple_rule_lookup():
    agent = AgenticRAG()
    res = agent.answer("What is the extra power load cost per kW?")
    assert not res.escalated
    assert res.route == "simple_rule"
    assert "3,500" in res.answer


def test_invoice_lookup_and_classic_failure():
    classic = ClassicRAG()
    c_res = classic.answer("What is the balance due on invoice EXH-1088?")
    assert "28,000" not in c_res.answer

    agent = AgenticRAG()
    a_res = agent.answer("What is the balance due on invoice EXH-1088?")
    assert not a_res.escalated
    assert a_res.route == "invoice"
    assert "28,000" in a_res.answer
    assert "GreenVolt Solar" in a_res.answer


def test_sql_injection_blocked():
    db = ReadOnlyInvoiceDB()
    with pytest.raises(ValueError):
        db.get_invoice("EXH-1088; DROP TABLE invoices;--")
    assert db.get_invoice("EXH-1088")["company_name"] == "GreenVolt Solar LLP"


def test_live_schedule_and_cache_fallback():
    api = LiveScheduleAPI(timeout_s=2.0)
    agent = AgenticRAG(schedule_api=api)

    # First call populates cache
    res1 = agent.answer("What is the live schedule for Hall 4 today?")
    assert not res1.escalated
    assert "Clean Energy" in res1.answer

    # Simulate outage -> falls back to stale cache cleanly
    api.simulate_outage = True
    res2 = agent.answer("What is the live schedule for Hall 4 today?")
    assert not res2.escalated
    assert "cached fallback" in res2.answer


def test_loop_control_escalation_english_and_hindi():
    agent = AgenticRAG()
    # Unanswerable rule query triggers 2 retries (3 attempts) and escalates
    res = agent.answer("Can I bring a live elephant mascot into Hall 99?")
    assert res.escalated
    assert res.attempts == 3
    assert res.ticket_id.startswith("PE-")
    assert "15 minutes" in res.escalation_en
    assert "15 मिनट" in res.escalation_hi
    assert res.handoff_summary["ticket_id"] == res.ticket_id

"""LLM abstraction: offline MockExpoLLM (deterministic) + optional AnthropicLLM."""

import json
import os
import urllib.request
from typing import Dict


class BaseExpoLLM:
    """Minimal interface for routing, grading, rewriting, and answering."""

    def route(self, query: str) -> str:
        raise NotImplementedError

    def grade(self, query: str, evidence: str) -> bool:
        raise NotImplementedError

    def rewrite(self, query: str, attempt: int) -> str:
        raise NotImplementedError

    def generate(self, query: str, evidence: str) -> str:
        raise NotImplementedError


class MockExpoLLM(BaseExpoLLM):
    """Fast, offline, deterministic LLM for Pragati Expo demos and tests."""

    def route(self, query: str) -> str:
        q = query.lower()
        has_invoice = any(
            k in q for k in ("invoice", "bill", "payment", "gst", "due", "paid", "exh-", "account", "refund")
        )
        has_schedule = any(
            k in q for k in ("schedule", "timing", "keynote", "stage", "today", "session", "open time", "opening")
        )
        has_rule = any(
            k in q
            for k in (
                "stall", "power", "load", "kw", "badge", "pass", "height", "fire",
                "setup", "dismantle", "logistics", "truck", "forklift", "wifi", "rule",
                "allowed", "bring", "mascot",
            )
        )
        if any(k in q for k in ("hello", "hi ", "hey", "weather", "joke", "cricket", "food near")):
            if not (has_invoice or has_schedule or has_rule):
                return "small_talk"
        if has_invoice and has_rule:
            return "multi_part"
        if has_invoice:
            return "invoice"
        if has_schedule:
            return "schedule"
        if has_rule:
            return "simple_rule"
        return "small_talk"

    def grade(self, query: str, evidence: str) -> bool:
        if not evidence or "NO_EVIDENCE" in evidence:
            return False
        stop = {"what", "when", "where", "which", "this", "that", "with", "from", "into", "about", "there"}
        q_words = {
            w.strip("?.,!") for w in query.lower().split()
            if len(w.strip("?.,!")) > 3 and w.strip("?.,!") not in stop
        }
        ev_lower = evidence.lower()
        matches = sum(1 for w in q_words if w in ev_lower)
        needed = 1 if len(q_words) <= 1 else 2
        return matches >= needed

    def rewrite(self, query: str, attempt: int) -> str:
        expansions = {
            1: f"{query} pragati expo exhibitor manual rules",
            2: f"{query} stall power badge logistics guidelines",
        }
        return expansions.get(attempt, query)

    def generate(self, query: str, evidence: str) -> str:
        if not evidence or "NO_EVIDENCE" in evidence:
            return "I could not find verified information for your question."
        return f"Based on Pragati Expo records:\n{evidence}"


class AnthropicLLM(BaseExpoLLM):
    """Optional live Claude wrapper (falls back to MockExpoLLM if no API key)."""

    def __init__(self, api_key: str | None = None, model: str = "claude-3-5-haiku-latest"):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.model = model
        self._fallback = MockExpoLLM()

    def _call(self, system_prompt: str, user_prompt: str) -> str:
        if not self.api_key:
            return ""
        payload = json.dumps(
            {
                "model": self.model,
                "max_tokens": 256,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=payload,
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data: Dict = json.loads(resp.read().decode("utf-8"))
            return data["content"][0]["text"].strip()

    def route(self, query: str) -> str:
        if not self.api_key:
            return self._fallback.route(query)
        out = self._call(
            "Classify into one of: simple_rule, invoice, schedule, multi_part, small_talk. Reply with only the label.",
            query,
        ).lower()
        valid = {"simple_rule", "invoice", "schedule", "multi_part", "small_talk"}
        return out if out in valid else self._fallback.route(query)

    def grade(self, query: str, evidence: str) -> bool:
        if not self.api_key:
            return self._fallback.grade(query, evidence)
        out = self._call(
            "Does the evidence answer the query? Reply YES or NO only.",
            f"Query: {query}\nEvidence: {evidence}",
        )
        return out.upper().startswith("YES")

    def rewrite(self, query: str, attempt: int) -> str:
        if not self.api_key:
            return self._fallback.rewrite(query, attempt)
        return self._call(
            "Rewrite this exhibitor query with clearer keywords for Pragati Expo rules search.",
            query,
        )

    def generate(self, query: str, evidence: str) -> str:
        if not self.api_key:
            return self._fallback.generate(query, evidence)
        return self._call(
            "You are Pragati Expo Helpdesk. Answer in short, simple English using ONLY the evidence.",
            f"Query: {query}\nEvidence:\n{evidence}",
        )

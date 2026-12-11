"""Classic RAG baseline: static PDF rules search + 1 LLM call."""

from dataclasses import dataclass
import time

from agentic_rag.llm import BaseExpoLLM, MockExpoLLM
from agentic_rag.rules_kb import RulesKnowledgeBase


@dataclass
class ClassicResult:
    answer: str
    docs_used: list
    latency_s: float
    cost_inr: float


class ClassicRAG:
    """Searches only static rule documents and generates one answer."""

    def __init__(self, kb: RulesKnowledgeBase | None = None, llm: BaseExpoLLM | None = None):
        self.kb = kb or RulesKnowledgeBase()
        self.llm = llm or MockExpoLLM()

    def answer(self, query: str) -> ClassicResult:
        t0 = time.perf_counter()
        docs = self.kb.search(query, top_k=2)
        if not docs:
            ans = (
                "I could not find this in the static Pragati Expo rulebook. "
                "Please contact the exhibitor helpdesk."
            )
        else:
            evidence = "\n".join(f"- {d['title']}: {d['text']}" for d in docs)
            ans = self.llm.generate(query, evidence)
        elapsed = round(time.perf_counter() - t0, 4)
        return ClassicResult(answer=ans, docs_used=docs, latency_s=elapsed, cost_inr=0.40)

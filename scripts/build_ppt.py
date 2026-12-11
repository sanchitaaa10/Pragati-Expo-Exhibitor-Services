"""Build 12-slide presentation Pragati_Expo_Presentation.pptx with simple Speaker Notes."""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT_PPT = ROOT / "Pragati_Expo_Presentation.pptx"

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
DARK = RGBColor(0x0F, 0x17, 0x2A)
GRAY = RGBColor(0x47, 0x55, 0x69)


def _add_slide(prs, title_text, bullets, notes_text, image_rel=None):
    layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(layout)

    # Title box
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = NAVY

    # Body bullets
    body_w = Inches(5.6) if image_rel else Inches(12.0)
    bb = slide.shapes.add_textbox(Inches(0.6), Inches(1.25), body_w, Inches(5.6))
    btf = bb.text_frame
    btf.word_wrap = True
    for i, b in enumerate(bullets):
        para = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
        para.text = f"• {b}"
        para.font.size = Pt(15)
        para.font.color.rgb = DARK
        para.space_after = Pt(10)

    if image_rel:
        img_path = ROOT / image_rel
        if img_path.exists():
            slide.shapes.add_picture(str(img_path), Inches(6.4), Inches(1.3), width=Inches(6.3))

    # Speaker notes
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = notes_text


def build_ppt():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Cover
    _add_slide(
        prs,
        "103 Pragati Expo Exhibitor Services: Is Agentic RAG Worth It?",
        [
            "Course: LLMs, RAG & Agentic AI (B.Tech CSE 2024–28, ITM Skills University)",
            "Industry: Events — Trade Fair Management (CO3 Cost-Benefit Project)",
            "Scale: 4,000 Exhibitors | 60,000 Queries / Fair Month | 500-Query Benchmark",
            "Core Question: Should we pay more per LLM call to save huge human escalation costs?",
        ],
        "Good morning everyone. Today I am presenting our CO3 project on Pragati Expo Exhibitor Services. "
        "Pragati Expo handles 4,000 exhibitors and 60,000 helpdesk questions a month. We tested whether upgrading from Classic RAG to Agentic RAG is worth the extra cost.",
    )

    # Slide 2: Problem & Baseline
    _add_slide(
        prs,
        "The Problem: Why Classic RAG Fails on Live Expo Data",
        [
            "Classic RAG only searches static PDF rulebooks (Rs. 0.40/query, ~2.5 s).",
            "It works well for static rules (90% acc) but fails on live invoices (20%) & schedules (15%).",
            "Every wrong/unanswered query costs Rs. 30 for a human helpdesk officer.",
            "Result: 22,050 wrong queries/month = Rs. 6,85,500 total monthly cost (Rs. 6.855 lakh).",
        ],
        "Classic RAG is cheap per query — just 40 paise. But because it cannot read SQL invoices or today's hall schedule, "
        "it gets 36.75% of questions wrong. At Rs. 30 per human escalation, that costs Rs. 6.855 lakh every month.",
        "diagrams/classic_flow.png",
    )

    # Slide 3: Agentic RAG Architecture (Task 123.1)
    _add_slide(
        prs,
        "Task 123.1: 6 Agentic RAG Components",
        [
            "1. Router: Traffic-police LLM sending each question to the right tool.",
            "2. Retrieval Tool: Searches static exhibitor manual on demand.",
            "3. Evidence Grader: Checks if retrieved data actually answers the question.",
            "4. Query Rewriter: Rephrases failed queries (max 2 retries).",
            "5. Read-Only SQL Tool: Parameterized invoice lookup (blocks SQL injection).",
            "6. Live Schedule API: 2.0 s timeout, TTL cache, and stale-cache fallback.",
        ],
        "Our Agentic RAG adds six smart parts: a Router, a Rules search tool, an Evidence Grader, a Query Rewriter, "
        "a safe read-only SQL tool for invoices, and a Live Schedule API with a 2-second timeout and cache.",
        "diagrams/agentic_flow.png",
    )

    # Slide 4: Overall Comparison (Task 123.2)
    _add_slide(
        prs,
        "Task 123.2: Overall Comparison (60,000 Queries/Month)",
        [
            "Accuracy jumps from 63.25% (Classic) to 87.95% (Agentic) -> +24.70 pp.",
            "Average latency increases from 2.575 s to 6.625 s; avg extra LLM calls = 2.50.",
            "Generation cost rises from Rs. 24,000 to Rs. 61,500/month (Rs. 1.025/query).",
            "Wrong queries drop from 22,050 to 7,230 -> Escalation drops to Rs. 2,16,900.",
            "Total Monthly Cost: Rs. 6,85,500 -> Rs. 2,78,400 (Saves Rs. 4,07,100 / month!).",
        ],
        "When we add up all 60,000 monthly queries, Agentic RAG raises accuracy by nearly 25 percentage points. "
        "Even though LLM bills go up by Rs. 37,500, human escalations drop by over Rs. 4.44 lakh, giving a net saving of Rs. 4,07,100 per month.",
        "charts/monthly_cost_stacked.png",
    )

    # Slide 5: Accuracy & Latency by Query Type
    _add_slide(
        prs,
        "Accuracy & Latency Breakdown Across 5 Query Types",
        [
            "Live Schedule: 15% -> 88% (+73 pp) | Latency: 2.5 s -> 5.5 s.",
            "Invoice / Account: 20% -> 85% (+65 pp) | Latency: 2.5 s -> 7.5 s.",
            "Multi-part (Rules + Account): 45% -> 78% (+33 pp) | Latency: 3.0 s -> 11.0 s.",
            "Small Talk: 70% -> 92% (+22 pp) | Latency: 2.5 s -> 3.0 s.",
            "Simple Rules (50% share): 90% -> 91% (+1 pp) | Latency: 2.5 s -> 6.0 s.",
        ],
        "Looking at each category, Live Schedule and Invoice queries jump by 73 and 65 points. "
        "However, Simple Rule lookups—which are half of all traffic—barely improve at all, moving from 90% to 91%.",
        "charts/accuracy_by_query_type.png",
    )

    # Slide 6: Where the Gain Comes From (Task 123.3)
    _add_slide(
        prs,
        "Task 123.3: Net Value per Query (Where the Gain Comes From)",
        [
            "Live Schedule saves +Rs. 21.40/query net; Invoice saves +Rs. 18.75/query net.",
            "Multi-part saves +Rs. 8.65/query; Small talk saves +Rs. 6.35/query.",
            "Simple Rule Lookups LOSE -Rs. 0.20/query! (+1 pp = Rs. 0.30 saved vs Rs. 0.50 extra LLM cost).",
            "They also add +3.5 s of unnecessary waiting time for 50% of exhibitors.",
        ],
        "This chart shows the net rupee value per query. Simple rule lookups actually lose 20 paise per query on Agentic RAG "
        "and make exhibitors wait 3.5 seconds longer. That proves we should not use Agentic RAG blindly on every query.",
        "charts/net_value_per_query.png",
    )

    # Slide 7: Selective Design (Task 123.4)
    _add_slide(
        prs,
        "Task 123.4: Selective Hybrid Design (Variant A & Variant B)",
        [
            "Idea: Keep Simple Rules (50%) on fast Classic RAG; route complex queries to Agentic RAG.",
            "Variant A (Primary, router fee on all): 86.75% acc | 5.325 s | Rs. 2,98,500/month.",
            "Variant A (Alt, no separate router fee): 86.75% acc | 4.825 s | Rs. 2,83,500/month.",
            "Variant B (No separate router fee): 87.45% acc | 4.875 s | Rs. 2,72,400/month (CHEAPEST!).",
            "Router latency sensitivity (Var A): 4.825 s (0s) | 5.325 s (0.5s) | 5.825 s (1.0s).",
        ],
        "In Task 123.4, we tested two Selective Hybrid designs. Variant B—with no separate router charge—is the cheapest overall "
        "at Rs. 2,72,400 per month and cuts average latency down to 4.875 seconds.",
        "diagrams/selective_router_flow.png",
    )

    # Slide 8: Four Options Compared
    _add_slide(
        prs,
        "Honest Trade-Off: Accuracy vs Speed vs Total Cost",
        [
            "Fastest: Classic RAG (2.575 s), but highest total cost (Rs. 6,85,500/month).",
            "Most Accurate: Full Agentic RAG (87.95%), total cost Rs. 2,78,400/month.",
            "Cheapest Overall: Selective Variant B (Rs. 2,72,400/month, 87.45% acc, 4.875 s).",
            "Key Lesson: Paying Rs. 0.25/query for a separate LLM router on simple rules eats up the savings!",
        ],
        "To be completely honest about trade-offs: Classic is fastest, Full Agentic is most accurate, and Selective Variant B "
        "without a separate router fee is the cheapest overall.",
        "charts/designs_comparison.png",
    )

    # Slide 9: Loop Control (Task 123.5)
    _add_slide(
        prs,
        "Task 123.5: Loop Control, Safety Caps & Bilingual Escalation",
        [
            "Hard Caps: max_retries = 2 (3 attempts max), 15.0 s latency, Rs. 3.00 cost, 2.0 s API timeout.",
            "After 2 failed retries or cap hit: STOP immediately, NEVER guess or hallucinate.",
            "Create Priority Ticket PE-XXXXXX with a 15-minute SLA for human callback.",
            "Send clear English + Hindi escalation message + structured staff handoff summary.",
        ],
        "For safety, we cap retries at 2, latency at 15 seconds, and cost at Rs. 3 per query. If the agent still cannot verify an answer, "
        "it never guesses—it creates a ticket with a 15-minute SLA in both English and Hindi.",
        "diagrams/retry_state_machine.png",
    )

    # Slide 10: Sensitivity & 500-Trial Simulation
    _add_slide(
        prs,
        "Sensitivity Analysis & 500-Trial Monte Carlo Check",
        [
            "Simulated 500 fair months (60,000 queries each) in Python (simulate.py).",
            "Agentic RAG is cheaper than Classic RAG in 100% of simulated months.",
            "Biggest driver of savings: Monthly Query Volume and Staff Escalation Cost (Rs. 30).",
            "Even if escalation cost drops to Rs. 20/query, Agentic still saves over Rs. 2.5 lakh/month.",
        ],
        "We also ran a 500-month Monte Carlo simulation and sensitivity tornado. Agentic RAG beats Classic RAG in 100% of months, "
        "and monthly volume and escalation cost are the biggest drivers of savings.",
        "charts/sensitivity_tornado.png",
    )

    # Slide 11: Live Working System & Deliverables
    _add_slide(
        prs,
        "What We Built: Complete Working Software & Models",
        [
            "agentic_rag/: Working Python state machine (MockExpoLLM + optional AnthropicLLM).",
            "Safe Tools: TF-IDF rules search, read-only SQLite invoice DB, cached Schedule API.",
            "dashboard/app.py: Live Streamlit app with sliders + 'Try a Question' comparison tab.",
            "cost_benefit_model.xlsx: Live-formula Excel workbook + pytest suite + Report + Specs.",
        ],
        "This is not just a theoretical calculation—we built the complete working Python pipeline, a read-only SQLite database, "
        "a Streamlit interactive dashboard, a live-formula Excel model, and automated pytest checks.",
    )

    # Slide 12: Final Recommendation
    _add_slide(
        prs,
        "Final Recommendation for Pragati Expo",
        [
            "1. Deploy Selective Variant B (with zero-cost keyword/regex pre-filter) in production.",
            "2. Saves Rs. 4,13,100/month vs Classic RAG while keeping simple rules at 2.5 s.",
            "3. Enforce strict loop control (max_retries=2, 15s cap, Ticket PE-XXXXXX, 15-min SLA).",
            "4. Thank you! Ready for live demo and viva questions.",
        ],
        "In conclusion, we recommend deploying Selective Variant B with a lightweight pre-filter. It saves over Rs. 4.13 lakh every month, "
        "keeps simple rule answers fast, and protects exhibitors with strict loop control. Thank you, I am ready for your questions!",
    )

    prs.save(OUT_PPT)
    print(f"Saved presentation to {OUT_PPT}")


if __name__ == "__main__":
    build_ppt()

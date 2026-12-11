"""Build an ultra-simple, easy-to-understand 15-20 page report (DOCX + PDF) with diagrams & descriptions."""

from pathlib import Path
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis.calc import (
    compute_overall_comparison,
    compute_per_type_breakdown,
    compute_selective_designs,
    format_inr,
)

ROOT = Path(__file__).resolve().parent.parent
DOCX_OUT = ROOT / "Pragati_Expo_Agentic_RAG_Report.docx"
PDF_OUT = ROOT / "Pragati_Expo_Agentic_RAG_Report.pdf"

ASCII_CLASSIC = """[Exhibitor asks a question]
           |
           v
[Search static PDF rulebook only] ---> [1 AI call (Rs. 0.40, ~2.5 s)] ---> [Reply]
(Cannot check live invoices or today's schedule!)"""

ASCII_AGENTIC = """[Exhibitor asks a question]
           |
           v
   (1. Router = Receptionist)
    +-------------+---------------+---------------+
    |             |               |               |
    v             v               v               v
[2. PDF Rules] [5. SQL Bills] [6. Live API]  [Polite Reply]
    |             |               |
    +------+------+---------------+
           v
  (3. Grader = Quality Check)
    |                   |
  GOOD?               BAD? (Try up to 2 more times)
    |                   |
    v                   v
[Final Answer]   (4. Rewrite Question) ---> Search again
                        |
                 Still failing / Hit 15s or Rs.3 cap?
                        v
            [Call Human Staff: Ticket PE-XXXXXX + 15-min SLA]"""


def build_docx(pt_rows):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11.5)

    def h1(text):
        p = doc.add_heading(text, level=1)
        p.runs[0].font.color.rgb = RGBColor(0x16, 0x58, 0x7B)

    def h2(text):
        p = doc.add_heading(text, level=2)
        p.runs[0].font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    def p_text(text):
        p = doc.add_paragraph(text)
        p.paragraph_format.space_after = Pt(6)
        return p

    def bullet(lead, body):
        p = doc.add_paragraph(style="List Bullet")
        r1 = p.add_run(lead + " ")
        r1.bold = True
        p.add_run(body)

    def add_table(headers, rows):
        tbl = doc.add_table(rows=1, cols=len(headers))
        tbl.style = "Light Grid Accent 1"
        for i, h in enumerate(headers):
            tbl.rows[0].cells[i].text = h
        for r in rows:
            cells = tbl.add_row().cells
            for i, val in enumerate(r):
                cells[i].text = str(val)
        doc.add_paragraph("")

    def add_diagram(rel_path, title, description, width=6.1):
        img_p = ROOT / rel_path
        if img_p.exists():
            doc.add_picture(str(img_p), width=Inches(width))
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cap.add_run(title)
            r.bold = True
            r.font.size = Pt(10)
            desc = doc.add_paragraph("What this picture shows: " + description)
            desc.paragraph_format.space_after = Pt(10)

    # COVER PAGE
    doc.add_paragraph("\n\n")
    t = doc.add_paragraph("103 Pragati Expo Exhibitor Services:\nIs Agentic RAG Worth It?\n(Simple Cost-Benefit Report — CO3)")
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.runs[0].bold = True
    t.runs[0].font.size = Pt(22)
    t.runs[0].font.color.rgb = RGBColor(0x16, 0x58, 0x7B)

    sub = doc.add_paragraph(
        "\nCourse: LLMs, RAG & Agentic AI (B.Tech CSE 2024–28)\n"
        "College: ITM Skills University / School of Future Tech\n"
        "Topic: Events & Trade Fair Management\n"
        "Scale: 4,000 Exhibitors | 60,000 Questions per Fair Month"
    )
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.runs[0].font.size = Pt(12)
    doc.add_page_break()

    # 1. THE BIG PICTURE (IN SIMPLE WORDS)
    h1("1. The Big Picture (In Simple Words)")
    p_text(
        "Imagine you run the helpdesk at Pragati Expo, a huge trade fair with 4,000 companies (exhibitors) setting up stalls. "
        "During a busy fair month, exhibitors ask 60,000 questions on chat: 'How much for extra power?', 'Is my bill paid?', "
        "'What time does Hall 4 open today?'"
    )
    p_text(
        "You have two AI chatbot options to answer these 60,000 questions:"
    )
    bullet("Classic RAG (Old Chatbot):", "Like a person holding only a printed rulebook. It is fast (2.575 seconds) and cheap (Rs. 0.40 per question). "
           "But it cannot check live bills or today's schedule. So it gets 36.75% of answers wrong!")
    bullet("Agentic RAG (Smart Chatbot):", "Like a smart helpdesk officer who has a rulebook, a billing computer, and a live schedule screen. "
           "It takes a bit longer (6.625 seconds) and costs more per chat (Rs. 1.025), but its accuracy jumps from 63.25% to 87.95%.")
    p_text(
        "Why does accuracy matter so much? Because every time the chatbot gives a wrong answer or fails, a human staff member has to step in, "
        "and that costs Rs. 30 per mistake! When we add up both the AI bill and the human staff bill:"
    )
    bullet("Classic RAG total bill:", "Rs. 6,85,500 per month (Rs. 6.855 lakh) — mostly wasted on 22,050 human escalations.")
    bullet("Full Agentic RAG total bill:", "Rs. 2,78,400 per month (Rs. 2.784 lakh) — saves Rs. 4,07,100 (Rs. 4.071 lakh) every single month!")
    bullet("Best Hybrid Setup (Selective Variant B):", "Use Classic RAG for easy rule questions, and Agentic RAG for everything else. "
           "Total bill drops to Rs. 2,72,400 per month (Rs. 2.724 lakh) and speed improves to 4.875 seconds.")

    add_table(
        ["Chatbot Option", "Accuracy", "Wait Time", "AI Bill / Month", "Wrong Chats", "Human Staff Bill", "Total Monthly Bill"],
        [
            ["Classic RAG", "63.25%", "2.575 s", "Rs. 24,000", "22,050", "Rs. 6,61,500", "Rs. 6,85,500"],
            ["Full Agentic RAG", "87.95%", "6.625 s", "Rs. 61,500", "7,230", "Rs. 2,16,900", "Rs. 2,78,400"],
            ["Selective A (Router on all)", "86.75%", "5.325 s", "Rs. 60,000", "7,950", "Rs. 2,38,500", "Rs. 2,98,500"],
            ["Selective B (No router fee)", "87.45%", "4.875 s", "Rs. 46,500", "7,530", "Rs. 2,25,900", "Rs. 2,72,400"],
        ],
    )

    # 2. THE 500-QUERY TEST NUMBERS
    h1("2. Our Test Numbers (500 Real Questions)")
    p_text(
        "Before choosing a chatbot, we tested both systems on 500 real exhibitor questions split into 5 groups. "
        "Here are the exact test rules we used:"
    )
    bullet("Classic RAG cost:", "Rs. 0.40 for every question.")
    bullet("Agentic RAG cost:", "Rs. 0.40 base + Rs. 0.25 for each extra thinking/tool step.")
    bullet("Human mistake cost:", "Rs. 30 for every wrong or unanswered question.")
    bullet("Monthly traffic:", "60,000 questions in a fair month.")

    add_table(
        ["Question Type", "Share", "Classic Acc", "Agentic Acc", "Extra Steps", "Wait (Agentic vs Classic)"],
        [
            ["1. Simple rule lookup", "50%", "90%", "91%", "2", "6.0 s vs 2.5 s"],
            ["2. Needs invoice / account data", "15%", "20%", "85%", "3", "7.5 s vs 2.5 s"],
            ["3. Live schedule", "10%", "15%", "88%", "2", "5.5 s vs 2.5 s"],
            ["4. Multi-part (rules + bill)", "15%", "45%", "78%", "5", "11.0 s vs 3.0 s"],
            ["5. Out of scope / small talk", "10%", "70%", "92%", "1", "3.0 s vs 2.5 s"],
        ],
    )
    doc.add_page_break()

    # 3. TASK 123.1 — THE 6 PARTS OF AGENTIC RAG
    h1("3. Task 123.1 — How Agentic RAG Works (6 Simple Parts)")
    p_text(
        "Think of Agentic RAG as a smart 6-person team working together inside the computer. Here is what each part does in plain English:"
    )

    parts = [
        ("Part 1: Router (The Receptionist)",
         "What it does: Reads the exhibitor's question first and decides which tool should handle it.",
         "Input & Output: Takes the user's sentence -> outputs one tag (like 'invoice', 'schedule', or 'simple_rule').",
         "Pragati Expo Example: If someone asks 'What is due on EXH-1088?', the Router sends it straight to the Billing Database, not the PDF rulebook.",
         "What can go wrong: If a question is messy, the Router might send it to the wrong tool.",
         "How Classic RAG is different: Classic RAG has no receptionist—it dumps every single question into the PDF rulebook."),
        ("Part 2: Retrieval as a Tool (The Rulebook Searcher)",
         "What it does: Searches the static Pragati Expo PDF manual only when needed.",
         "Input & Output: Takes search keywords -> returns the top 2 matching rule paragraphs.",
         "Pragati Expo Example: Finds 'Extra power load costs Rs. 3,500 per kW' when asked about booth electricity.",
         "What can go wrong: If the user writes 'extra plug' instead of 'power load', the first search might miss.",
         "How Classic RAG is different: Classic searches once and stops; Agentic can search again with better words."),
        ("Part 3: Document / Evidence Grader (The Quality Checker)",
         "What it does: Double-checks if the found information actually answers the question BEFORE replying.",
         "Input & Output: Takes the question + found evidence -> outputs PASS or FAIL.",
         "Pragati Expo Example: If the search brings back Fire Safety rules for a Truck Timing question, the Grader says FAIL.",
         "What can go wrong: If the Grader is too strict, it may reject a good answer and waste a retry.",
         "How Classic RAG is different: Classic never checks its own work—it just talks even if the paragraph is unrelated."),
        ("Part 4: Query Rewriting with Retry (The Second-Try Helper)",
         "What it does: When the Grader says FAIL, it rewrites the question using clearer expo words and tries again (max 2 retries).",
         "Input & Output: Takes the weak question -> outputs a clearer search query.",
         "Pragati Expo Example: Turns 'can my lorry enter now?' into 'truck entry Gate 7 setup timings logistics'.",
         "What can go wrong: Rewriting adds extra wait time and LLM cost.",
         "How Classic RAG is different: Classic never retries; one weak search means a wrong answer."),
        ("Part 5: Read-Only SQL Tool (The Safe Billing Computer)",
         "What it does: Looks up live invoice amounts and payment status for an exhibitor.",
         "Input & Output: Takes a clean ID like 'EXH-1088' -> returns company name, stall, paid amount, and balance due.",
         "Pragati Expo Example: Tells GreenVolt Solar LLP (EXH-1088) that their balance due is Rs. 28,000.",
         "Safety Guard: Opened in read-only mode (PRAGMA query_only = ON) with parameterized SQL (WHERE exhibitor_id = ?), so hackers cannot run SQL injection like 'DROP TABLE'.",
         "How Classic RAG is different: Classic cannot touch the billing database at all (only 20% accuracy on bills!)."),
        ("Part 6: Live Schedule API Tool (The Today-Board Checker)",
         "What it does: Calls the live expo schedule server for today's hall timings, entry gates, and keynote sessions.",
         "Input & Output: Takes a hall name (e.g. 'Hall 4') -> returns today's live gate and session.",
         "Pragati Expo Example: Reports 'Hall 4 opens 10:00 AM via Gate 4; 3:30 PM Solar Panel session'.",
         "Reliability Guard: Uses a 2.0-second timeout and saves a local cache. If the server crashes, it safely uses the cached copy.",
         "How Classic RAG is different: Classic only has old printed brochures, so it fails 85% of the time on live schedules."),
    ]
    for title, d1, d2, d3, d4, d5 in parts:
        h2(title)
        bullet("In simple words:", d1)
        bullet("Input / Output:", d2)
        bullet("Expo Example:", d3)
        bullet("Safety / What can go wrong:", d4)
        bullet("Vs Classic RAG:", d5)

    doc.add_page_break()
    add_diagram(
        "diagrams/classic_flow.png",
        "Diagram 1: Classic RAG (Old Way)",
        "Every question goes through the exact same straight line: search static PDFs -> 1 AI call -> reply. "
        "It is fast (2.5 s) and cheap (Rs. 0.40), but it cannot check bills or live schedules."
    )
    add_diagram(
        "diagrams/agentic_flow.png",
        "Diagram 2: Full Agentic RAG (Smart Way)",
        "First, the Router picks the right tool (Rules PDF, SQL Bills, or Live Schedule API). Then the Evidence Grader checks "
        "if the answer is solid. If not, the Rewriter tries up to 2 more times before safely calling a human."
    )
    h2("Text Diagram (Easy to Read Side-by-Side)")
    doc.add_paragraph(ASCII_CLASSIC)
    doc.add_paragraph(ASCII_AGENTIC)
    doc.add_page_break()

    # 4. TASK 123.2 — STEP-BY-STEP MATH
    h1("4. Task 123.2 — Step-by-Step Math (How We Got the Savings)")
    p_text("All math is simple weighted averages (multiply each group's number by its share of traffic, then add them up):")

    h2("Step 1: Weighted Accuracy")
    p_text(
        "Classic = (50% x 90%) + (15% x 20%) + (10% x 15%) + (15% x 45%) + (10% x 70%)\n"
        "        = 45.0% + 3.0% + 1.5% + 6.75% + 7.0% = 63.25%\n"
        "Agentic = (50% x 91%) + (15% x 85%) + (10% x 88%) + (15% x 78%) + (10% x 92%)\n"
        "        = 45.5% + 12.75% + 8.8% + 11.7% + 9.2% = 87.95%\n"
        "Accuracy Jump = 87.95% - 63.25% = +24.70 percentage points!"
    )

    h2("Step 2: Weighted Wait Time (Latency)")
    p_text(
        "Classic = (50% x 2.5) + (15% x 2.5) + (10% x 2.5) + (15% x 3.0) + (10% x 2.5) = 2.575 s (about 2.5 s).\n"
        "Agentic = (50% x 6.0) + (15% x 7.5) + (10% x 5.5) + (15% x 11.0) + (10% x 3.0) = 6.625 s."
    )

    h2("Step 3: Cost per Question")
    p_text(
        "Average extra Agentic steps = (50% x 2) + (15% x 3) + (10% x 2) + (15% x 5) + (10% x 1) = 2.50 calls.\n"
        "Classic cost = Rs. 0.40 per question.\n"
        "Agentic cost = Rs. 0.40 + (Rs. 0.25 x 2.50) = Rs. 1.025 per question."
    )

    h2("Step 4: Full Month Bill (60,000 Questions)")
    p_text(
        "Classic RAG:\n"
        "  - AI Bill = 60,000 x Rs. 0.40 = Rs. 24,000\n"
        "  - Wrong answers = 60,000 x (100% - 63.25%) = 22,050 questions\n"
        "  - Human Staff Bill = 22,050 x Rs. 30 = Rs. 6,61,500\n"
        "  - TOTAL = Rs. 24,000 + Rs. 6,61,500 = Rs. 6,85,500 (Rs. 6.855 lakh)\n\n"
        "Agentic RAG:\n"
        "  - AI Bill = 60,000 x Rs. 1.025 = Rs. 61,500\n"
        "  - Wrong answers = 60,000 x (100% - 87.95%) = 7,230 questions\n"
        "  - Human Staff Bill = 7,230 x Rs. 30 = Rs. 2,16,900\n"
        "  - TOTAL = Rs. 61,500 + Rs. 2,16,900 = Rs. 2,78,400 (Rs. 2.784 lakh)\n\n"
        "NET MONTHLY SAVING = Rs. 6,85,500 - Rs. 2,78,400 = Rs. 4,07,100 (Rs. 4.071 lakh saved every month!)"
    )

    add_diagram(
        "charts/accuracy_by_query_type.png",
        "Chart 1: Accuracy by Question Type",
        "Blue bars (Agentic) tower over grey bars (Classic) on Invoice (85% vs 20%) and Live Schedule (88% vs 15%). "
        "On Simple Rules, both are nearly tied (91% vs 90%).",
        width=5.8,
    )
    add_diagram(
        "charts/monthly_cost_stacked.png",
        "Chart 2: Monthly Cost Breakdown (60,000 Questions)",
        "The red part (Human Escalation Cost) dominates Classic RAG at Rs. 6.615 lakh. Agentic RAG shrinks that red bar "
        "dramatically, cutting total monthly spending by more than half.",
        width=5.8,
    )
    add_diagram(
        "charts/latency_by_query_type.png",
        "Chart 3: Response Time (Latency) by Question Type",
        "Agentic RAG takes longer—especially on Multi-part questions (11.0 s vs 3.0 s)—because it runs multiple tools and checks its answer.",
        width=5.8,
    )
    doc.add_page_break()

    # 5. TASK 123.3 — WHERE THE GAIN COMES FROM
    h1("5. Task 123.3 — Where Does the Profit Actually Come From?")
    p_text(
        "This is the most important insight in the entire project: Agentic RAG is a huge winner on live data, "
        "but it actually LOSES money on Simple Rule Lookups!"
    )
    p_text(
        "Look at Simple Rule Lookups (half of all questions):\n"
        "  - Classic already gets 90% right; Agentic gets 91% (+1% gain).\n"
        "  - That 1% improvement saves only 0.01 x Rs. 30 = Rs. 0.30 in human staff cost.\n"
        "  - But Agentic uses 2 extra AI calls = 2 x Rs. 0.25 = Rs. 0.50 extra cost.\n"
        "  - Net Value = Rs. 0.30 saved - Rs. 0.50 spent = -Rs. 0.20 LOSS per question, plus 3.5 seconds of extra wait!"
    )
    add_table(
        ["Question Type", "Share", "Accuracy Gain", "Extra AI Cost", "Staff Saved", "Net Value / Question", "Extra Wait"],
        [
            [
                r["short_name"],
                f"{r['share']*100:.0f}%",
                f"+{r['gain_pp']:.0f} pp",
                f"Rs. {r['extra_gen_cost_q']:.2f}",
                f"Rs. {r['esc_saved_q']:.2f}",
                format_inr(r["net_value_q"], 2),
                f"+{r['latency_diff_s']:.1f} s",
            ]
            for r in pt_rows
        ],
    )
    add_diagram(
        "charts/net_value_per_query.png",
        "Chart 4: Net Rupee Value per Question",
        "Green bars show profit; the red bar on Simple Rules (-Rs. 0.20) proves we should NOT send easy rule questions to Agentic RAG.",
        width=5.8,
    )
    doc.add_page_break()

    # 6. TASK 123.4 — SELECTIVE HYBRID DESIGN (VARIANT A & B)
    h1("6. Task 123.4 — Smart Hybrid Design (Variant A & Variant B)")
    p_text(
        "Since Simple Rule Lookups lose money on Agentic RAG, what if we use a smart traffic split? "
        "Keep Simple Rules (50%) on fast Classic RAG, and send hard/live questions to Agentic RAG:"
    )
    bullet("Variant A:", "Simple Rules -> Classic RAG; Invoice/Schedule/Multi-part -> Agentic; Small Talk -> Classic + polite decline (85% acc, 2.5 s).")
    bullet("Variant B:", "ONLY Simple Rules -> Classic RAG; everything else (including Small Talk at 92% acc, 3.0 s) -> Agentic RAG.")

    add_table(
        ["Hybrid Option", "Accuracy", "Wait Time", "AI Cost/q", "Monthly AI", "Monthly Staff", "Total Monthly"],
        [
            ["Variant A (Primary: Rs. 0.25 router fee on all)", "86.75%", "5.325 s", "Rs. 1.000", "Rs. 60,000", "Rs. 2,38,500", "Rs. 2,98,500"],
            ["Variant A (Alt: no separate router fee)", "86.75%", "4.825 s", "Rs. 0.750", "Rs. 45,000", "Rs. 2,38,500", "Rs. 2,83,500"],
            ["Variant B (No separate router fee)", "87.45%", "4.875 s", "Rs. 0.775", "Rs. 46,500", "Rs. 2,25,900", "Rs. 2,72,400"],
            ["Variant B (With separate router fee)", "87.45%", "5.375 s", "Rs. 1.025", "Rs. 61,500", "Rs. 2,25,900", "Rs. 2,87,400"],
        ],
    )
    p_text(
        "Honest Conclusion:\n"
        "  - Fastest overall: Classic RAG (2.575 s), but it is the most expensive total bill (Rs. 6,85,500/month).\n"
        "  - Most accurate overall: Full Agentic RAG (87.95%).\n"
        "  - Cheapest overall: Selective Variant B without a separate router fee (Rs. 2,72,400/month, 87.45% acc, 4.875 s). "
        "Note: If you pay a separate Rs. 0.25 LLM router fee on every single query (Variant A Primary), that fee eats up the savings!"
    )
    add_diagram(
        "diagrams/selective_router_flow.png",
        "Diagram 3: Selective Hybrid Router Flow",
        "Half the traffic (Simple Rules) goes straight to fast Classic RAG, while live/complex questions go to Agentic RAG.",
        width=5.9,
    )
    add_diagram(
        "charts/designs_comparison.png",
        "Chart 5: All Four Designs Side by Side",
        "Selective Variant B gives the lowest monthly cost (Rs. 2.724L) while keeping speed fast (4.88 s) and accuracy high (87.45%).",
        width=6.0,
    )
    add_diagram(
        "charts/sensitivity_tornado.png",
        "Chart 6: What Affects Monthly Savings the Most?",
        "Monthly Query Volume and Staff Escalation Cost (Rs. 30) are the biggest drivers. Even if staff cost drops to Rs. 20, Agentic still saves over Rs. 2.5 lakh/month.",
        width=5.8,
    )
    doc.add_page_break()

    # 7. TASK 123.5 — LOOP CONTROL & SAFETY
    h1("7. Task 123.5 — Loop Control (Knowing When to Stop)")
    p_text(
        "If an AI cannot find an answer, it must NEVER keep retrying forever or make up fake rules (hallucinate). "
        "We enforce 4 strict safety limits:"
    )
    bullet("max_retries = 2:", "At most 3 total attempts (1st try + 2 rewritten retries).")
    bullet("15.0-second time limit:", "Stop immediately if the chat takes 15 seconds.")
    bullet("Rs. 3.00 cost limit:", "Stop immediately if one question costs Rs. 3.00.")
    bullet("2.0-second API timeout:", "If the Live Schedule server is slow, use cached data or escalate.")

    h2("What Happens When It Stops? (Bilingual Escalation + 15-Min SLA)")
    p_text(
        "The system creates a priority ticket (example: PE-A4F912), promises a 15-minute callback, sends a message in both "
        "English and Hindi, and hands a summary of what it already tried to the human staff:"
    )
    p_text(
        "English: \"I could not verify a complete answer from our records right now, and I will not guess. "
        "I have created priority support ticket PE-XXXXXX. A Pragati Expo helpdesk officer will call or message you within 15 minutes.\""
    )
    p_text(
        "Hindi: \"मैं अभी हमारे रिकॉर्ड से पूरा और पक्का उत्तर सत्यापित नहीं कर पाया हूँ, और मैं अनुमान नहीं लगाऊँगा। "
        "मैंने आपका प्राथमिकता सहायता टिकट PE-XXXXXX बना दिया है। प्रगति एक्सपो हेल्पडेस्क अधिकारी 15 मिनट के भीतर आपसे संपर्क करेंगे।\""
    )
    p_text(
        "Worked Example: Exhibitor asks 'Can I bring a live elephant mascot into Hall 99?'\n"
        "  - Try 1: Searches manual -> Grader says FAIL -> Rewrites query.\n"
        "  - Try 2: Searches manual -> Grader says FAIL -> Rewrites query.\n"
        "  - Try 3: Searches manual -> Grader says FAIL -> Hits max_retries = 2 -> Stops, never guesses, creates Ticket PE-XXXXXX."
    )
    add_diagram(
        "diagrams/retry_state_machine.png",
        "Diagram 4: Loop Control & Retry State Machine",
        "Shows the exact loop: Run Tools -> Grade Evidence -> either Answer (PASS), Rewrite & Retry (up to 2 times), or Escalate with Ticket + 15-min SLA.",
        width=5.9,
    )

    # 8. API KEY NOTE, RECOMMENDATION & COVERAGE
    h1("8. API Key Note, Final Recommendation & Coverage")
    p_text(
        "API Key Note: This project runs 100% offline by default using MockExpoLLM (deterministic Python logic), local TF-IDF rule search, "
        "an in-memory read-only SQLite database, and a mock schedule API. No paid API key was used or required. "
        "(An optional AnthropicLLM class is included if you ever want to plug in an ANTHROPIC_API_KEY later.)"
    )
    p_text(
        "Final Recommendation: Deploy Selective Variant B (with a free keyword/regex pre-filter for Simple Rules) so Pragati Expo "
        "saves Rs. 4,13,100/month compared to Classic RAG, keeps simple rule answers fast (2.5 s), and protects exhibitors with strict loop control."
    )
    add_table(
        ["Task", "What Was Asked", "Where It Is Covered"],
        [
            ["123.1", "6 Agentic RAG Parts + Diagrams", "Section 3, diagrams/, agentic_rag/"],
            ["123.2", "Overall Comparison & Monthly Math", "Section 4, analysis/calc.py, simulate.py"],
            ["123.3", "Where Gain Comes From (Net Value)", "Section 5, charts/net_value_per_query.png"],
            ["123.4", "Selective Design (Variant A & B)", "Section 6, cost_benefit_model.xlsx"],
            ["123.5", "Loop Control + EN/HI Escalation", "Section 7, loop_control_spec.md, agentic_rag/pipeline.py"],
        ],
    )

    doc.save(DOCX_OUT)
    print(f"Saved simple DOCX report to {DOCX_OUT}")


def build_pdf(pt_rows):
    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=15, textColor=colors.HexColor("#16587B"), spaceAfter=8)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11.5, textColor=colors.HexColor("#0F172A"), spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14.5, spaceAfter=6)
    cap_st = ParagraphStyle("Cap", parent=styles["Normal"], fontSize=9.2, leading=13, textColor=colors.HexColor("#334155"), spaceAfter=10)
    title_st = ParagraphStyle("TitleC", parent=styles["Title"], fontSize=20, textColor=colors.HexColor("#16587B"), leading=25)
    sub_st = ParagraphStyle("SubC", parent=styles["Normal"], fontSize=11, alignment=1, leading=16)
    code_st = ParagraphStyle("CodeC", parent=styles["Code"], fontSize=7.8, leading=10)

    def tbl(rows):
        t = Table(rows, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16587B")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.2),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        return t

    def add_pic(story, rel_path, title, desc, w=6.1 * inch, h=3.1 * inch):
        p = ROOT / rel_path
        if p.exists():
            story.append(RLImage(str(p), width=w, height=h, kind="proportional"))
            story.append(Paragraph(f"<b>{title}:</b> {desc}", cap_st))

    story = []
    # Cover
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph("103 Pragati Expo Exhibitor Services:<br/>Is Agentic RAG Worth It?<br/>(Simple Cost-Benefit Report — CO3)", title_st))
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph(
        "Course: LLMs, RAG & Agentic AI (B.Tech CSE 2024-28)<br/>"
        "ITM Skills University / School of Future Tech<br/>"
        "Industry: Events — Trade Fair Management<br/>"
        "4,000 Exhibitors | 60,000 Questions per Fair Month",
        sub_st,
    ))
    story.append(PageBreak())

    # 1. Big Picture
    story.append(Paragraph("1. The Big Picture (In Simple Words)", h1))
    story.append(Paragraph(
        "Pragati Expo hosts 4,000 companies (exhibitors) who ask 60,000 helpdesk questions in a fair month. "
        "<b>Classic RAG</b> is like a staff member holding only a printed rulebook: cheap (Rs. 0.40/chat) and fast (2.575 s), "
        "but it cannot check live bills or today's schedule, so it gets 36.75% of questions wrong. "
        "<b>Agentic RAG</b> adds a billing computer, a live schedule screen, and a quality checker. Accuracy jumps from "
        "63.25% to 87.95%, saving Rs. 4,07,100 (Rs. 4.071 lakh) every month on human staff escalations (Rs. 30/mistake).",
        body,
    ))
    story.append(tbl([
        ["Chatbot Option", "Accuracy", "Wait Time", "AI Bill/Mo", "Wrong", "Human Staff", "Total/Mo"],
        ["Classic RAG", "63.25%", "2.575 s", "Rs. 24,000", "22,050", "Rs. 6,61,500", "Rs. 6,85,500"],
        ["Full Agentic RAG", "87.95%", "6.625 s", "Rs. 61,500", "7,230", "Rs. 2,16,900", "Rs. 2,78,400"],
        ["Selective A (Router all)", "86.75%", "5.325 s", "Rs. 60,000", "7,950", "Rs. 2,38,500", "Rs. 2,98,500"],
        ["Selective B (No fee)", "87.45%", "4.875 s", "Rs. 46,500", "7,530", "Rs. 2,25,900", "Rs. 2,72,400"],
    ]))
    story.append(Spacer(1, 0.2 * inch))

    # 2. Test Numbers
    story.append(Paragraph("2. Our 500-Question Test Numbers", h1))
    story.append(tbl([
        ["Question Type", "Share", "Classic Acc", "Agentic Acc", "Extra Steps", "Agentic Lat", "Classic Lat"],
        ["Simple rule lookup", "50%", "90%", "91%", "2", "6.0 s", "2.5 s"],
        ["Needs invoice / account", "15%", "20%", "85%", "3", "7.5 s", "2.5 s"],
        ["Live schedule", "10%", "15%", "88%", "2", "5.5 s", "2.5 s"],
        ["Multi-part (rules + bill)", "15%", "45%", "78%", "5", "11.0 s", "3.0 s"],
        ["Out of scope / small talk", "10%", "70%", "92%", "1", "3.0 s", "2.5 s"],
    ]))
    story.append(PageBreak())

    # 3. Task 123.1
    story.append(Paragraph("3. Task 123.1 — How Agentic RAG Works (6 Simple Parts)", h1))
    comps = [
        ("1) Router (Receptionist)", "Reads the question first and picks the right tool (Rules, SQL Bills, Schedule, or Polite Reply). Classic RAG has no Router."),
        ("2) Retrieval Tool (Rulebook Searcher)", "Searches static PDF rules only when needed, and can re-search with better words if the first try misses."),
        ("3) Evidence Grader (Quality Checker)", "Checks PASS or FAIL before replying so irrelevant rule paragraphs never reach the exhibitor."),
        ("4) Query Rewriter (Second-Try Helper)", "Rephrases failed searches with clearer expo keywords (up to max_retries = 2)."),
        ("5) Read-Only SQL Tool (Safe Billing)", "Fetches live invoices using PRAGMA query_only = ON and parameterized SQL (WHERE exhibitor_id = ?) to block SQL injection."),
        ("6) Live Schedule API (Today-Board)", "Gets today's hall timings with a 2.0 s timeout, local cache, and fallback if the server goes down."),
    ]
    for c_t, c_b in comps:
        story.append(Paragraph(f"<b>{c_t}:</b> {c_b}", body))

    add_pic(story, "diagrams/classic_flow.png", "Diagram 1 (Classic RAG)",
            "Every query follows one straight path through static PDFs with zero live tools or quality checks.", w=6.2, h=2.0 * inch)
    add_pic(story, "diagrams/agentic_flow.png", "Diagram 2 (Full Agentic RAG)",
            "The Router sends each question to the right tool, the Grader checks the evidence, and the Rewriter retries up to 2 times before calling a human.", w=6.2, h=3.4 * inch)
    story.append(PageBreak())
    story.append(Paragraph("Side-by-Side Text Diagrams", h2))
    story.append(Preformatted(ASCII_CLASSIC + "\n\n" + ASCII_AGENTIC, code_st))
    story.append(PageBreak())

    # 4. Task 123.2
    story.append(Paragraph("4. Task 123.2 — Step-by-Step Math", h1))
    story.append(Paragraph(
        "<b>Weighted Accuracy:</b> Classic = 63.25%, Agentic = 87.95% (+24.70 pp).<br/>"
        "<b>Weighted Wait Time:</b> Classic = 2.575 s (~2.5 s), Agentic = 6.625 s.<br/>"
        "<b>Cost/Question:</b> Classic = Rs. 0.40; Agentic = 0.40 + 0.25 x 2.50 = Rs. 1.025.<br/>"
        "<b>Monthly (60,000 chats):</b> Classic = Rs. 24,000 + Rs. 6,61,500 = Rs. 6,85,500 (22,050 wrong). "
        "Agentic = Rs. 61,500 + Rs. 2,16,900 = Rs. 2,78,400 (7,230 wrong). <b>Saves Rs. 4,07,100 (Rs. 4.071 lakh)/month!</b>",
        body,
    ))
    add_pic(story, "charts/accuracy_by_query_type.png", "Chart 1 (Accuracy)",
            "Agentic RAG shines on Live Schedule (+73 pp) and Invoices (+65 pp), while Simple Rules barely change (+1 pp).")
    add_pic(story, "charts/monthly_cost_stacked.png", "Chart 2 (Monthly Cost)",
            "Human staff escalations (red) make Classic RAG very expensive; Agentic RAG cuts total monthly cost by over Rs. 4 lakh.")
    story.append(PageBreak())
    add_pic(story, "charts/latency_by_query_type.png", "Chart 3 (Wait Time)",
            "Agentic RAG is slower on multi-part questions (11.0 s) because it runs multiple tools and checks its answer.")

    # 5. Task 123.3
    story.append(Paragraph("5. Task 123.3 — Where the Profit Comes From", h1))
    story.append(Paragraph(
        "Simple Rule Lookups (50% of traffic) gain only +1 pp (90% -> 91%), saving Rs. 0.30 in staff cost while spending "
        "Rs. 0.50 in extra AI calls = <b>-Rs. 0.20 loss per question</b> plus 3.5 s extra wait.",
        body,
    ))
    story.append(tbl([
        ["Question Type", "Share", "Gain (pp)", "Extra AI", "Staff Saved", "Net Value/q"],
        *[[r["short_name"], f"{r['share']*100:.0f}%", f"+{r['gain_pp']:.0f}", f"Rs. {r['extra_gen_cost_q']:.2f}", f"Rs. {r['esc_saved_q']:.2f}", format_inr(r["net_value_q"], 2)] for r in pt_rows]
    ]))
    add_pic(story, "charts/net_value_per_query.png", "Chart 4 (Net Value)",
            "Green bars show big rupee profits on live data; the red bar on Simple Rules (-Rs. 0.20) shows why they belong on Classic RAG.")
    story.append(PageBreak())

    # 6. Task 123.4
    story.append(Paragraph("6. Task 123.4 — Selective Hybrid Design (Variant A & B)", h1))
    story.append(tbl([
        ["Design Option", "Acc", "Wait", "AI/q", "AI/Mo", "Staff/Mo", "Total/Mo"],
        ["Variant A (Router fee on all)", "86.75%", "5.325 s", "Rs. 1.000", "Rs. 60,000", "Rs. 2,38,500", "Rs. 2,98,500"],
        ["Variant A (No sep. router fee)", "86.75%", "4.825 s", "Rs. 0.750", "Rs. 45,000", "Rs. 2,38,500", "Rs. 2,83,500"],
        ["Variant B (No sep. router fee)", "87.45%", "4.875 s", "Rs. 0.775", "Rs. 46,500", "Rs. 2,25,900", "Rs. 2,72,400"],
        ["Variant B (With router fee)", "87.45%", "5.375 s", "Rs. 1.025", "Rs. 61,500", "Rs. 2,25,900", "Rs. 2,87,400"],
    ]))
    story.append(Spacer(1, 0.12 * inch))
    add_pic(story, "diagrams/selective_router_flow.png", "Diagram 3 (Selective Hybrid)",
            "Simple Rules (50%) stay on fast Classic RAG; complex/live questions go to Agentic RAG.", w=6.0, h=2.9 * inch)
    add_pic(story, "charts/designs_comparison.png", "Chart 5 (4 Designs Compared)",
            "Selective Variant B (no separate router fee) is the cheapest overall (Rs. 2.724L/month) and fast (4.875 s).", w=6.2, h=2.4 * inch)
    story.append(PageBreak())
    add_pic(story, "charts/sensitivity_tornado.png", "Chart 6 (Sensitivity Tornado)",
            "Monthly volume and staff escalation cost drive savings the most; Agentic stays profitable across all tested ranges.")

    # 7. Task 123.5
    story.append(Paragraph("7. Task 123.5 — Loop Control & Safety", h1))
    story.append(Paragraph(
        "<b>Caps:</b> max_retries = 2 (3 attempts max), 15.0 s wait limit, Rs. 3.00 cost limit, 2.0 s API timeout.<br/>"
        "<b>Escalation:</b> Stop immediately, never guess, create Ticket PE-XXXXXX with 15-min SLA, send English + Hindi messages "
        "(Hindi Unicode is in the DOCX and loop_control_spec.md), and attach a staff handoff summary.",
        body,
    ))
    add_pic(story, "diagrams/retry_state_machine.png", "Diagram 4 (Loop Control State Machine)",
            "Shows how the agent stops after 2 failed retries or any cap hit and hands off to human staff.", w=6.0, h=2.8 * inch)
    story.append(PageBreak())

    # 8. API Key Note & Recommendation
    story.append(Paragraph("8. API Key Note, Recommendation & Coverage", h1))
    story.append(Paragraph(
        "<b>API Key Note:</b> This project runs 100% offline using MockExpoLLM (no paid API key used or required). "
        "An optional AnthropicLLM wrapper is included if you want to add an ANTHROPIC_API_KEY later.<br/><br/>"
        "<b>Recommendation:</b> Deploy Selective Variant B (no separate router fee) at Rs. 2,72,400/month, 87.45% accuracy, and 4.875 s latency.",
        body,
    ))
    story.append(tbl([
        ["Task", "Topic", "Deliverable"],
        ["123.1", "6 Agentic Parts + Diagrams", "Section 3, diagrams/, agentic_rag/"],
        ["123.2", "Overall Comparison & Math", "Section 4, analysis/calc.py, simulate.py"],
        ["123.3", "Where Gain Comes From", "Section 5, charts/net_value_per_query.png"],
        ["123.4", "Selective Design (A & B)", "Section 6, cost_benefit_model.xlsx"],
        ["123.5", "Loop Control + Escalation", "Section 7, loop_control_spec.md"],
    ]))

    doc.build(story)
    print(f"Saved simple PDF report to {PDF_OUT}")


if __name__ == "__main__":
    pt_rows = compute_per_type_breakdown()
    build_docx(pt_rows)
    build_pdf(pt_rows)

"""Generate clean PNG and SVG architecture diagrams using matplotlib."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT_DIR = Path(__file__).resolve().parent.parent / "diagrams"
OUT_DIR.mkdir(exist_ok=True)


def _box(ax, x, y, w, h, text, fc="#EEF4FF", ec="#1D4ED8", tc="#0F172A", fs=9.5, bold=False):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor=fc, edgecolor=ec, linewidth=1.6,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs,
        color=tc, fontweight="bold" if bold else "normal",
        family="DejaVu Sans",
    )


def _arrow(ax, x1, y1, x2, y2, label="", lx=None, ly=None, color="#334155"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5),
    )
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2
        ax.text(tx, ty, label, fontsize=8, color="#334155", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


def _save(fig, name: str):
    fig.savefig(OUT_DIR / f"{name}.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT_DIR / f"{name}.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_agentic_flow():
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("Agentic RAG Architecture — Pragati Expo Exhibitor Services", fontsize=13, fontweight="bold", pad=10)

    _box(ax, 0.3, 3.1, 1.7, 0.9, "Exhibitor Query\n(4,000 Exhibitors)", fc="#F1F5F9", ec="#475569", bold=True)
    _box(ax, 2.4, 3.1, 1.6, 0.9, "1. Router\n(Classifies Intent)", fc="#DBEAFE", ec="#1D4ED8", bold=True)

    _box(ax, 4.6, 5.4, 2.2, 0.85, "2. Retrieval Tool\n(Static PDF Rules)", fc="#ECFDF5", ec="#059669")
    _box(ax, 4.6, 4.0, 2.2, 0.85, "5. Read-Only SQL\n(Parameterized Invoices)", fc="#ECFDF5", ec="#059669")
    _box(ax, 4.6, 2.6, 2.2, 0.85, "6. Live Schedule API\n(2s Timeout + Cache)", fc="#ECFDF5", ec="#059669")
    _box(ax, 4.6, 1.2, 2.2, 0.85, "Polite Scope Reply\n(Small Talk)", fc="#F8FAFC", ec="#64748B")

    _box(ax, 7.4, 3.8, 2.2, 0.95, "3. Evidence Grader\n(Checks Relevance)", fc="#FEF3C7", ec="#D97706", bold=True)
    _box(ax, 7.4, 5.5, 2.2, 0.85, "Verified Answer\n(No Hallucination)", fc="#DCFCE7", ec="#15803D", bold=True)
    _box(ax, 7.4, 2.1, 2.2, 0.85, "4. Query Rewriter\n(max_retries = 2)", fc="#FFE4E6", ec="#E11D48")
    _box(ax, 7.4, 0.4, 2.2, 0.95, "Human Escalation\nTicket ID + 15-min SLA", fc="#FEE2E2", ec="#B91C1C", bold=True)

    _arrow(ax, 2.0, 3.55, 2.4, 3.55)
    _arrow(ax, 4.0, 3.75, 4.6, 5.8, "Rules")
    _arrow(ax, 4.0, 3.65, 4.6, 4.4, "Invoice")
    _arrow(ax, 4.0, 3.45, 4.6, 3.0, "Schedule")
    _arrow(ax, 4.0, 3.25, 4.6, 1.6, "Small talk")

    _arrow(ax, 6.8, 5.8, 7.4, 4.4)
    _arrow(ax, 6.8, 4.4, 7.4, 4.25)
    _arrow(ax, 6.8, 3.0, 7.4, 4.1)

    _arrow(ax, 8.5, 4.75, 8.5, 5.5, "PASS", lx=8.9, ly=5.12, color="#15803D")
    _arrow(ax, 8.5, 3.8, 8.5, 2.95, "FAIL (retry)", lx=9.1, ly=3.38, color="#E11D48")
    _arrow(ax, 7.4, 2.5, 5.7, 5.4, "Rewritten Query", lx=6.2, ly=4.85, color="#E11D48")
    _arrow(ax, 8.5, 2.1, 8.5, 1.35, "2 retries / Cap", lx=9.2, ly=1.72, color="#B91C1C")

    _save(fig, "agentic_flow")


def make_classic_flow():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    ax.set_title("Classic RAG Baseline (Static PDFs Only — Fails on Live Data)", fontsize=12.5, fontweight="bold")

    _box(ax, 0.3, 1.0, 1.9, 0.9, "Exhibitor Query\n(Any Question)", fc="#F1F5F9", ec="#475569", bold=True)
    _box(ax, 2.7, 1.0, 2.1, 0.9, "Static PDF Search\n(Rules Manual Only)", fc="#E0F2FE", ec="#0284C7")
    _box(ax, 5.3, 1.0, 2.0, 0.9, "Single LLM Call\n(Rs. 0.40, ~2.5 s)", fc="#DBEAFE", ec="#1D4ED8")
    _box(ax, 7.8, 1.0, 1.9, 0.9, "Final Answer\n(No Retry / No SQL)", fc="#FEE2E2", ec="#DC2626", bold=True)

    _arrow(ax, 2.2, 1.45, 2.7, 1.45)
    _arrow(ax, 4.8, 1.45, 5.3, 1.45)
    _arrow(ax, 7.3, 1.45, 7.8, 1.45)
    _save(fig, "classic_flow")


def make_selective_router_flow():
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    ax.set_title("Selective Hybrid Design (Variant A vs Variant B)", fontsize=13, fontweight="bold")

    _box(ax, 0.3, 2.3, 1.8, 0.9, "60,000 Queries\n/ Month", fc="#F1F5F9", ec="#475569", bold=True)
    _box(ax, 2.6, 2.3, 2.0, 0.9, "Lightweight Router\n(Classifies Type)", fc="#DBEAFE", ec="#1D4ED8", bold=True)

    _box(ax, 5.4, 3.8, 3.9, 1.0, "Simple Rules (50% share)\n-> Classic RAG (90% acc | 2.5 s | Rs. 0.40)", fc="#DCFCE7", ec="#15803D")
    _box(ax, 5.4, 2.25, 3.9, 1.0, "Invoice / Schedule / Multi-part (40%)\n-> Full Agentic RAG (Tools + Grader)", fc="#FEF3C7", ec="#D97706")
    _box(ax, 5.4, 0.6, 3.9, 1.1, "Small Talk (10% share)\nVariant A: Polite Decline (85% acc, 2.5 s)\nVariant B: Agentic Reply (92% acc, 3.0 s)", fc="#E0E7FF", ec="#4338CA")

    _arrow(ax, 2.1, 2.75, 2.6, 2.75)
    _arrow(ax, 4.6, 3.0, 5.4, 4.3, "50%")
    _arrow(ax, 4.6, 2.75, 5.4, 2.75, "40%")
    _arrow(ax, 4.6, 2.5, 5.4, 1.15, "10%")
    _save(fig, "selective_router_flow")


def make_retry_state_machine():
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("Loop Control State Machine (max_retries=2, Caps: 15.0 s / Rs. 3.00 / 2.0 s API)", fontsize=12, fontweight="bold")

    _box(ax, 0.4, 2.3, 1.6, 0.85, "START\nRoute Query", fc="#F1F5F9", ec="#475569", bold=True)
    _box(ax, 2.5, 2.3, 2.0, 0.85, "RUN TOOLS\n(Attempt 1..3)", fc="#DBEAFE", ec="#1D4ED8", bold=True)
    _box(ax, 5.0, 2.3, 2.0, 0.85, "GRADE EVIDENCE\n& Check Caps", fc="#FEF3C7", ec="#D97706", bold=True)
    _box(ax, 7.6, 3.5, 2.0, 0.85, "ANSWER USER\n(Verified)", fc="#DCFCE7", ec="#15803D", bold=True)
    _box(ax, 5.0, 0.6, 2.0, 0.85, "REWRITE QUERY\n(Retry +1)", fc="#FFE4E6", ec="#E11D48")
    _box(ax, 7.6, 0.6, 2.0, 1.0, "ESCALATE\nTicket ID + 15m SLA\n(EN + HI)", fc="#FEE2E2", ec="#B91C1C", bold=True)

    _arrow(ax, 2.0, 2.72, 2.5, 2.72)
    _arrow(ax, 4.5, 2.72, 5.0, 2.72)
    _arrow(ax, 7.0, 2.9, 7.6, 3.85, "PASS", lx=7.2, ly=3.55, color="#15803D")
    _arrow(ax, 6.0, 2.3, 6.0, 1.45, "FAIL & retries<2", lx=6.65, ly=1.88, color="#E11D48")
    _arrow(ax, 5.0, 1.02, 3.5, 2.3, "Next Attempt", lx=3.7, ly=1.55, color="#E11D48")
    _arrow(ax, 7.0, 2.5, 8.6, 1.6, "retries=2 OR Cap Hit", lx=8.45, ly=2.25, color="#B91C1C")
    _save(fig, "retry_state_machine")


if __name__ == "__main__":
    make_agentic_flow()
    make_classic_flow()
    make_selective_router_flow()
    make_retry_state_machine()
    print("Generated 4 diagrams (PNG + SVG) in diagrams/")

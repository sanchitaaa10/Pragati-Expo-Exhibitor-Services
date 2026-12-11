"""Generate all 6 analysis charts in charts/ using exact values from analysis/calc.py."""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis.calc import (
    compute_overall_comparison,
    compute_per_type_breakdown,
    compute_selective_designs,
    compute_sensitivity_analysis,
)

OUT_DIR = Path(__file__).resolve().parent.parent / "charts"
OUT_DIR.mkdir(exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8


def chart_accuracy():
    rows = compute_per_type_breakdown()
    labels = [r["short_name"] for r in rows]
    classic = [r["classic_acc"] * 100 for r in rows]
    agentic = [r["agentic_acc"] * 100 for r in rows]

    x = np.arange(len(labels))
    w = 0.36
    fig, ax = plt.subplots(figsize=(9, 4.8))
    b1 = ax.bar(x - w / 2, classic, w, label="Classic RAG", color="#94A3B8")
    b2 = ax.bar(x + w / 2, agentic, w, label="Agentic RAG", color="#2563EB")

    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Accuracy by Query Type (Classic vs Agentic RAG)", fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 108)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()

    for bar in b1 + b2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.0f}%", ha="center", va="bottom", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "accuracy_by_query_type.png", dpi=200)
    plt.close(fig)


def chart_latency():
    rows = compute_per_type_breakdown()
    labels = [r["short_name"] for r in rows]
    classic = [r["classic_latency_s"] for r in rows]
    agentic = [r["agentic_latency_s"] for r in rows]

    x = np.arange(len(labels))
    w = 0.36
    fig, ax = plt.subplots(figsize=(9, 4.8))
    b1 = ax.bar(x - w / 2, classic, w, label="Classic RAG (avg 2.575 s)", color="#64748B")
    b2 = ax.bar(x + w / 2, agentic, w, label="Agentic RAG (avg 6.625 s)", color="#F59E0B")

    ax.set_ylabel("Latency (seconds)")
    ax.set_title("Response Latency by Query Type", fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 13)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()

    for bar in b1 + b2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.2, f"{h:.1f}s", ha="center", va="bottom", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "latency_by_query_type.png", dpi=200)
    plt.close(fig)


def chart_net_value():
    rows = compute_per_type_breakdown()
    labels = [r["short_name"] for r in rows]
    vals = [r["net_value_q"] for r in rows]
    colors = ["#DC2626" if v < 0 else "#16A34A" for v in vals]

    fig, ax = plt.subplots(figsize=(9, 4.6))
    bars = ax.bar(labels, vals, color=colors, width=0.52)
    ax.axhline(0, color="#334155", linewidth=1)
    ax.set_ylabel("Net Value per Query (Rs.)")
    ax.set_title("Net Value per Query: Escalation Saved Minus Extra LLM Cost", fontweight="bold", pad=12)
    ax.set_ylim(-3, 25)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, v in zip(bars, vals):
        offset = 0.6 if v >= 0 else -1.4
        ax.text(bar.get_x() + bar.get_width() / 2, v + offset, f"Rs. {v:+.2f}", ha="center", fontsize=9, fontweight="bold")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "net_value_per_query.png", dpi=200)
    plt.close(fig)


def chart_monthly_cost():
    ov = compute_overall_comparison()
    designs = compute_selective_designs()
    var_a = designs["variant_a_primary"]
    var_b = designs["variant_b_no_router_fee"]

    names = ["Classic\nRAG", "Full Agentic\nRAG", "Selective A\n(Router on all)", "Selective B\n(No router fee)"]
    gen = [
        ov["classic_gen_month"] / 1e5,
        ov["agentic_gen_month"] / 1e5,
        var_a["gen_month"] / 1e5,
        var_b["gen_month"] / 1e5,
    ]
    esc = [
        ov["classic_esc_month"] / 1e5,
        ov["agentic_esc_month"] / 1e5,
        var_a["esc_month"] / 1e5,
        var_b["esc_month"] / 1e5,
    ]

    fig, ax = plt.subplots(figsize=(9, 5.0))
    ax.bar(names, gen, label="LLM Generation Cost", color="#3B82F6", width=0.5)
    ax.bar(names, esc, bottom=gen, label="Human Escalation Cost (Rs. 30/wrong)", color="#EF4444", width=0.5)

    ax.set_ylabel("Monthly Cost (Rs. Lakhs)")
    ax.set_title("Monthly Total Cost Breakdown (60,000 Queries)", fontweight="bold", pad=12)
    ax.set_ylim(0, 8.0)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()

    for i, (g, e) in enumerate(zip(gen, esc)):
        tot = g + e
        ax.text(i, tot + 0.15, f"Rs. {tot:.3f}L", ha="center", fontsize=9, fontweight="bold")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "monthly_cost_stacked.png", dpi=200)
    plt.close(fig)


def chart_designs_comparison():
    ov = compute_overall_comparison()
    designs = compute_selective_designs()
    var_a = designs["variant_a_primary"]
    var_b = designs["variant_b_no_router_fee"]

    items = [
        ("Classic RAG", ov["classic_acc"] * 100, ov["classic_latency_s"], ov["classic_total_month"] / 1e5, "#64748B"),
        ("Full Agentic", ov["agentic_acc"] * 100, ov["agentic_latency_s"], ov["agentic_total_month"] / 1e5, "#2563EB"),
        ("Selective A", var_a["acc"] * 100, var_a["latency_s"], var_a["total_month"] / 1e5, "#D97706"),
        ("Selective B", var_b["acc"] * 100, var_b["latency_s"], var_b["total_month"] / 1e5, "#16A34A"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.2))
    names = [x[0] for x in items]
    colors = [x[4] for x in items]

    # Accuracy
    accs = [x[1] for x in items]
    axes[0].bar(names, accs, color=colors)
    axes[0].set_title("Accuracy (%)", fontweight="bold")
    axes[0].set_ylim(0, 105)
    for i, v in enumerate(accs):
        axes[0].text(i, v + 2, f"{v:.2f}%", ha="center", fontsize=8.5)

    # Latency
    lats = [x[2] for x in items]
    axes[1].bar(names, lats, color=colors)
    axes[1].set_title("Avg Latency (s)", fontweight="bold")
    axes[1].set_ylim(0, 8)
    for i, v in enumerate(lats):
        axes[1].text(i, v + 0.18, f"{v:.2f}s", ha="center", fontsize=8.5)

    # Monthly Cost
    costs = [x[3] for x in items]
    axes[2].bar(names, costs, color=colors)
    axes[2].set_title("Monthly Cost (Rs. Lakh)", fontweight="bold")
    axes[2].set_ylim(0, 8)
    for i, v in enumerate(costs):
        axes[2].text(i, v + 0.18, f"{v:.2f}L", ha="center", fontsize=8.5)

    for ax in axes:
        ax.tick_params(axis="x", rotation=18)
        ax.grid(axis="y", linestyle="--", alpha=0.35)

    fig.suptitle("Four Architecture Options Compared", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "designs_comparison.png", dpi=200)
    plt.close(fig)


def chart_sensitivity_tornado():
    sens = compute_sensitivity_analysis()
    base = sens[0]["base_saving"] / 1e5

    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    y = np.arange(len(sens))

    for i, row in enumerate(sens):
        low = row["low_saving"] / 1e5
        high = row["high_saving"] / 1e5
        left = min(low, high)
        width = abs(high - low)
        ax.barh(i, width, left=left, height=0.5, color="#3B82F6", alpha=0.85)
        ax.text(left - 0.08, i, f"{low:.2f}L\n({row['low_label']})", ha="right", va="center", fontsize=8)
        ax.text(left + width + 0.08, i, f"{high:.2f}L\n({row['high_label']})", ha="left", va="center", fontsize=8)

    ax.axvline(base, color="#DC2626", linestyle="--", linewidth=1.5, label=f"Base Saving: Rs. {base:.3f}L")
    ax.set_yticks(y)
    ax.set_yticklabels([r["parameter"] for r in sens])
    ax.invert_yaxis()
    ax.set_xlabel("Monthly Net Saving vs Classic RAG (Rs. Lakhs)")
    ax.set_title("Sensitivity Tornado: What Drives Monthly Savings?", fontweight="bold", pad=12)
    ax.set_xlim(1.0, 7.2)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.legend(loc="lower right")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "sensitivity_tornado.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    chart_accuracy()
    chart_latency()
    chart_net_value()
    chart_monthly_cost()
    chart_designs_comparison()
    chart_sensitivity_tornado()
    print("Generated 6 charts in charts/")

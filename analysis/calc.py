"""Core cost-benefit, weighted metrics, and selective-design calculations for Pragati Expo."""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class QueryTypeMetrics:
    name: str
    short_name: str
    share: float
    classic_acc: float
    agentic_acc: float
    extra_llm_calls: int
    classic_latency_s: float
    agentic_latency_s: float


DEFAULT_QUERY_TYPES: List[QueryTypeMetrics] = [
    QueryTypeMetrics("Simple rule lookup", "Simple rules", 0.50, 0.90, 0.91, 2, 2.5, 6.0),
    QueryTypeMetrics("Needs invoice / account data", "Invoice / account", 0.15, 0.20, 0.85, 3, 2.5, 7.5),
    QueryTypeMetrics("Live schedule", "Live schedule", 0.10, 0.15, 0.88, 2, 2.5, 5.5),
    QueryTypeMetrics("Multi-part (rules + account data)", "Multi-part", 0.15, 0.45, 0.78, 5, 3.0, 11.0),
    QueryTypeMetrics("Out of scope / small talk", "Small talk", 0.10, 0.70, 0.92, 1, 2.5, 3.0),
]


@dataclass(frozen=True)
class CostParams:
    classic_cost_per_query: float = 0.40
    extra_llm_call_cost: float = 0.25
    monthly_volume: int = 60_000
    escalation_cost_per_wrong: float = 30.0
    router_cost_per_query: float = 0.25
    router_latency_s: float = 0.50
    polite_decline_acc: float = 0.85
    polite_decline_latency_s: float = 2.50
    polite_decline_cost: float = 0.40


def format_inr(amount: float, decimals: int = 0) -> str:
    """Format a number in Indian numbering style (e.g., Rs. 6,85,500)."""
    neg = amount < 0
    val = abs(amount)
    if decimals == 0:
        integer_part = f"{round(val):d}"
        frac_part = ""
    else:
        formatted = f"{val:.{decimals}f}"
        integer_part, frac = formatted.split(".")
        frac_part = f".{frac}"

    if len(integer_part) <= 3:
        grouped = integer_part
    else:
        last_three = integer_part[-3:]
        rest = integer_part[:-3]
        pairs = []
        while len(rest) > 2:
            pairs.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            pairs.append(rest)
        grouped = ",".join(reversed(pairs)) + "," + last_three

    prefix = "-Rs. " if neg else "Rs. "
    return f"{prefix}{grouped}{frac_part}"


def format_lakhs(amount: float) -> str:
    """Format an amount in lakhs (e.g., Rs. 6.855 lakh)."""
    lakhs = amount / 100_000.0
    return f"Rs. {lakhs:.3f} lakh"


def compute_per_type_breakdown(
    query_types: List[QueryTypeMetrics] = DEFAULT_QUERY_TYPES,
    params: CostParams = CostParams(),
) -> List[Dict]:
    """Compute per-query-type accuracy gain, extra cost, escalation savings, and net value."""
    rows = []
    for qt in query_types:
        gain_pp = (qt.agentic_acc - qt.classic_acc) * 100.0
        agentic_cost_q = params.classic_cost_per_query + params.extra_llm_call_cost * qt.extra_llm_calls
        extra_gen_cost_q = params.extra_llm_call_cost * qt.extra_llm_calls
        esc_saved_q = (qt.agentic_acc - qt.classic_acc) * params.escalation_cost_per_wrong
        net_value_q = esc_saved_q - extra_gen_cost_q
        latency_diff_s = qt.agentic_latency_s - qt.classic_latency_s
        rows.append(
            {
                "name": qt.name,
                "short_name": qt.short_name,
                "share": qt.share,
                "classic_acc": qt.classic_acc,
                "agentic_acc": qt.agentic_acc,
                "gain_pp": round(gain_pp, 2),
                "weighted_gain_pp": round(qt.share * gain_pp, 4),
                "extra_llm_calls": qt.extra_llm_calls,
                "classic_latency_s": qt.classic_latency_s,
                "agentic_latency_s": qt.agentic_latency_s,
                "latency_diff_s": round(latency_diff_s, 3),
                "classic_cost_q": params.classic_cost_per_query,
                "agentic_cost_q": round(agentic_cost_q, 4),
                "extra_gen_cost_q": round(extra_gen_cost_q, 4),
                "esc_saved_q": round(esc_saved_q, 4),
                "net_value_q": round(net_value_q, 4),
            }
        )
    return rows


def compute_overall_comparison(
    query_types: List[QueryTypeMetrics] = DEFAULT_QUERY_TYPES,
    params: CostParams = CostParams(),
) -> Dict:
    """Compute weighted accuracy, latency, cost/query, monthly totals, and savings."""
    classic_acc = sum(qt.share * qt.classic_acc for qt in query_types)
    agentic_acc = sum(qt.share * qt.agentic_acc for qt in query_types)
    classic_lat = sum(qt.share * qt.classic_latency_s for qt in query_types)
    agentic_lat = sum(qt.share * qt.agentic_latency_s for qt in query_types)
    avg_extra_calls = sum(qt.share * qt.extra_llm_calls for qt in query_types)

    classic_cost_q = params.classic_cost_per_query
    agentic_cost_q = params.classic_cost_per_query + params.extra_llm_call_cost * avg_extra_calls

    vol = params.monthly_volume
    classic_gen_month = vol * classic_cost_q
    agentic_gen_month = vol * agentic_cost_q

    classic_wrong = round(vol * (1.0 - classic_acc))
    agentic_wrong = round(vol * (1.0 - agentic_acc))

    classic_esc_month = classic_wrong * params.escalation_cost_per_wrong
    agentic_esc_month = agentic_wrong * params.escalation_cost_per_wrong

    classic_total = classic_gen_month + classic_esc_month
    agentic_total = agentic_gen_month + agentic_esc_month
    monthly_saving = classic_total - agentic_total

    return {
        "classic_acc": round(classic_acc, 6),
        "agentic_acc": round(agentic_acc, 6),
        "acc_gain_pp": round((agentic_acc - classic_acc) * 100.0, 2),
        "classic_latency_s": round(classic_lat, 4),
        "agentic_latency_s": round(agentic_lat, 4),
        "avg_extra_calls": round(avg_extra_calls, 4),
        "classic_cost_q": round(classic_cost_q, 4),
        "agentic_cost_q": round(agentic_cost_q, 4),
        "classic_gen_month": round(classic_gen_month, 2),
        "agentic_gen_month": round(agentic_gen_month, 2),
        "classic_wrong": classic_wrong,
        "agentic_wrong": agentic_wrong,
        "classic_esc_month": round(classic_esc_month, 2),
        "agentic_esc_month": round(agentic_esc_month, 2),
        "classic_total_month": round(classic_total, 2),
        "agentic_total_month": round(agentic_total, 2),
        "monthly_saving": round(monthly_saving, 2),
    }


def compute_selective_designs(
    query_types: List[QueryTypeMetrics] = DEFAULT_QUERY_TYPES,
    params: CostParams = CostParams(),
) -> Dict[str, Dict]:
    """Compute Variant A and Variant B (both with and without separate router fee)."""
    vol = params.monthly_volume

    def _eval_variant(variant_name: str, charge_router_on_all: bool, small_talk_mode: str) -> Dict:
        acc = 0.0
        base_lat = 0.0
        base_cost_q = 0.0
        for qt in query_types:
            if qt.short_name == "Simple rules":
                acc += qt.share * qt.classic_acc
                base_lat += qt.share * qt.classic_latency_s
                base_cost_q += qt.share * params.classic_cost_per_query
            elif qt.short_name == "Small talk" and small_talk_mode == "decline":
                acc += qt.share * params.polite_decline_acc
                base_lat += qt.share * params.polite_decline_latency_s
                base_cost_q += qt.share * params.polite_decline_cost
            else:
                acc += qt.share * qt.agentic_acc
                base_lat += qt.share * qt.agentic_latency_s
                agentic_q = params.classic_cost_per_query + params.extra_llm_call_cost * qt.extra_llm_calls
                base_cost_q += qt.share * agentic_q

        cost_q = base_cost_q + (params.router_cost_per_query if charge_router_on_all else 0.0)
        lat = base_lat + (params.router_latency_s if charge_router_on_all else 0.0)
        gen_month = vol * cost_q
        wrong = round(vol * (1.0 - acc))
        esc_month = wrong * params.escalation_cost_per_wrong
        total_month = gen_month + esc_month

        return {
            "name": variant_name,
            "acc": round(acc, 6),
            "latency_s": round(lat, 4),
            "latency_0s_router": round(base_lat, 4),
            "latency_1s_router": round(base_lat + 1.0, 4),
            "cost_q": round(cost_q, 4),
            "gen_month": round(gen_month, 2),
            "wrong": wrong,
            "esc_month": round(esc_month, 2),
            "total_month": round(total_month, 2),
        }

    return {
        "variant_a_primary": _eval_variant(
            "Variant A (Primary: router fee on all)", True, "decline"
        ),
        "variant_a_alt": _eval_variant(
            "Variant A (Alternative: no separate router fee)", False, "decline"
        ),
        "variant_b_no_router_fee": _eval_variant(
            "Variant B (No separate router fee)", False, "agentic"
        ),
        "variant_b_with_router_fee": _eval_variant(
            "Variant B (With separate router fee)", True, "agentic"
        ),
    }


def compute_sensitivity_analysis(
    query_types: List[QueryTypeMetrics] = DEFAULT_QUERY_TYPES,
    base_params: CostParams = CostParams(),
) -> List[Dict]:
    """Compute one-at-a-time sensitivity for monthly saving (Agentic vs Classic)."""
    base_overall = compute_overall_comparison(query_types, base_params)
    base_saving = base_overall["monthly_saving"]

    scenarios = [
        ("Monthly query volume", "40,000 queries", CostParams(monthly_volume=40_000), "80,000 queries", CostParams(monthly_volume=80_000)),
        ("Staff escalation cost", "Rs. 20 / query", CostParams(escalation_cost_per_wrong=20.0), "Rs. 45 / query", CostParams(escalation_cost_per_wrong=45.0)),
        ("Extra LLM call cost", "Rs. 0.15 / call", CostParams(extra_llm_call_cost=0.15), "Rs. 0.40 / call", CostParams(extra_llm_call_cost=0.40)),
        ("Classic base cost", "Rs. 0.25 / query", CostParams(classic_cost_per_query=0.25), "Rs. 0.60 / query", CostParams(classic_cost_per_query=0.60)),
    ]

    results = []
    for label, low_desc, low_p, high_desc, high_p in scenarios:
        low_saving = compute_overall_comparison(query_types, low_p)["monthly_saving"]
        high_saving = compute_overall_comparison(query_types, high_p)["monthly_saving"]
        results.append(
            {
                "parameter": label,
                "base_saving": base_saving,
                "low_label": low_desc,
                "low_saving": low_saving,
                "high_label": high_desc,
                "high_saving": high_saving,
                "spread": abs(high_saving - low_saving),
            }
        )
    results.sort(key=lambda r: r["spread"], reverse=True)
    return results


if __name__ == "__main__":
    overall = compute_overall_comparison()
    print("=== Overall Comparison ===")
    for k, v in overall.items():
        print(f"  {k}: {v}")
    print("\n=== Selective Designs ===")
    for k, v in compute_selective_designs().items():
        print(f"  {k}: {v}")

"""500-trial Monte Carlo simulation of 60,000 Pragati Expo queries per month."""

import numpy as np

from analysis.calc import (
    CostParams,
    DEFAULT_QUERY_TYPES,
    compute_overall_comparison,
    format_inr,
)


def run_simulation(trials: int = 500, seed: int = 42) -> dict:
    """Simulate 500 fair months (60,000 queries each) and return summary stats."""
    rng = np.random.default_rng(seed)
    params = CostParams()
    n = params.monthly_volume

    shares = np.array([qt.share for qt in DEFAULT_QUERY_TYPES])
    classic_accs = np.array([qt.classic_acc for qt in DEFAULT_QUERY_TYPES])
    agentic_accs = np.array([qt.agentic_acc for qt in DEFAULT_QUERY_TYPES])
    extra_calls = np.array([qt.extra_llm_calls for qt in DEFAULT_QUERY_TYPES])

    classic_totals = np.zeros(trials)
    agentic_totals = np.zeros(trials)
    savings = np.zeros(trials)

    for i in range(trials):
        counts = rng.multinomial(n, shares)
        classic_correct = rng.binomial(counts, classic_accs).sum()
        agentic_correct = rng.binomial(counts, agentic_accs).sum()

        classic_wrong = n - classic_correct
        agentic_wrong = n - agentic_correct

        classic_gen = n * params.classic_cost_per_query
        agentic_gen = np.sum(
            counts * (params.classic_cost_per_query + params.extra_llm_call_cost * extra_calls)
        )

        classic_total = classic_gen + classic_wrong * params.escalation_cost_per_wrong
        agentic_total = agentic_gen + agentic_wrong * params.escalation_cost_per_wrong

        classic_totals[i] = classic_total
        agentic_totals[i] = agentic_total
        savings[i] = classic_total - agentic_total

    return {
        "trials": trials,
        "classic_mean": float(np.mean(classic_totals)),
        "classic_std": float(np.std(classic_totals)),
        "agentic_mean": float(np.mean(agentic_totals)),
        "agentic_std": float(np.std(agentic_totals)),
        "saving_mean": float(np.mean(savings)),
        "saving_std": float(np.std(savings)),
        "saving_p5": float(np.percentile(savings, 5)),
        "saving_p95": float(np.percentile(savings, 95)),
        "prob_agentic_cheaper": float(np.mean(savings > 0) * 100.0),
    }


if __name__ == "__main__":
    exact = compute_overall_comparison()
    sim = run_simulation()
    print("=== 500-Trial Monte Carlo Check (60,000 queries/month) ===")
    print(f"Exact Classic Total : {format_inr(exact['classic_total_month'])}")
    print(f"Sim Classic Mean    : {format_inr(sim['classic_mean'])} (SD {format_inr(sim['classic_std'])})")
    print(f"Exact Agentic Total : {format_inr(exact['agentic_total_month'])}")
    print(f"Sim Agentic Mean    : {format_inr(sim['agentic_mean'])} (SD {format_inr(sim['agentic_std'])})")
    print(f"Exact Monthly Saving: {format_inr(exact['monthly_saving'])}")
    print(f"Sim Saving Mean     : {format_inr(sim['saving_mean'])} (SD {format_inr(sim['saving_std'])})")
    print(f"90% Range (P5-P95)  : {format_inr(sim['saving_p5'])} to {format_inr(sim['saving_p95'])}")
    print(f"Agentic cheaper %   : {sim['prob_agentic_cheaper']:.1f}% of months")

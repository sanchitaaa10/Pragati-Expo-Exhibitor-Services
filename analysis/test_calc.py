"""Unit tests verifying all exact math checkpoints for Pragati Expo."""

import pytest

from analysis.calc import (
    compute_overall_comparison,
    compute_per_type_breakdown,
    compute_selective_designs,
    format_inr,
    format_lakhs,
)


def test_overall_checkpoints():
    res = compute_overall_comparison()
    assert res["classic_acc"] == pytest.approx(0.6325)
    assert res["agentic_acc"] == pytest.approx(0.8795)
    assert res["acc_gain_pp"] == pytest.approx(24.70)
    assert res["classic_latency_s"] == pytest.approx(2.575)
    assert res["agentic_latency_s"] == pytest.approx(6.625)
    assert res["avg_extra_calls"] == pytest.approx(2.50)
    assert res["classic_cost_q"] == pytest.approx(0.40)
    assert res["agentic_cost_q"] == pytest.approx(1.025)
    assert res["classic_gen_month"] == pytest.approx(24_000.0)
    assert res["agentic_gen_month"] == pytest.approx(61_500.0)
    assert res["classic_wrong"] == 22_050
    assert res["agentic_wrong"] == 7_230
    assert res["classic_esc_month"] == pytest.approx(661_500.0)
    assert res["agentic_esc_month"] == pytest.approx(216_900.0)
    assert res["classic_total_month"] == pytest.approx(685_500.0)
    assert res["agentic_total_month"] == pytest.approx(278_400.0)
    assert res["monthly_saving"] == pytest.approx(407_100.0)


def test_per_type_gains_and_net_value():
    rows = compute_per_type_breakdown()
    gains = [r["gain_pp"] for r in rows]
    net_vals = [r["net_value_q"] for r in rows]
    assert gains == pytest.approx([1.0, 65.0, 73.0, 33.0, 22.0])
    assert net_vals == pytest.approx([-0.20, 18.75, 21.40, 8.65, 6.35])


def test_selective_design_checkpoints():
    designs = compute_selective_designs()

    var_a = designs["variant_a_primary"]
    assert var_a["acc"] == pytest.approx(0.8675)
    assert var_a["cost_q"] == pytest.approx(1.00)
    assert var_a["gen_month"] == pytest.approx(60_000.0)
    assert var_a["wrong"] == 7_950
    assert var_a["esc_month"] == pytest.approx(238_500.0)
    assert var_a["total_month"] == pytest.approx(298_500.0)
    assert var_a["latency_s"] == pytest.approx(5.325)
    assert var_a["latency_0s_router"] == pytest.approx(4.825)
    assert var_a["latency_1s_router"] == pytest.approx(5.825)

    var_b = designs["variant_b_no_router_fee"]
    assert var_b["acc"] == pytest.approx(0.8745)
    assert var_b["total_month"] == pytest.approx(272_400.0)
    assert var_b["latency_s"] == pytest.approx(4.875)


def test_indian_formatting():
    assert format_inr(685_500) == "Rs. 6,85,500"
    assert format_inr(24_000) == "Rs. 24,000"
    assert format_inr(-0.20, decimals=2) == "-Rs. 0.20"
    assert format_lakhs(685_500) == "Rs. 6.855 lakh"

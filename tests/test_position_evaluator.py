"""Tests for deterministic user position advice."""

import pytest

from tradingagents.agents.utils.position_evaluator import evaluate_position


@pytest.mark.unit
class TestPositionEvaluator:
    def test_returns_none_without_required_prices(self):
        assert evaluate_position(None, 10.0, 100, "Buy") is None
        assert evaluate_position(10.0, 0.0, 100, "Buy") is None

    def test_buy_signal_with_positive_setup_suggests_add(self):
        advice = evaluate_position(10.0, 11.0, 1000, "Buy", "稳健")

        assert advice["action"] == "购入或加仓"
        assert advice["return_pct"] == pytest.approx(10.0)
        assert advice["total_pnl"] == pytest.approx(1000.0)
        assert advice["ai_signal"] == "Buy"

    def test_sell_signal_suggests_reduce(self):
        advice = evaluate_position(10.0, 8.0, 500, "Sell", "积极")

        assert advice["action"] == "减持或清仓"
        assert advice["risk_label"] == "高风险浮亏"
        assert advice["total_pnl"] == pytest.approx(-1000.0)

    def test_hold_signal_with_high_profit_suggests_take_profit(self):
        advice = evaluate_position(10.0, 12.5, 0, "Hold", "保守")

        assert advice["action"] == "保持，考虑分批止盈"
        assert advice["shares"] == 0
        assert advice["total_pnl"] is None

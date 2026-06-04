"""Tests for position advice persistence in history records."""

import pytest

from web.history import extract_position_advice


@pytest.mark.unit
class TestHistoryPositionAdvice:
    def test_returns_saved_position_advice(self):
        saved = {"action": "保持", "return_pct": 3.5}

        assert extract_position_advice({"position_advice": saved}, "Hold") == saved

    def test_rebuilds_advice_from_saved_context(self):
        state = {
            "position_context": {
                "purchase_price": 10.0,
                "current_price": 8.0,
                "shares": 500,
                "risk_preference": "稳健",
            }
        }

        advice = extract_position_advice(state, "Sell")

        assert advice["action"] == "减持或清仓"
        assert advice["return_pct"] == pytest.approx(-20.0)
        assert advice["total_pnl"] == pytest.approx(-1000.0)

    def test_returns_none_without_position_context(self):
        assert extract_position_advice({}, "Hold") is None

"""Deterministic position evaluation for user cost basis context."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PositionInput:
    purchase_price: float | None = None
    current_price: float | None = None
    shares: int | None = None
    risk_preference: str = "稳健"


def _normalise_signal(signal: str) -> str:
    value = (signal or "").upper()
    if "SELL" in value:
        return "Sell"
    if "UNDERWEIGHT" in value:
        return "Underweight"
    if "OVERWEIGHT" in value:
        return "Overweight"
    if "BUY" in value:
        return "Buy"
    return "Hold"


def _risk_label(return_pct: float) -> str:
    if return_pct <= -20:
        return "高风险浮亏"
    if return_pct <= -8:
        return "中等浮亏"
    if return_pct < 8:
        return "盈亏接近平衡"
    if return_pct < 25:
        return "中等浮盈"
    return "高位浮盈"


def _action_for(signal: str, return_pct: float, risk_preference: str) -> str:
    risk = risk_preference.strip() or "稳健"

    if signal == "Sell":
        return "减持或清仓"
    if signal == "Underweight":
        return "减持"
    if signal == "Buy":
        if return_pct <= -15 and risk == "保守":
            return "保持观望"
        if return_pct >= 25:
            return "保持，不追高"
        return "购入或加仓"
    if signal == "Overweight":
        if return_pct >= 20 and risk == "保守":
            return "保持，分批止盈"
        if return_pct <= -20:
            return "谨慎补仓"
        return "适度加仓"
    if return_pct >= 20:
        return "保持，考虑分批止盈"
    if return_pct <= -20:
        return "保持观望，控制仓位"
    return "保持"


def evaluate_position(
    purchase_price: float | None,
    current_price: float | None,
    shares: int | None,
    signal: str,
    risk_preference: str = "稳健",
) -> dict[str, Any] | None:
    """Return a user-position advice summary, or None when prices are absent."""

    if purchase_price is None or current_price is None:
        return None
    if purchase_price <= 0 or current_price <= 0:
        return None

    quantity = max(int(shares or 0), 0)
    pnl_per_share = current_price - purchase_price
    return_pct = pnl_per_share / purchase_price * 100
    total_pnl = pnl_per_share * quantity if quantity else None
    normalised_signal = _normalise_signal(signal)
    action = _action_for(normalised_signal, return_pct, risk_preference)

    reasons = [
        f"当前收益率为 {return_pct:.2f}%，处于“{_risk_label(return_pct)}”区间。",
        f"AI 综合投研信号为 {normalised_signal}，持仓建议按该信号与成本价共同判断。",
    ]
    if quantity:
        reasons.append(f"按 {quantity} 股估算，当前浮盈浮亏约为 {total_pnl:.2f} 元。")
    if action in {"购入或加仓", "适度加仓", "谨慎补仓"}:
        reasons.append("若执行加仓，建议分批进行并设置单笔仓位上限。")
    elif "减持" in action or "清仓" in action:
        reasons.append("建议优先降低风险暴露，避免单一持仓继续扩大回撤。")
    else:
        reasons.append("当前更适合等待趋势和基本面信号进一步确认。")

    return {
        "purchase_price": purchase_price,
        "current_price": current_price,
        "shares": quantity,
        "return_pct": return_pct,
        "pnl_per_share": pnl_per_share,
        "total_pnl": total_pnl,
        "risk_label": _risk_label(return_pct),
        "ai_signal": normalised_signal,
        "action": action,
        "risk_preference": risk_preference,
        "reasons": reasons,
    }

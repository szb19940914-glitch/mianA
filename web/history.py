"""Manage analysis history by scanning existing log files."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


def _results_dir() -> Path:
    return Path.home() / ".tradingagents" / "logs"


_HISTORY_RE = re.compile(
    r"full_states_log_(?P<date>\d{4}-\d{2}-\d{2})(?:_(?P<run_id>\d{8}_\d{6}_\d{6}))?\.json$"
)


def _display_time(log_file: Path, run_id: str | None) -> str:
    if run_id:
        try:
            return datetime.strptime(run_id, "%Y%m%d_%H%M%S_%f").strftime("%H:%M:%S")
        except ValueError:
            pass
    return datetime.fromtimestamp(log_file.stat().st_mtime).strftime("%H:%M:%S")


def history_sort_key(entry: dict[str, str]) -> tuple[str, str, str]:
    """Return a stable newest-first compatible sort key for history entries."""

    return (entry["date"], entry["run_id"], entry["path"])


def prune_history(root: Path, max_entries: int = 10) -> None:
    """Keep only the newest saved analysis histories under root."""

    if max_entries <= 0 or not root.exists():
        return

    entries = _scan_history(root)
    for entry in entries[max_entries:]:
        Path(entry["path"]).unlink(missing_ok=True)


def _scan_history(root: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for log_file in root.rglob("full_states_log_*.json"):
        match = _HISTORY_RE.search(log_file.name)
        if not match:
            continue
        date = match.group("date")
        run_id = match.group("run_id") or ""
        ticker = log_file.parent.parent.name
        entries.append({
            "ticker": ticker,
            "date": date,
            "run_id": run_id,
            "time": _display_time(log_file, run_id or None),
            "path": str(log_file),
        })

    entries.sort(key=history_sort_key, reverse=True)
    return entries


def get_history(max_entries: int = 10) -> list[dict[str, str]]:
    """Scan saved analysis logs and return a sorted list (newest first).

    Each entry includes ticker, trade date, run time, and absolute JSON path.
    """
    root = _results_dir()
    if not root.exists():
        return []

    entries = _scan_history(root)
    return entries[:max_entries]


def load_analysis(path: str) -> dict[str, Any]:
    """Load a saved analysis JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def extract_signal(state: dict[str, Any]) -> str:
    """Extract the short signal (Buy/Sell/Hold) from a final state dict."""
    import re

    for field in (
        "investment_plan",
        "trader_investment_decision",
        "final_trade_decision",
    ):
        text = state.get(field, "")
        if not text:
            continue
        cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        for keyword in ("BUY", "SELL", "HOLD"):
            if keyword in cleaned.upper():
                return keyword.capitalize()
    return "N/A"


def extract_position_advice(state: dict[str, Any], signal: str) -> dict[str, Any] | None:
    """Load saved position advice, or rebuild it from saved position context."""

    saved_advice = state.get("position_advice")
    if isinstance(saved_advice, dict):
        return saved_advice

    context = state.get("position_context")
    if not isinstance(context, dict):
        return None

    from tradingagents.agents.utils.position_evaluator import evaluate_position

    return evaluate_position(
        context.get("purchase_price"),
        context.get("current_price"),
        context.get("shares"),
        signal,
        context.get("risk_preference", "稳健"),
    )

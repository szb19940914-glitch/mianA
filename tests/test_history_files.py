"""Tests for history file discovery and non-overwriting run IDs."""

import json
from pathlib import Path

from web import history


def _write_log(path: Path, trade_date: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"trade_date": trade_date}), encoding="utf-8")


def test_get_history_keeps_multiple_runs_for_same_ticker_and_date(tmp_path, monkeypatch):
    root = tmp_path / "logs"
    log_dir = root / "688017" / "TradingAgentsStrategy_logs"
    _write_log(log_dir / "full_states_log_2026-06-02_20260602_101010_111111.json", "2026-06-02")
    _write_log(log_dir / "full_states_log_2026-06-02_20260602_111010_222222.json", "2026-06-02")

    monkeypatch.setattr(history, "_results_dir", lambda: root)

    entries = history.get_history()

    assert len(entries) == 2
    assert entries[0]["time"] == "11:10:10"
    assert entries[1]["time"] == "10:10:10"
    assert entries[0]["path"] != entries[1]["path"]


def test_get_history_supports_legacy_date_only_filename(tmp_path, monkeypatch):
    root = tmp_path / "logs"
    log_dir = root / "688017" / "TradingAgentsStrategy_logs"
    legacy_log = log_dir / "full_states_log_2026-06-02.json"
    _write_log(legacy_log, "2026-06-02")

    monkeypatch.setattr(history, "_results_dir", lambda: root)

    entries = history.get_history()

    assert len(entries) == 1
    assert entries[0]["date"] == "2026-06-02"
    assert entries[0]["run_id"] == ""
    assert entries[0]["path"] == str(legacy_log)


def test_get_history_limits_visible_entries_to_ten(tmp_path, monkeypatch):
    root = tmp_path / "logs"
    log_dir = root / "688017" / "TradingAgentsStrategy_logs"
    for i in range(12):
        _write_log(
            log_dir / f"full_states_log_2026-06-02_20260602_1010{i:02d}_111111.json",
            "2026-06-02",
        )

    monkeypatch.setattr(history, "_results_dir", lambda: root)

    entries = history.get_history()

    assert len(entries) == 10
    assert entries[0]["time"] == "10:10:11"
    assert entries[-1]["time"] == "10:10:02"


def test_prune_history_deletes_old_entries(tmp_path):
    root = tmp_path / "logs"
    log_dir = root / "688017" / "TradingAgentsStrategy_logs"
    for i in range(12):
        _write_log(
            log_dir / f"full_states_log_2026-06-02_20260602_1010{i:02d}_111111.json",
            "2026-06-02",
        )

    history.prune_history(root, max_entries=10)

    remaining = history._scan_history(root)
    assert len(remaining) == 10
    assert remaining[0]["time"] == "10:10:11"
    assert remaining[-1]["time"] == "10:10:02"

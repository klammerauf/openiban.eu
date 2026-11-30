import runpy
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo


def test_directory_monitor(tmp_path):
    module = runpy.run_path(
        str(Path(__file__).parents[1] / "deployment/notifications/notify.py")
    )
    check = module["directory_problems"]
    globals_ = check.__globals__
    database = tmp_path / "monitor.db"
    globals_["DATABASE"] = database
    globals_["run"] = lambda args: SimpleNamespace(
        returncode=1 if args[1] == "is-failed" else 0
    )
    now = datetime.now(UTC)
    today = datetime.now(ZoneInfo("Europe/Berlin")).date()
    with sqlite3.connect(database) as db:
        db.executescript(
            """
            CREATE TABLE directory_active(country TEXT, dataset_id TEXT);
            CREATE TABLE directory_versions(id TEXT, valid_from TEXT, valid_until TEXT);
            CREATE TABLE directory_checks(country TEXT, dataset_id TEXT, checked_at TEXT);
            """
        )
        for code in ("NL", "PL", "CH", "AT"):
            db.execute("INSERT INTO directory_active VALUES (?, ?)", (code, code))
            db.execute(
                "INSERT INTO directory_versions VALUES (?, ?, ?)",
                (code, today.isoformat(), "9999-12-31"),
            )
            db.execute(
                "INSERT INTO directory_checks VALUES (?, ?, ?)", (code, code, now.isoformat())
            )
        db.commit()
        assert check() == []
        db.execute(
            "UPDATE directory_checks SET checked_at = ? WHERE country = 'AT'",
            ((now - timedelta(hours=49)).isoformat(),),
        )
        db.execute(
            "UPDATE directory_versions SET valid_from = ? WHERE id = 'AT'",
            ((today - timedelta(days=8)).isoformat(),),
        )
        db.execute("DELETE FROM directory_active WHERE country = 'PL'")
        db.commit()
        issues = check()
        assert "AT: Last successful check is older than 48 hours." in issues
        assert "AT: Source snapshot is older than seven days." in issues
        assert "PL: No active dataset." in issues
        globals_["run"] = lambda args: SimpleNamespace(
            returncode=0 if args[1] == "is-failed" else 1
        )
        issues = check()
        assert "openiban-at-update.service has failed." in issues
        assert "openiban-at-update.timer is not active." in issues
    globals_["DATABASE"] = tmp_path / "absent.db"
    assert "Could not check country directory status." in check()

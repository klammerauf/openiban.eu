from datetime import timedelta

from openiban.directory_storage import list_directory_versions, lookup_directory
from openiban.directory_updates import update_directory
from openiban.storage import today
from tests.test_directories import CH_HEADER


def snapshot(effective):
    rows = [
        f"{n};{effective};N;;{n:06};{n};1;;Synthetic Bank;Street;1;8000;"
        "Zürich;CH;TESTCH22XXX;Y;Y;Y;N;N;N"
        for n in range(100, 700)
    ]
    return (CH_HEADER + "\r\n".join(rows) + "\r\n").encode()


def test_future_snapshot_waits_and_activates_on_effective_date(engine, tmp_path, monkeypatch):
    current_date = today()
    source = snapshot(current_date)
    monkeypatch.setattr(
        "openiban.directory_updates.download_directory",
        lambda _: (source, "https://api.six-group.com/api/epcd/bankmaster/v3/bankmaster_V3.csv"),
    )
    first = update_directory(engine, tmp_path, "CH")
    assert lookup_directory(engine, "CH", "00100")[1]["bic"] == "TESTCH22XXX"
    source = snapshot(current_date + timedelta(days=1))
    future = update_directory(engine, tmp_path, "CH")
    assert future["status"] == "staged"
    assert lookup_directory(engine, "CH", "00100")[0]["version"] == first["version"]

    from datetime import UTC, datetime

    class NextDay(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.combine(current_date + timedelta(days=1), datetime.min.time(), UTC)

    monkeypatch.setattr("openiban.directory_updates.datetime", NextDay)
    monkeypatch.setattr(
        "openiban.directory_storage.today", lambda: current_date + timedelta(days=1)
    )
    activated = update_directory(engine, tmp_path, "CH")
    assert activated["version"] == future["version"]
    assert lookup_directory(engine, "CH", "00100")[0]["version"] == future["version"]
    assert update_directory(engine, tmp_path, "CH")["status"] == "unchanged"
    assert len(list_directory_versions(engine, "CH")) == 2

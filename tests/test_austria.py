from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from openiban.api import create_app
from openiban.directories import SOURCES, parse_directory
from openiban.directory_storage import lookup_directory
from openiban.directory_updates import update_directory
from openiban.storage import today
from tests.test_directories import content, iban


def snapshot():
    lines = content("AT").splitlines()
    row = lines[-1]
    return (
        b"\n".join(
            lines[:-1] + [row.replace(b"00100", f"{i:05d}".encode()) for i in range(100, 600)]
        )
        + b"\n"
    )


def test_austria_parser():
    data = content("AT")
    parsed = parse_directory("AT", data)
    assert parsed.published_on == today()
    assert parsed.records[0].bank_code == "00100"
    assert parse_directory("AT", data.replace(b";00100;", b";100;")).records[0].bank_code == "00100"
    assert parsed.records[0].name == "Synthetic Bank Österreich"
    assert parsed.records[0].city == "Wien"
    assert parse_directory("AT", data.replace(b"TESTAT22", b"")).records[0].bic is None
    with pytest.raises(ValueError):
        parse_directory("AT", data + data.splitlines()[-1] + b"\n")
    with pytest.raises(ValueError):
        parse_directory("AT", data.replace(b"Bankleitzahl", b"Unknown"))


def test_austria_update(engine, tmp_path, monkeypatch):
    data = snapshot()
    url = SOURCES["AT"].download
    monkeypatch.setattr("openiban.directory_updates.download_directory", lambda _: (data, url))
    first = update_directory(engine, tmp_path, "AT")
    assert first["bank_rows"] == 500
    assert first["status"] == "updated"
    assert update_directory(engine, tmp_path, "AT")["status"] == "unchanged"
    with TestClient(create_app(engine)) as client:
        value = iban("AT", "00100" + "0" * 11)
        result = client.post("/v1/validate", json={"iban": value}).json()
        assert result["bank"]["bic"] == "TESTAT22"
        assert "CC BY 4.0" in result["data"]["disclaimer"]
    data = data.replace(b"Synthetic Bank", b"Changed Bank")
    with pytest.raises(ValueError, match="size/change"):
        update_directory(engine, tmp_path, "AT")
    assert lookup_directory(engine, "AT", "00100")[0]["version"] == first["version"]
    assert lookup_directory(engine, "AT", "00100", today() + timedelta(days=8))[1] is None

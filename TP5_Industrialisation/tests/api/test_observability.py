import json
from uuid import UUID

import pytest
from fastapi.testclient import TestClient


def test_request_logs(
    client: TestClient,
    capsys: pytest.CaptureFixture[str],
    valid_headers: dict[str, str],
) -> None:
    """Retrouver chaque requête dans les journaux JSON sans clé ni données."""
    ok = client.get("/health")
    rejected = client.post("/predict", json={"probe": "private-payload"})
    invalid = client.post(
        "/predict", json={"probe": "private-payload"}, headers=valid_headers
    )
    assert (ok.status_code, rejected.status_code, invalid.status_code) == (
        200,
        401,
        422,
    )
    request_ids = {
        UUID(response.headers["X-Request-ID"]) for response in (ok, rejected, invalid)
    }
    assert len(request_ids) == 3

    logs = capsys.readouterr().out
    events = [json.loads(line) for line in logs.splitlines()]
    completed = {
        event["request_id"]: event
        for event in events
        if event["event"] == "request_completed"
    }
    for response in (ok, rejected, invalid):
        event = completed[response.headers["X-Request-ID"]]
        assert event["status"] == response.status_code
        assert event["method"] == response.request.method
        assert event["duration_ms"] >= 0
    assert valid_headers["X-API-Key"] not in logs
    assert "private-payload" not in logs

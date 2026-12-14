"""Exercise the extra summary admission through the authenticated service API."""

from concurrent.futures import ThreadPoolExecutor

import httpx
from fastapi.testclient import TestClient

from service.persistence.journal import AdmissionError, admission
from service.summary.contracts import fingerprint
from tests.service.summary.test_api import AUTH, app, completion, request


def test_exhausted_summary_allows_only_one_extra_admission_and_replays(tmp_path, monkeypatch):
    provider_outcomes = iter(
        [
            httpx.Response(401, json={}),
            httpx.Response(401, json={}),
            httpx.Response(401, json={}),
            httpx.Response(
                200,
                json=completion({"overview": [{"text": "Test.", "event_ids": ["synthetic-one"]}]}),
            ),
        ]
    )
    calls = []

    def provider(http_request):
        calls.append(http_request.url.path)
        return next(provider_outcomes)

    with TestClient(
        app(tmp_path, provider, mode="live", provider_key="fake", free_tier_confirmed=True)
    ) as client:

        def send(body):
            return client.post("/v1/daily-summary-drafts", json=body, headers=AUTH)

        original = request()
        for i in range(3):
            assert send({**original, "request_id": f"failed-{i}"}).json()["status"] == "failed"
        assert (
            send({**original, "request_id": "normal"}).json()["error"]["code"]
            == "event_attempt_limit"
        )

        retry = {
            **original,
            "request_id": "extra",
            "retry_approval": {
                "predecessor_id": "failed-2",
                "actor": "admin",
                "reason": "Replaced expired provider credential",
            },
        }
        stale = {
            **retry,
            "retry_approval": {**retry["retry_approval"], "predecessor_id": "failed-1"},
        }
        assert send(stale).json()["error"]["code"] == "summary_retry_unavailable"
        assert (
            send({**retry, "job_id": "different-job"}).json()["error"]["code"]
            == "summary_retry_unavailable"
        )
        changed_origin = {
            **retry,
            "execution": {
                "task": "daily-summary",
                "profile_sha256": original["config_sha256"],
                "origin": "manual_api",
            },
        }
        assert send(changed_origin).json()["error"]["code"] == "job_configuration_mismatch"
        english = {**original["snapshot"], "language": "en"}
        assert (
            send(
                {**retry, "snapshot": english, "snapshot_sha256": fingerprint(english)}
            ).status_code
            == 422
        )

        def spending_denied(*args, **kwargs):
            raise AdmissionError("spending_limit", 429)

        with monkeypatch.context() as patch:
            patch.setattr(admission, "reserve_spending", spending_denied)
            assert send(retry).json()["error"]["code"] == "spending_limit"
        assert len(calls) == 3
        with client.app.state.service.journal.connection() as db:
            assert db.execute("SELECT COUNT(*) FROM summary_retry_overrides").fetchone()[0] == 0
            assert (
                db.execute("SELECT COUNT(*) FROM attempts WHERE request_id='extra'").fetchone()[0]
                == 0
            )

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(send, [retry, {**retry, "request_id": "extra-concurrent"}]))
        (success,) = [response for response in outcomes if response.status_code == 200]
        body = success.json()
        assert body["statistics"]["attempt_number"] == 4
        winner = {**retry, "request_id": body["request_id"]}
        assert send(winner).json()["replayed"] is True
        assert send({**retry, "request_id": "extra-again"}).status_code == 409
        assert len(calls) == 4
        with client.app.state.service.journal.connection() as db:
            audit = db.execute(
                "SELECT actor, predecessor_id FROM summary_retry_overrides"
            ).fetchone()
            assert tuple(audit) == ("admin", "failed-2")
            assert db.execute("SELECT count(*) FROM summary_retry_overrides").fetchone()[0] == 1

from datetime import timedelta

import httpx
import pytest
from pydantic import ValidationError

from intelligence.ollama.reports import ModelSettings, Question, render, select_model
from intelligence.reconciliation.metrics import Interval, summarize


def test_calendar_bounds() -> None:
    query = Question(anchor="2026-03-08", timezone="America/New_York")
    a, b = query.bounds()
    assert b - a == timedelta(hours=23)
    query.period = "weekly"
    a, b = query.bounds()
    assert b - a == timedelta(hours=167)
    query.period = "monthly"
    a, b = query.bounds()
    assert b - a == timedelta(days=31, hours=-1)


@pytest.mark.parametrize(
    "content",
    [
        '{"evidence":"invented","action":"compare"}',
        '{"evidence":"activity","action":"run"}',
        "not JSON",
        '{"evidence":"activity","action":"compare","minutes":123}',
    ],
)
def test_reject_untrusted_model(monkeypatch: pytest.MonkeyPatch, content: str) -> None:
    def post(*args: object, **kwargs: object) -> httpx.Response:
        return httpx.Response(
            200,
            request=httpx.Request("POST", "http://localhost"),
            json={"message": {"content": content}},
        )

    monkeypatch.setattr(httpx.Client, "post", post)
    assert (
        select_model(
            "question",
            {"activity": "Observed"},
            ModelSettings(lifeapi_ollama_url="http://127.0.0.1"),
        )
        is None
    )


def test_only_local() -> None:
    with pytest.raises(ValidationError):
        ModelSettings(lifeapi_ollama_url="https://outside.test")


def test_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    def offline(*args: object, **kwargs: object) -> None:
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(httpx.Client, "post", offline)
    stats = summarize([Interval(0, 60000, "phone", "reader", "Deep work")], 0, 60000)
    report = render(
        Question(anchor="2026-01-01", timezone="UTC", question="focus?"),
        {"current": stats, "previous": stats},
        {"items": []},
        {"items": []},
        ModelSettings(lifeapi_ollama_url="http://127.0.0.1"),
    )
    assert report["model_name"] is None
    assert report["evidence_refs"] == ["focus"]
    assert "1.0 min" in report["summary"]

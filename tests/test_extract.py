import pytest
import requests

from pipeline import extract


class FakeResponse:
    def __init__(self, payload=None, fail=False):
        self.payload, self.fail = payload, fail

    def raise_for_status(self):
        if self.fail:
            raise requests.HTTPError("500 Server Error")

    def json(self):
        return self.payload


def test_retries_then_succeeds(monkeypatch):
    responses = [FakeResponse(fail=True), FakeResponse(fail=True), FakeResponse({"ok": 1})]
    monkeypatch.setattr(extract.requests, "get", lambda *a, **k: responses.pop(0))
    monkeypatch.setattr(extract.time, "sleep", lambda s: None)
    assert extract.extract_weather(64.1, -21.9) == {"ok": 1}
    assert responses == []  # all three attempts were used


def test_raises_after_all_retries_fail(monkeypatch):
    monkeypatch.setattr(extract.requests, "get", lambda *a, **k: FakeResponse(fail=True))
    monkeypatch.setattr(extract.time, "sleep", lambda s: None)
    with pytest.raises(requests.HTTPError):
        extract.extract_weather(64.1, -21.9)

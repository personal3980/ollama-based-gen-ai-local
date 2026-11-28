import httpx
import pytest
from fastapi.testclient import TestClient

from backend import main

client = TestClient(main.app)
RealAsyncClient = httpx.AsyncClient


def mock_ollama(monkeypatch, handler):
    monkeypatch.setattr(main.httpx, "AsyncClient", lambda **kwargs: RealAsyncClient(
        transport=httpx.MockTransport(handler), **kwargs))


def test_chat_passes_history_and_model(monkeypatch):
    def handler(request):
        import json
        payload = json.loads(request.content)
        assert payload["model"] == main.MODEL
        assert payload["messages"][-1] == {"role": "user", "content": "Hello"}
        assert payload["stream"] is False
        return httpx.Response(200, json={"message": {"content": "Hi!"}})
    mock_ollama(monkeypatch, handler)
    response = client.post("/chat", json={"messages": [{"role": "user", "content": "Hello"}]})
    assert response.status_code == 200
    assert response.json()["content"] == "Hi!"


@pytest.mark.parametrize("status, body, expected", [
    (404, {"error": "missing"}, 502),
    (500, {"error": "failed"}, 502),
    (200, {"message": {"content": ""}}, 502),
])
def test_upstream_failures(monkeypatch, status, body, expected):
    mock_ollama(monkeypatch, lambda request: httpx.Response(status, json=body))
    assert client.post("/chat", json={"messages": [{"role": "user", "content": "hi"}]}).status_code == expected


@pytest.mark.parametrize("error, expected", [(httpx.ConnectError, 503), (httpx.ReadTimeout, 504)])
def test_connection_errors(monkeypatch, error, expected):
    def handler(request):
        raise error("unavailable", request=request)
    mock_ollama(monkeypatch, handler)
    assert client.post("/chat", json={"messages": [{"role": "user", "content": "hi"}]}).status_code == expected


@pytest.mark.parametrize("messages", [[], [{"role": "system", "content": "hi"}],
                                        [{"role": "user", "content": ""}],
                                        [{"role": "assistant", "content": "hi"}]])
def test_invalid_messages(messages):
    assert client.post("/chat", json={"messages": messages}).status_code == 422


@pytest.mark.parametrize("models, status", [([{"name": main.MODEL}], "ready"), ([], "model_missing")])
def test_health(monkeypatch, models, status):
    mock_ollama(monkeypatch, lambda request: httpx.Response(200, json={"models": models}))
    assert client.get("/health").json()["status"] == status

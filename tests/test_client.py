import httpx, pytest
from weeek_client import WeekClient, WeekError

def make_client(handler):
    http = httpx.Client(base_url=WeekClient.BASE, transport=httpx.MockTransport(handler))
    return WeekClient(token="t", http_client=http)

def test_missing_token_raises(monkeypatch):
    monkeypatch.delenv("WEEEK_API_TOKEN", raising=False)
    with pytest.raises(WeekError):
        WeekClient(token=None)

def test_request_returns_payload_on_success():
    def handler(req):
        assert req.headers["Authorization"] == "Bearer t"
        return httpx.Response(200, json={"success": True, "projects": [{"id": 3, "title": "Обучение"}]})
    c = make_client(handler)
    assert c._request("GET", "/tm/projects")["projects"][0]["id"] == 3

def test_request_raises_on_success_false():
    def handler(req):
        return httpx.Response(200, json={"success": False, "errors": {"x": ["bad"]}})
    c = make_client(handler)
    with pytest.raises(WeekError):
        c._request("GET", "/tm/projects")

def test_request_raises_on_401():
    def handler(req):
        return httpx.Response(401, json={"success": False})
    c = make_client(handler)
    with pytest.raises(WeekError):
        c._request("GET", "/tm/projects")

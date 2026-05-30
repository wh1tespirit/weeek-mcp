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

def test_list_tasks_paginates():
    pages = [
        {"success": True, "tasks": [{"id": 1}, {"id": 2}], "hasMore": True},
        {"success": True, "tasks": [{"id": 3}], "hasMore": False},
    ]
    calls = {"n": 0}
    def handler(req):
        i = calls["n"]; calls["n"] += 1
        return httpx.Response(200, json=pages[i])
    c = make_client(handler)
    tasks = c.list_tasks(3)
    assert [t["id"] for t in tasks] == [1, 2, 3]

def test_resolve_project_by_name():
    def handler(req):
        return httpx.Response(200, json={"success": True, "projects": [
            {"id": 2, "title": "l"}, {"id": 3, "title": "Обучение"}]})
    c = make_client(handler)
    assert c.resolve_project("Обучение") == 3
    assert c.resolve_project(3) == 3

def test_resolve_project_unknown_raises():
    def handler(req):
        return httpx.Response(200, json={"success": True, "projects": [{"id": 2, "title": "l"}]})
    c = make_client(handler)
    with pytest.raises(WeekError):
        c.resolve_project("nope")

def test_create_task_builds_body():
    captured = {}
    def handler(req):
        import json as _j
        captured.update(_j.loads(req.content))
        return httpx.Response(200, json={"success": True, "task": {"id": 99}})
    c = make_client(handler)
    t = c.create_task(3, 3, 8, "Learn X", description="d", priority=2)
    assert t["id"] == 99
    assert captured == {"title": "Learn X", "projectId": 3, "boardId": 3,
                        "boardColumnId": 8, "type": "action", "description": "d", "priority": 2}

def test_log_time_injects_user_id():
    captured = {}
    def handler(req):
        import json as _j
        if req.url.path.endswith("/members"):
            return httpx.Response(200, json={"success": True, "members": [{"id": "U1"}]})
        captured.update(_j.loads(req.content))
        return httpx.Response(200, json={"success": True, "data": {"durationSeconds": 900}})
    c = make_client(handler)
    res = c.log_time(99, 15, date="2026-05-30", comment="x")
    assert res["durationSeconds"] == 900
    assert captured == {"userId": "U1", "duration": 15, "date": "2026-05-30", "comment": "x"}

def test_update_task_drops_none():
    captured = {}
    def handler(req):
        import json as _j
        captured.update(_j.loads(req.content))
        return httpx.Response(200, json={"success": True, "task": {"id": 5}})
    c = make_client(handler)
    c.update_task(5, title="New", priority=None, boardColumnId=9)
    assert captured == {"title": "New", "boardColumnId": 9}

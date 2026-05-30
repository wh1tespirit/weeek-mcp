import os
import httpx


class WeekError(Exception):
    pass


class WeekClient:
    BASE = "https://api.weeek.net/public/v1"

    def __init__(self, token=None, http_client=None):
        self.token = token if token is not None else os.environ.get("WEEEK_API_TOKEN")
        if not self.token:
            raise WeekError("WEEEK_API_TOKEN is not set — put it in .env")
        self._client = http_client or httpx.Client(
            base_url=self.BASE,
            headers={"Authorization": f"Bearer {self.token}"},
            timeout=30,
        )
        self._me_id = None

    def _request(self, method, path, *, params=None, json=None):
        resp = self._client.request(
            method, path, params=params, json=json,
            headers={"Authorization": f"Bearer {self.token}"},
        )
        if resp.status_code == 401:
            raise WeekError("401 Unauthorized — check WEEEK_API_TOKEN")
        try:
            data = resp.json()
        except Exception:
            raise WeekError(f"Non-JSON response ({resp.status_code}) for {method} {path}")
        if not data.get("success"):
            raise WeekError(f"Weeek API error {method} {path}: {data.get('errors') or data}")
        return data

    def list_projects(self):
        return self._request("GET", "/tm/projects")["projects"]

    def list_boards(self, project_id):
        return self._request("GET", "/tm/boards", params={"projectId": project_id})["boards"]

    def list_columns(self, board_id):
        return self._request("GET", "/tm/board-columns", params={"boardId": board_id})["boardColumns"]

    def get_task(self, task_id):
        return self._request("GET", f"/tm/tasks/{task_id}")["task"]

    def me_id(self):
        if self._me_id is None:
            members = self._request("GET", "/ws/members")["members"]
            self._me_id = members[0]["id"]
        return self._me_id

    def list_tasks(self, project_id, per_page=1000):
        tasks, offset = [], 0
        while True:
            data = self._request("GET", "/tm/tasks",
                                  params={"projectId": project_id, "perPage": per_page, "offset": offset})
            batch = data["tasks"]
            tasks.extend(batch)
            if not data.get("hasMore") or not batch:
                break
            offset += len(batch)
        return tasks

    def resolve_project(self, project):
        if isinstance(project, int) or (isinstance(project, str) and project.isdigit()):
            return int(project)
        projects = self.list_projects()
        m = [p for p in projects if p["title"].lower() == str(project).lower()]
        if not m:
            raise WeekError(f"Project '{project}' not found. Available: {[p['title'] for p in projects]}")
        return m[0]["id"]

    def resolve_column(self, board_id, column):
        if isinstance(column, int) or (isinstance(column, str) and column.isdigit()):
            return int(column)
        cols = self.list_columns(board_id)
        m = [c for c in cols if c["name"].lower() == str(column).lower()]
        if not m:
            raise WeekError(f"Column '{column}' not found on board {board_id}. Available: {[c['name'] for c in cols]}")
        return m[0]["id"]

    def create_task(self, project_id, board_id, board_column_id, title,
                    description=None, priority=None, due_date=None, tags=None):
        body = {"title": title, "projectId": project_id, "boardId": board_id,
                "boardColumnId": board_column_id, "type": "action"}
        if description is not None:
            body["description"] = description
        if priority is not None:
            body["priority"] = priority
        if due_date is not None:
            body["dueDate"] = due_date
        if tags is not None:
            body["tags"] = tags
        return self._request("POST", "/tm/tasks", json=body)["task"]

    def update_task(self, task_id, **fields):
        body = {k: v for k, v in fields.items() if v is not None}
        return self._request("PUT", f"/tm/tasks/{task_id}", json=body)["task"]

    def complete_task(self, task_id):
        return self._request("POST", f"/tm/tasks/{task_id}/complete")

    def delete_task(self, task_id):
        return self._request("DELETE", f"/tm/tasks/{task_id}")

    def log_time(self, task_id, minutes, date=None, comment=None):
        body = {"userId": self.me_id(), "duration": minutes}
        if date is not None:
            body["date"] = date
        if comment is not None:
            body["comment"] = comment
        return self._request("POST", f"/tm/tasks/{task_id}/time-entries", json=body)["data"]

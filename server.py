import os
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

from weeek_client import WeekClient, WeekError
import reports

mcp = FastMCP("weeek")
_client = None


def client():
    global _client
    if _client is None:
        _client = WeekClient()
    return _client


@mcp.tool()
def list_projects() -> list:
    """Список проектов Weeek (id и название)."""
    return [{"id": p["id"], "title": p["title"]} for p in client().list_projects()]


@mcp.tool()
def list_boards(project: str) -> dict:
    """Доски проекта (id или имя) и колонки каждой доски."""
    c = client()
    pid = c.resolve_project(project)
    boards = c.list_boards(pid)
    out = []
    for b in boards:
        cols = c.list_columns(b["id"])
        out.append({"id": b["id"], "name": b["name"],
                    "columns": [{"id": x["id"], "name": x["name"]} for x in cols]})
    return {"projectId": pid, "boards": out}


@mcp.tool()
def list_tasks(project: str, only_completed: bool = False,
               date_from: str = None, date_to: str = None) -> list:
    """Задачи проекта с колонкой, статусом, приоритетом и суммой времени (минуты)."""
    c = client()
    pid = c.resolve_project(project)
    col_names = {}
    for b in c.list_boards(pid):
        for x in c.list_columns(b["id"]):
            col_names[x["id"]] = x["name"]
    tasks = c.list_tasks(pid)
    out = []
    for t in tasks:
        if only_completed and not t.get("isCompleted"):
            continue
        secs = sum(e.get("durationSeconds", 0) for e in (t.get("timeEntries") or [])
                   if reports._in_range(e.get("date", ""), date_from, date_to))
        out.append({
            "id": t["id"], "title": t["title"],
            "column": col_names.get(t.get("boardColumnId"), t.get("boardColumnId")),
            "completed": t.get("isCompleted"), "priority": t.get("priority"),
            "dueDate": t.get("dueDate"), "minutes": round(secs / 60),
        })
    return out


@mcp.tool()
def get_task(task_id: int) -> dict:
    """Полная карточка задачи, включая все записи времени."""
    return client().get_task(task_id)


@mcp.tool()
def create_task(project: str, board: int, title: str, column: str = None,
                description: str = None, priority: int = None,
                due_date: str = None, tags: list = None) -> dict:
    """Создать задачу. column — имя/id колонки (по умолчанию первая колонка доски)."""
    c = client()
    pid = c.resolve_project(project)
    if column is None:
        column_id = c.list_columns(board)[0]["id"]
    else:
        column_id = c.resolve_column(board, column)
    return c.create_task(pid, board, column_id, title,
                         description=description, priority=priority,
                         due_date=due_date, tags=tags)


@mcp.tool()
def update_task(task_id: int, title: str = None, column: str = None,
                priority: int = None, due_date: str = None,
                description: str = None) -> dict:
    """Изменить задачу. column — имя/id колонки (перенос между колонками)."""
    c = client()
    fields = {"title": title, "priority": priority, "dueDate": due_date, "description": description}
    if column is not None:
        task = c.get_task(task_id)
        fields["boardColumnId"] = c.resolve_column(task["boardId"], column)
    return c.update_task(task_id, **fields)


@mcp.tool()
def complete_task(task_id: int) -> dict:
    """Пометить задачу выполненной."""
    return client().complete_task(task_id)


@mcp.tool()
def log_time(task_id: int, minutes: int, date: str = None, comment: str = None) -> dict:
    """Добавить запись потраченного времени (в минутах) к задаче."""
    return client().log_time(task_id, minutes, date=date, comment=comment)


@mcp.tool()
def time_report(project: str, group_by: str = "week",
                date_from: str = None, date_to: str = None) -> dict:
    """Сводка по времени: агрегация (week/day/column/task/tag) + число закрытых задач."""
    c = client()
    pid = c.resolve_project(project)
    col_names = {}
    for b in c.list_boards(pid):
        for x in c.list_columns(b["id"]):
            col_names[x["id"]] = x["name"]
    tasks = c.list_tasks(pid)
    agg = reports.aggregate(tasks, group_by=group_by, date_from=date_from,
                            date_to=date_to, column_names=col_names)
    lines = [f"{k}: {reports.fmt_hm(v)}" for k, v in sorted(agg.items())]
    total = sum(agg.values())
    return {
        "group_by": group_by,
        "breakdown": {k: round(v / 60) for k, v in agg.items()},
        "total_minutes": round(total / 60),
        "completed_tasks": reports.completed_count(tasks, date_from, date_to),
        "text": "\n".join(lines) + f"\nИтого: {reports.fmt_hm(total)}",
    }


if __name__ == "__main__":
    mcp.run()

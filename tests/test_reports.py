import reports

TASKS = [
    {"title": "A", "boardColumnId": 10, "isCompleted": True, "completedAt": "2026-05-30T09:00:00Z",
     "tags": [], "timeEntries": [
         {"date": "2026-05-25", "durationSeconds": 600},
         {"date": "2026-05-30", "durationSeconds": 1800}]},
    {"title": "B", "boardColumnId": 9, "isCompleted": False, "completedAt": None,
     "tags": [], "timeEntries": [{"date": "2026-05-30", "durationSeconds": 1200}]},
]

def test_aggregate_by_task():
    out = reports.aggregate(TASKS, group_by="task")
    assert out == {"A": 2400, "B": 1200}

def test_aggregate_by_day():
    out = reports.aggregate(TASKS, group_by="day")
    assert out == {"2026-05-25": 600, "2026-05-30": 3000}

def test_aggregate_by_column_uses_names():
    out = reports.aggregate(TASKS, group_by="column", column_names={10: "Готово", 9: "В работе"})
    assert out == {"Готово": 2400, "В работе": 1200}

def test_aggregate_date_filter():
    out = reports.aggregate(TASKS, group_by="task", date_from="2026-05-30", date_to="2026-05-30")
    assert out == {"A": 1800, "B": 1200}

def test_aggregate_by_week():
    out = reports.aggregate(TASKS, group_by="week")
    # 2026-05-25 and 2026-05-30 are both ISO week 22 of 2026
    assert out == {"2026-W22": 3600}

def test_completed_count_with_date_filter():
    assert reports.completed_count(TASKS) == 1
    assert reports.completed_count(TASKS, date_from="2026-06-01") == 0

def test_fmt_hm():
    assert reports.fmt_hm(3600) == "1ч 0м"
    assert reports.fmt_hm(2400) == "0ч 40м"

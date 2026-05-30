from collections import defaultdict
from datetime import date as _date


def _in_range(d, date_from, date_to):
    if date_from and d < date_from:
        return False
    if date_to and d > date_to:
        return False
    return True


def iso_week(d):
    y, m, day = (int(x) for x in d.split("-"))
    yr, wk, _ = _date(y, m, day).isocalendar()
    return f"{yr}-W{wk:02d}"


def aggregate(tasks, group_by="week", date_from=None, date_to=None, column_names=None):
    column_names = column_names or {}
    buckets = defaultdict(int)
    for t in tasks:
        for e in t.get("timeEntries") or []:
            d = e.get("date")
            sec = e.get("durationSeconds", 0)
            if not d or not _in_range(d, date_from, date_to):
                continue
            if group_by == "day":
                key = d
            elif group_by == "week":
                key = iso_week(d)
            elif group_by == "task":
                key = t.get("title", str(t.get("id")))
            elif group_by == "column":
                cid = t.get("boardColumnId")
                key = column_names.get(cid, str(cid))
            elif group_by == "tag":
                tags = t.get("tags") or []
                for tag in (tags or [None]):
                    buckets[str(tag) if tag is not None else "(no tag)"] += sec
                continue
            else:
                raise ValueError(f"unknown group_by: {group_by}")
            buckets[key] += sec
    return dict(buckets)


def completed_count(tasks, date_from=None, date_to=None):
    n = 0
    for t in tasks:
        if not t.get("isCompleted"):
            continue
        c = t.get("completedAt")
        if c and not _in_range(c[:10], date_from, date_to):
            continue
        n += 1
    return n


def fmt_hm(seconds):
    m = round(seconds / 60)
    return f"{m // 60}ч {m % 60}м"

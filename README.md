# weeek-mcp

Локальный MCP-сервер для Weeek (app.weeek.net). Инструменты: list_projects, list_boards,
list_tasks, get_task, create_task, update_task, complete_task, log_time, time_report.

## Установка
1. `python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -r requirements.txt`
2. Скопировать `.env.example` в `.env`, вписать `WEEEK_API_TOKEN` (Weeek -> настройки -> API).

## Подключение к Claude Code (user-scope, доступно во всех проектах)
```
claude mcp add weeek --scope user -- "C:\Users\wh1tespirit\mcp-servers\weeek-mcp\.venv\Scripts\python.exe" "C:\Users\wh1tespirit\mcp-servers\weeek-mcp\server.py"
```
Проверка: `claude mcp list` -> weeek: connected.

## Тесты
`.\.venv\Scripts\python.exe -m pytest -v`

## Безопасность
Токен хранится только в `.env` (в `.gitignore`). Не коммитить.

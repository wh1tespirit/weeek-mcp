# 🗂️ weeek-mcp

> MCP-сервер для работы с [Weeek](https://app.weeek.net) прямо из Claude Code и других MCP-клиентов.

Управляй задачами, досками и учётом времени голосом или текстом — без открытия браузера.

---

## 🛠️ Инструменты

| Инструмент | Описание |
|---|---|
| `list_projects` | Список всех проектов |
| `list_boards` | Доски и колонки проекта |
| `list_tasks` | Задачи проекта с фильтрацией по дате и статусу |
| `get_task` | Полная карточка задачи |
| `create_task` | Создать новую задачу |
| `update_task` | Изменить задачу (название, колонку, приоритет) |
| `complete_task` | Пометить задачу выполненной ✅ |
| `log_time` | Добавить запись времени к задаче ⏱️ |
| `time_report` | Сводка по времени с группировкой |

---

## ⚡ Установка

**1. Создать виртуальное окружение и установить зависимости**

```bash
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**2. Настроить токен**

Скопируй `.env.example` в `.env` и вставь свой токен:

```bash
cp .env.example .env
```

```env
WEEEK_API_TOKEN=your_token_here
```

> Токен можно получить в Weeek: **Настройки → API**

---

## 🔌 Подключение к Claude Code

Добавить сервер в user-scope (доступен во всех проектах):

```bash
claude mcp add weeek --scope user -- \
  "C:\Users\wh1tespirit\mcp-servers\weeek-mcp\.venv\Scripts\python.exe" \
  "C:\Users\wh1tespirit\mcp-servers\weeek-mcp\server.py"
```

Проверить подключение:

```bash
claude mcp list
# weeek: connected ✓
```

---

## 🧪 Тесты

```bash
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 🔒 Безопасность

- Токен хранится только в `.env`, который добавлен в `.gitignore`
- Никогда не коммить `.env` в репозиторий

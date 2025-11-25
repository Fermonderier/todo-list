## FastAPI ToDo (минимальный пример)

Простой ToDo API на FastAPI с базовыми CRUD-операциями и хранением в памяти процесса.

### Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Запуск

```bash
uvicorn app.main:app --reload
```

Приложение будет доступно на `http://127.0.0.1:8000`.

Документация (Swagger UI): `http://127.0.0.1:8000/docs`  
Альтернатива (ReDoc): `http://127.0.0.1:8000/redoc`

### Запуск через Docker

Собрать и запустить всё (API + фронтенд):
```bash
docker compose up --build
```

- API: `http://127.0.0.1:8000`
- Фронтенд: `http://127.0.0.1:8080`

Остановить:
```bash
docker compose down
```

### Структура контейнеров
- Бэкенд: Python 3.11 + Uvicorn (`Dockerfile`)
- Фронтенд: Nginx (`frontend/Dockerfile`) со статикой (`frontend/index.html`, `main.js`, `styles.css`)

### Эндпоинты

- GET `/health` — проверка статуса.
- GET `/todos?completed=true|false` — список задач, с опциональной фильтрацией по статусу.
- POST `/todos` — создать задачу.
- GET `/todos/{id}` — получить задачу по id.
- PUT `/todos/{id}` — заменить задачу целиком.
- PATCH `/todos/{id}` — частично обновить задачу.
- DELETE `/todos/{id}` — удалить задачу.
- POST `/todos/{id}/toggle` — переключить статус `completed`.

### Примеры запросов (curl)

Создать:
```bash
curl -X POST http://127.0.0.1:8000/todos \
  -H "Content-Type: application/json" \
  -d '{"title":"Купить молоко","description":"и хлеб","completed":false}'
```

Список:
```bash
curl http://127.0.0.1:8000/todos
```

Получить по id:
```bash
curl http://127.0.0.1:8000/todos/1
```

Обновить целиком:
```bash
curl -X PUT http://127.0.0.1:8000/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"title":"Купить фрукты","description":"яблоки и бананы","completed":true}'
```

Частично обновить:
```bash
curl -X PATCH http://127.0.0.1:8000/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"completed":false}'
```

Переключить статус:
```bash
curl -X POST http://127.0.0.1:8000/todos/1/toggle
```

Удалить:
```bash
curl -X DELETE http://127.0.0.1:8000/todos/1
```

Аутентификация отсутствует; API открыт (in-memory данные).

### Заметки
- Данные хранятся в памяти процесса и будут потеряны при перезапуске сервера.
- Для постоянного хранения можно заменить in-memory на БД (например, SQLite/SQLModel).




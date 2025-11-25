from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Simple ToDo API", version="1.0.0")

# --- CORS (для фронтенда, если он есть) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Модели ---
class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    completed: bool = False


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    completed: Optional[bool] = None


class Todo(TodoCreate):
    id: int


# --- Хранилище в памяти ---
_todos: Dict[int, Todo] = {}
_next_id: int = 1


def _generate_id() -> int:
    global _next_id
    new_id = _next_id
    _next_id += 1
    return new_id


# --- Роуты ---
@app.get("/health", tags=["health"])
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/todos", response_model=List[Todo], tags=["todos"])
def list_todos(completed: Optional[bool] = Query(default=None)) -> List[Todo]:
    items = list(_todos.values())
    if completed is not None:
        items = [t for t in items if t.completed == completed]
    items.sort(key=lambda t: t.id)
    return items


@app.post("/todos", response_model=Todo, status_code=201, tags=["todos"])
def create_todo(payload: TodoCreate) -> Todo:
    todo = Todo(id=_generate_id(), **payload.model_dump())
    _todos[todo.id] = todo
    return todo


@app.get("/todos/{todo_id}", response_model=Todo, tags=["todos"])
def get_todo(todo_id: int) -> Todo:
    todo = _todos.get(todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@app.put("/todos/{todo_id}", response_model=Todo, tags=["todos"])
def replace_todo(todo_id: int, payload: TodoCreate) -> Todo:
    if todo_id not in _todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo = Todo(id=todo_id, **payload.model_dump())
    _todos[todo_id] = todo
    return todo


@app.patch("/todos/{todo_id}", response_model=Todo, tags=["todos"])
def update_todo(todo_id: int, payload: TodoUpdate) -> Todo:
    existing = _todos.get(todo_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Todo not found")
    update_data = payload.model_dump(exclude_unset=True)
    updated = existing.model_copy(update=update_data)
    _todos[todo_id] = updated
    return updated


@app.delete("/todos/{todo_id}", status_code=204, tags=["todos"])
def delete_todo(todo_id: int) -> None:
    if todo_id not in _todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    del _todos[todo_id]
    return None


@app.post("/todos/{todo_id}/toggle", response_model=Todo, tags=["todos"])
def toggle_todo(todo_id: int) -> Todo:
    existing = _todos.get(todo_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Todo not found")
    updated = existing.model_copy(update={"completed": not existing.completed})
    _todos[todo_id] = updated
    return updated

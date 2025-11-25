const API_BASE = (window.API_BASE || "http://localhost:8000").replace(/\/+$/, "");

const listEl = document.getElementById("list");
const formEl = document.getElementById("create-form");
const titleEl = document.getElementById("title");
const descEl = document.getElementById("description");
const filterButtons = document.querySelectorAll(".filters button");

let currentFilter = "all";

function createTodoItemElement(todo) {
  const li = document.createElement("li");
  li.className = todo.completed ? "completed" : "";
  li.dataset.id = todo.id;

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.checked = todo.completed;
  checkbox.addEventListener("change", async () => {
    await fetch(`${API_BASE}/todos/${todo.id}/toggle`, { method: "POST" });
    await refresh();
  });

  const title = document.createElement("span");
  title.className = "title";
  title.textContent = todo.title;

  const desc = document.createElement("span");
  desc.className = "desc";
  desc.textContent = todo.description || "";

  const editBtn = document.createElement("button");
  editBtn.textContent = "Изм.";
  editBtn.addEventListener("click", async () => {
    const newTitle = prompt("Новый заголовок", todo.title);
    if (newTitle === null) return;
    const newDesc = prompt("Новое описание", todo.description || "");
    const body = { title: newTitle, description: newDesc, completed: todo.completed };
    await fetch(`${API_BASE}/todos/${todo.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    await refresh();
  });

  const delBtn = document.createElement("button");
  delBtn.textContent = "Удалить";
  delBtn.addEventListener("click", async () => {
    await fetch(`${API_BASE}/todos/${todo.id}`, { method: "DELETE" });
    await refresh();
  });

  li.append(checkbox, title, desc, editBtn, delBtn);
  return li;
}

async function fetchTodos() {
  let url = `${API_BASE}/todos`;
  if (currentFilter === "active") url += "?completed=false";
  if (currentFilter === "completed") url += "?completed=true";
  const res = await fetch(url);
  if (!res.ok) throw new Error("Failed to load todos");
  return res.json();
}

async function refresh() {
  const todos = await fetchTodos();
  listEl.innerHTML = "";
  todos.forEach((t) => listEl.appendChild(createTodoItemElement(t)));
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = titleEl.value.trim();
  const description = descEl.value.trim() || null;
  if (!title) return;
  const body = { title, description, completed: false };
  await fetch(`${API_BASE}/todos`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  titleEl.value = "";
  descEl.value = "";
  await refresh();
});

filterButtons.forEach((btn) =>
  btn.addEventListener("click", () => {
    filterButtons.forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentFilter = btn.dataset.filter;
    refresh();
  })
);

refresh().catch((e) => console.error(e));



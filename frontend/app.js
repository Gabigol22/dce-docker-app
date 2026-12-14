// All requests go to /api/... and nginx forwards them to the backend container
const list = document.getElementById("tasks");

async function checkHealth() {
  const el = document.getElementById("health");
  try {
    const res = await fetch("/health");
    const data = await res.json();
    el.textContent = data.status;
    el.className = "ok";
  } catch (e) {
    el.textContent = "unavailable";
    el.className = "error";
  }
}

async function loadTasks() {
  const res = await fetch("/api/tasks");
  const tasks = await res.json();
  list.innerHTML = "";
  for (const t of tasks) {
    const li = document.createElement("li");
    if (t.done) li.className = "done";

    const span = document.createElement("span");
    span.textContent = t.title;
    li.appendChild(span);

    const toggle = document.createElement("button");
    toggle.textContent = t.done ? "Undo" : "Done";
    toggle.onclick = async () => {
      await fetch(`/api/tasks/${t.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ done: !t.done }),
      });
      loadTasks();
    };
    li.appendChild(toggle);

    const del = document.createElement("button");
    del.textContent = "Delete";
    del.onclick = async () => {
      await fetch(`/api/tasks/${t.id}`, { method: "DELETE" });
      loadTasks();
    };
    li.appendChild(del);

    list.appendChild(li);
  }
}

document.getElementById("new-task").onsubmit = async (e) => {
  e.preventDefault();
  const input = document.getElementById("title");
  await fetch("/api/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: input.value }),
  });
  input.value = "";
  loadTasks();
};

checkHealth();
loadTasks();

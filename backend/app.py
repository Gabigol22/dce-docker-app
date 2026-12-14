from flask import Flask, jsonify, request

app = Flask(__name__)

# Simple in-memory storage (enough for this assignment)
tasks = {
    1: {"id": 1, "title": "Learn Docker", "done": True},
    2: {"id": 2, "title": "Learn Kubernetes", "done": False},
}
next_id = 3


@app.get("/health")
def health():
    """Health check used by Docker / Kubernetes."""
    return jsonify(status="ok"), 200


@app.get("/api/tasks")
def list_tasks():
    return jsonify(list(tasks.values()))


@app.get("/api/tasks/<int:task_id>")
def get_task(task_id):
    task = tasks.get(task_id)
    if task is None:
        return jsonify(error="task not found"), 404
    return jsonify(task)


@app.post("/api/tasks")
def create_task():
    global next_id
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 400
    task = {"id": next_id, "title": title, "done": False}
    tasks[next_id] = task
    next_id += 1
    return jsonify(task), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    task = tasks.get(task_id)
    if task is None:
        return jsonify(error="task not found"), 404
    data = request.get_json(silent=True) or {}
    if "title" in data:
        task["title"] = str(data["title"]).strip() or task["title"]
    if "done" in data:
        task["done"] = bool(data["done"])
    return jsonify(task)


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    if tasks.pop(task_id, None) is None:
        return jsonify(error="task not found"), 404
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

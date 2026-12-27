import { useEffect, useState } from "react";
import { api } from "./api.js";

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function load() {
    try {
      setTasks(await api.list());
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function run(action) {
    try {
      await action();
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  function handleAdd(e) {
    e.preventDefault();
    if (!title.trim()) return;
    run(async () => {
      await api.create({ title: title.trim(), description: description.trim() });
      setTitle("");
      setDescription("");
    });
  }

  const toggle = (task) =>
    run(() => api.update(task.id, { completed: !task.completed }));
  const remove = (id) => run(() => api.remove(id));

  return (
    <main className="container">
      <h1>Task Manager</h1>

      <form className="add-form" onSubmit={handleAdd}>
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="What needs doing?"
          aria-label="Task title"
        />
        <input
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Description (optional)"
          aria-label="Task description"
        />
        <button type="submit">Add</button>
      </form>

      {error && <p className="error">{error}</p>}

      {loading ? (
        <p className="muted">Loading…</p>
      ) : tasks.length === 0 ? (
        <p className="muted">No tasks yet.</p>
      ) : (
        <ul className="task-list">
          {tasks.map((task) => (
            <li key={task.id} className={task.completed ? "done" : ""}>
              <label>
                <input
                  type="checkbox"
                  checked={task.completed}
                  onChange={() => toggle(task)}
                />
                <span>
                  <strong>{task.title}</strong>
                  {task.description && <small>{task.description}</small>}
                </span>
              </label>
              <button className="delete" onClick={() => remove(task.id)} aria-label="Delete task">
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}

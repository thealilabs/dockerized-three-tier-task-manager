// All calls go through /api. In Docker, nginx proxies it to the backend container.
const BASE = "/api";

async function request(method, path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

export const api = {
  list: () => request("GET", "/tasks"),
  create: (task) => request("POST", "/tasks", task),
  update: (id, task) => request("PUT", `/tasks/${id}`, task),
  remove: (id) => request("DELETE", `/tasks/${id}`),
};

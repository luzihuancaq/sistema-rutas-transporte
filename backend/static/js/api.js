const API_BASE = "/api";

async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem("access_token");
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && token && !endpoint.includes("/auth/login")) {
    cerrarSesion();
    return null;
  }

  const data = await response.json();
  return { status: response.status, ok: response.ok, data };
}
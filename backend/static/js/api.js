const API_BASE = "/api";

function getSession() {
  const token = localStorage.getItem("access_token");
  const userStr = localStorage.getItem("usuario");
  if (!token || !userStr) return null;
  try {
    return { token, usuario: JSON.parse(userStr) };
  } catch {
    return null;
  }
}

function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("usuario");
  window.location.href = "/login";
}

// Helper universal para peticiones a la API con JWT automático
async function apiFetch(endpoint, options = {}) {
  const session = getSession();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (session?.token) {
    headers["Authorization"] = `Bearer ${session.token}`;
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && session) {
    logout();
    return null;
  }

  return response.json();
}

function showAlert(message, type = "danger") {
  const container = document.getElementById("global-alert");
  if (!container) return;
  container.innerHTML = `
    <div class="alert alert-${type} alert-dismissible fade show rounded-3 border-0 shadow-sm small" role="alert">
      ${message}
      <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>
  `;
}

// Inicializar visibilidad del Navbar según el rol del usuario
document.addEventListener("DOMContentLoaded", () => {
  const session = getSession();
  const btnLogin = document.getElementById("btn-login-nav");
  const userMenu = document.getElementById("user-menu-nav");

  if (session && session.usuario) {
    btnLogin?.classList.add("d-none");
    userMenu?.classList.remove("d-none");

    document.getElementById("nav-user-name").textContent = session.usuario.nombre;
    document.getElementById("nav-user-role").textContent = session.usuario.rol;

    // Mostrar enlaces de Operador y Administrador
    document.getElementById("nav-operacion")?.classList.remove("d-none");
    document.getElementById("nav-flota")?.classList.remove("d-none");

    // Mostrar enlace de Usuarios solo al Administrador
    if (session.usuario.rol === "administrador") {
      document.getElementById("nav-usuarios")?.classList.remove("d-none");
    }
  }

  document.getElementById("btn-logout")?.addEventListener("click", logout);
});
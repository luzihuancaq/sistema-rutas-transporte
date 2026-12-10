function obtenerUsuarioActual() {
  const raw = localStorage.getItem("usuario");
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function estaAutenticado() {
  return Boolean(localStorage.getItem("access_token") && obtenerUsuarioActual());
}

function guardarSesion(accessToken, usuario) {
  localStorage.setItem("access_token", accessToken);
  localStorage.setItem("usuario", JSON.stringify(usuario));
}

function cerrarSesion() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("usuario");
  window.location.href = "/login";
}

function protegerVista(rolesPermitidos = []) {
  const usuario = obtenerUsuarioActual();
  if (!estaAutenticado() || !usuario) {
    window.location.href = "/login";
    return false;
  }
  if (rolesPermitidos.length > 0 && !rolesPermitidos.includes(usuario.rol)) {
    window.location.href = "/";
    return false;
  }
  return true;
}
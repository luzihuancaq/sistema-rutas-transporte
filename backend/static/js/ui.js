function mostrarAlerta(mensaje, tipo = "danger") {
  const contenedor = document.getElementById("global-alert");
  if (!contenedor) return;
  contenedor.innerHTML = `
    <div class="alert alert-${tipo} alert-dismissible fade show rounded-3 border-0 shadow-sm small" role="alert">
      ${mensaje}
      <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>
  `;
}

document.addEventListener("DOMContentLoaded", () => {
  const usuario = obtenerUsuarioActual();
  const btnLogin = document.getElementById("btn-login-nav");
  const userMenu = document.getElementById("user-menu-nav");

  if (estaAutenticado() && usuario) {
    btnLogin?.classList.add("d-none");
    userMenu?.classList.remove("d-none");

    document.getElementById("nav-user-name").textContent = usuario.nombre;
    document.getElementById("nav-user-role").textContent = usuario.rol;

    // Visible para Operador y Administrador
    document.getElementById("nav-operacion")?.classList.remove("d-none");

    // Visible únicamente para Administrador
    if (usuario.rol === "administrador") {
        document.getElementById("nav-catalogos")?.classList.remove("d-none");
        document.getElementById("nav-rutas")?.classList.remove("d-none");
        document.getElementById("nav-usuarios")?.classList.remove("d-none");
    }
    }

  document.getElementById("btn-logout")?.addEventListener("click", cerrarSesion);
});
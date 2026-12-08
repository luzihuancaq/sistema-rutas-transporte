let modalUsuarioInstance = null;

async function cargarRoles() {
  const res = await apiFetch("/usuarios/roles");
  if (res?.ok && res.data?.data) {
    const select = document.getElementById("usuario-rol");
    select.innerHTML = `<option value="">Selecciona un rol...</option>`;
    res.data.data.forEach((rol) => {
      select.insertAdjacentHTML(
        "beforeend",
        `<option value="${rol.id}">${rol.nombre.toUpperCase()}</option>`
      );
    });
  }
}

async function cargarUsuarios() {
  const incluirInactivos = document.getElementById("switch-inactivos").checked ? "1" : "0";
  const res = await apiFetch(`/usuarios?incluir_inactivos=${incluirInactivos}`);

  if (!res || !res.ok) {
    mostrarAlerta(res?.data?.error || "Error al cargar la lista de usuarios", "danger");
    return;
  }

  const usuarioActual = obtenerUsuarioActual();
  const contenedor = document.getElementById("contenedor-usuarios");
  const usuarios = res.data.data || [];

  if (!usuarios.length) {
    contenedor.innerHTML = `<p class="text-muted small">No hay usuarios registrados para mostrar.</p>`;
    return;
  }

  contenedor.innerHTML = usuarios
    .map((u) => {
      const esActivo = u.estado === "Activa";
      const esMismoUsuario = usuarioActual && Number(usuarioActual.id) === Number(u.id);
      const badgeRol = u.rol === "administrador" ? "bg-dark text-white" : "bg-secondary-subtle text-dark";
      const badgeEstado = esActivo ? "bg-success-subtle text-success" : "bg-danger-subtle text-danger";

      const botonEstado = esActivo
        ? `<button class="btn btn-outline-danger btn-sm rounded-pill px-3" ${esMismoUsuario ? "disabled title='No puedes dar de baja tu cuenta'" : ""} onclick="darDeBajaUsuario(${u.id}, '${u.nombre.replace(/'/g, "\\'")}')">
             <i class="bi bi-person-dash me-1"></i>Dar de baja
           </button>`
        : `<button class="btn btn-outline-success btn-sm rounded-pill px-3" onclick="reactivarUsuario(${u.id})">
             <i class="bi bi-person-check me-1"></i>Reactivar
           </button>`;

      return `
        <article class="masonry-item ${esActivo ? "" : "opacity-75"}">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="badge ${badgeRol} rounded-pill text-uppercase" style="font-size: 0.68rem;">${u.rol}</span>
            <span class="badge ${badgeEstado} rounded-pill" style="font-size: 0.7rem;">${u.estado}</span>
          </div>

          <h2 class="h6 fw-bold mb-1">${u.nombre} ${esMismoUsuario ? '<span class="text-muted fw-normal small">(Tú)</span>' : ""}</h2>
          <p class="text-muted small mb-3"><i class="bi bi-envelope me-1"></i>${u.correo}</p>

          <div class="pt-2 border-top d-flex justify-content-between align-items-center gap-2">
            <button class="btn btn-outline-dark btn-sm rounded-pill px-3" onclick='abrirModalEditar(${JSON.stringify(u)})'>
              <i class="bi bi-pencil me-1"></i>Editar
            </button>
            ${botonEstado}
          </div>
        </article>
      `;
    })
    .join("");
}

function abrirModalCrear() {
  document.getElementById("form-usuario").reset();
  document.getElementById("usuario-id").value = "";
  document.getElementById("modalUsuarioTitulo").textContent = "Registrar Nuevo Usuario";
  document.getElementById("usuario-password").required = true;
  document.getElementById("hint-password").textContent = "(obligatoria, mín. 6 caracteres)";
  modalUsuarioInstance.show();
}

function abrirModalEditar(usuario) {
  document.getElementById("usuario-id").value = usuario.id;
  document.getElementById("usuario-nombre").value = usuario.nombre;
  document.getElementById("usuario-correo").value = usuario.correo;
  document.getElementById("usuario-rol").value = usuario.rol_id;
  document.getElementById("usuario-password").value = "";
  document.getElementById("usuario-password").required = false;
  document.getElementById("modalUsuarioTitulo").textContent = "Editar Usuario";
  document.getElementById("hint-password").textContent = "(dejar en blanco para mantener actual)";
  modalUsuarioInstance.show();
}

async function guardarUsuario(e) {
  e.preventDefault();
  const id = document.getElementById("usuario-id").value;
  const payload = {
    nombre: document.getElementById("usuario-nombre").value.trim(),
    correo: document.getElementById("usuario-correo").value.trim(),
    rol_id: Number(document.getElementById("usuario-rol").value),
  };
  const password = document.getElementById("usuario-password").value;
  if (password) payload.password = password;

  const btn = document.getElementById("btn-guardar-usuario");
  btn.disabled = true;

  try {
    const endpoint = id ? `/usuarios/${id}` : "/usuarios";
    const method = id ? "PUT" : "POST";
    const res = await apiFetch(endpoint, {
      method,
      body: JSON.stringify(payload),
    });

    if (res?.ok && res.data?.ok) {
      modalUsuarioInstance.hide();
      mostrarAlerta(res.data.mensaje || "Operación exitosa", "success");
      await cargarUsuarios();
    } else {
      mostrarAlerta(res?.data?.error || "No se pudo guardar el usuario", "danger");
    }
  } finally {
    btn.disabled = false;
  }
}

async function darDeBajaUsuario(id, nombre) {
  if (!confirm(`¿Seguro que deseas dar de baja al usuario "${nombre}"?`)) return;
  const res = await apiFetch(`/usuarios/${id}`, { method: "DELETE" });
  if (res?.ok && res.data?.ok) {
    mostrarAlerta(res.data.mensaje, "success");
    await cargarUsuarios();
  } else {
    mostrarAlerta(res?.data?.error || "Error al dar de baja", "danger");
  }
}

async function reactivarUsuario(id) {
  const res = await apiFetch(`/usuarios/${id}/reactivar`, { method: "PUT" });
  if (res?.ok && res.data?.ok) {
    mostrarAlerta(res.data.mensaje, "success");
    await cargarUsuarios();
  } else {
    mostrarAlerta(res?.data?.error || "Error al reactivar usuario", "danger");
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  if (!protegerVista(["administrador"])) return;

  modalUsuarioInstance = new bootstrap.Modal(document.getElementById("modalUsuario"));
  document.getElementById("btn-nuevo-usuario").addEventListener("click", abrirModalCrear);
  document.getElementById("switch-inactivos").addEventListener("change", cargarUsuarios);
  document.getElementById("form-usuario").addEventListener("submit", guardarUsuario);

  await cargarRoles();
  await cargarUsuarios();
});
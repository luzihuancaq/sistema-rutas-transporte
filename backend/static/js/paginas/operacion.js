let modalUnidad, modalAsignacion, modalHorario;
let esAdmin = false;

async function cargarSelectores() {
  const [resRutas, resUnidades] = await Promise.all([
    apiFetch("/rutas"),
    apiFetch("/unidades"),
  ]);

  const listaRutas = resRutas?.data?.datos || resRutas?.data?.data || [];
  const selRuta = document.getElementById("asig-ruta");
  if (selRuta) {
    selRuta.innerHTML = listaRutas
      .map((r) => `<option value="${r.id}">${r.nombre} (${r.tipo_transporte})</option>`)
      .join("");
  }

  const listaUnidades = resUnidades?.data?.data || resUnidades?.data?.datos || [];
  const selUni = document.getElementById("asig-unidad");
  if (selUni) {
    selUni.innerHTML = listaUnidades
      .filter((u) => u.estado === "Operativa")
      .map((u) => `<option value="${u.id}">${u.placa} — ${u.marca || "Unidad"} (${u.capacidad} pax)</option>`)
      .join("");
  }
}

/* ==================== UNIDADES ==================== */
async function cargarUnidades() {
  const grid = document.getElementById("grid-unidades");
  const res = await apiFetch("/unidades");

  if (!res?.ok) {
    grid.innerHTML = `<p class="text-danger small">Error al cargar unidades: ${res?.data?.error || res?.status}</p>`;
    return;
  }

  const unidades = res.data.data || res.data.datos || [];
  if (!unidades.length) {
    grid.innerHTML = `<p class="text-muted small">No hay unidades registradas.</p>`;
    return;
  }

  grid.innerHTML = unidades
    .map((u) => {
      const badge = u.estado === "Operativa" ? "bg-success-subtle text-success" : "bg-warning-subtle text-dark";
      const btnBaja = esAdmin
        ? `<button class="btn btn-outline-danger btn-sm rounded-pill px-3" onclick="bajaUnidad(${u.id}, '${u.placa}')">Dar de baja</button>`
        : "";
      return `
        <article class="masonry-item">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="badge bg-dark rounded-pill">${u.placa}</span>
            <span class="badge ${badge} rounded-pill">${u.estado}</span>
          </div>
          <h3 class="h6 fw-bold mb-1">${u.marca || "Vehículo"} ${u.modelo || ""}</h3>
          <p class="text-muted small mb-2">Capacidad: ${u.capacidad} pasajeros</p>
          <div class="pt-2 border-top d-flex justify-content-between">
            <button class="btn btn-outline-dark btn-sm rounded-pill px-3" onclick='abrirModalUnidad(${JSON.stringify(u)})'>Editar</button>
            ${btnBaja}
          </div>
        </article>
      `;
    })
    .join("");
}

function abrirModalUnidad(u = null) {
  document.getElementById("form-unidad").reset();
  document.getElementById("unidad-id").value = u ? u.id : "";
  document.getElementById("titulo-modal-unidad").textContent = u ? "Editar Unidad" : "Registrar Unidad";
  if (u) {
    document.getElementById("unidad-placa").value = u.placa;
    document.getElementById("unidad-marca").value = u.marca || "";
    document.getElementById("unidad-modelo").value = u.modelo || "";
    document.getElementById("unidad-capacidad").value = u.capacidad;
    document.getElementById("unidad-estado").value = u.estado;
  }
  modalUnidad.show();
}

async function guardarUnidad(e) {
  e.preventDefault();
  const id = document.getElementById("unidad-id").value;
  const payload = {
    placa: document.getElementById("unidad-placa").value.trim().toUpperCase(),
    marca: document.getElementById("unidad-marca").value.trim(),
    modelo: document.getElementById("unidad-modelo").value.trim(),
    capacidad: Number(document.getElementById("unidad-capacidad").value),
    estado: document.getElementById("unidad-estado").value,
  };
  const res = await apiFetch(id ? `/unidades/${id}` : "/unidades", {
    method: id ? "PUT" : "POST",
    body: JSON.stringify(payload),
  });
  if (res?.ok && res.data?.ok) {
    modalUnidad.hide();
    mostrarAlerta(res.data.mensaje, "success");
    await cargarUnidades();
    await cargarSelectores();
  } else {
    mostrarAlerta(res?.data?.error || "Error al guardar unidad", "danger");
  }
}

async function bajaUnidad(id, placa) {
  if (!confirm(`¿Dar de baja la unidad ${placa}?`)) return;
  const res = await apiFetch(`/unidades/${id}`, { method: "DELETE" });
  if (res?.ok && res.data?.ok) {
    mostrarAlerta(res.data.mensaje, "success");
    await cargarUnidades();
    await cargarSelectores();
  } else {
    mostrarAlerta(res?.data?.error || "No se pudo dar de baja", "danger");
  }
}

/* ==================== ASIGNACIONES ==================== */
async function cargarAsignaciones() {
  const grid = document.getElementById("grid-asignaciones");
  const res = await apiFetch("/asignaciones?vigentes=1");

  if (!res?.ok) {
    grid.innerHTML = `<p class="text-danger small">Error al cargar asignaciones: ${res?.data?.error || res?.status}</p>`;
    return;
  }

  const asignaciones = res.data.data || res.data.datos || [];
  if (!asignaciones.length) {
    grid.innerHTML = `<p class="text-muted small">No hay asignaciones vigentes.</p>`;
    return;
  }

  grid.innerHTML = asignaciones
    .map((a) => {
      const btnFin = esAdmin
        ? `<button class="btn btn-outline-danger btn-sm rounded-pill px-3" onclick="finalizarAsignacion(${a.id})">Finalizar hoy</button>`
        : "";
      return `
        <article class="masonry-item">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="badge bg-dark rounded-pill">${a.placa}</span>
            <span class="badge bg-primary-subtle text-primary rounded-pill">Activa</span>
          </div>
          <h3 class="h6 fw-bold mb-1">${a.ruta_nombre}</h3>
          <p class="text-muted small mb-2">Asignada desde: ${a.fecha_inicio}</p>
          <div class="pt-2 border-top d-flex justify-content-end">${btnFin}</div>
        </article>
      `;
    })
    .join("");
}

function abrirModalAsignacion() {
  document.getElementById("form-asignacion").reset();
  document.getElementById("asig-fecha-inicio").value = new Date().toISOString().split("T")[0];
  modalAsignacion.show();
}

async function guardarAsignacion(e) {
  e.preventDefault();
  const payload = {
    ruta_id: Number(document.getElementById("asig-ruta").value),
    unidad_id: Number(document.getElementById("asig-unidad").value),
    fecha_inicio: document.getElementById("asig-fecha-inicio").value,
  };
  const res = await apiFetch("/asignaciones", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  if (res?.ok && res.data?.ok) {
    modalAsignacion.hide();
    mostrarAlerta(res.data.mensaje, "success");
    await cargarAsignaciones();
  } else {
    mostrarAlerta(res?.data?.error || "Error al crear asignación", "danger");
  }
}

async function finalizarAsignacion(id) {
  if (!confirm("¿Finalizar esta asignación con fecha de hoy?")) return;
  const res = await apiFetch(`/asignaciones/${id}`, { method: "DELETE" });
  if (res?.ok && res.data?.ok) {
    mostrarAlerta(res.data.mensaje, "success");
    await cargarAsignaciones();
  } else {
    mostrarAlerta(res?.data?.error || "Error al finalizar asignación", "danger");
  }
}

/* ==================== HORARIOS ==================== */
async function cargarHorarios() {
  const grid = document.getElementById("grid-horarios");
  const res = await apiFetch("/horarios");

  if (!res?.ok) {
    grid.innerHTML = `<p class="text-danger small">Error al cargar horarios: ${res?.data?.error || res?.status}</p>`;
    return;
  }

  const horarios = res.data.data || res.data.datos || [];
  if (!horarios.length) {
    grid.innerHTML = `<p class="text-muted small">No hay horarios registrados.</p>`;
    return;
  }

  grid.innerHTML = horarios
    .map((h) => {
      const btnBaja = esAdmin
        ? `<button class="btn btn-outline-danger btn-sm rounded-pill px-3" onclick="eliminarHorario(${h.id})">Eliminar</button>`
        : "";
      return `
        <article class="masonry-item">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="badge bg-dark rounded-pill text-capitalize">${h.sentido}</span>
            <span class="text-muted small">${h.tipo_dia}</span>
          </div>
          <h3 class="h6 fw-bold mb-1">${h.ruta_nombre}</h3>
          <p class="fw-semibold small mb-1">${h.hora_inicio} — ${h.hora_fin}</p>
          <p class="text-muted small mb-2">
            Intervalo: ${h.intervalo_min ? `${h.intervalo_min} min` : "Según demanda"}
            ${h.es_referencial ? " · (Referencial)" : ""}
          </p>
          <div class="pt-2 border-top d-flex justify-content-between">
            <button class="btn btn-outline-dark btn-sm rounded-pill px-3" onclick='abrirModalHorario(${JSON.stringify(h)})'>Editar</button>
            ${btnBaja}
          </div>
        </article>
      `;
    })
    .join("");
}

function abrirModalHorario(h = null) {
  document.getElementById("form-horario").reset();
  document.getElementById("horario-id").value = h ? h.id : "";
  document.getElementById("titulo-modal-horario").textContent = h ? "Editar Horario" : "Registrar Horario";
  if (h) {
    document.getElementById("horario-recorrido-id").value = h.recorrido_id;
    document.getElementById("horario-tipo-dia").value = h.tipo_dia;
    document.getElementById("horario-inicio").value = h.hora_inicio;
    document.getElementById("horario-fin").value = h.hora_fin;
    document.getElementById("horario-intervalo").value = h.intervalo_min || "";
    document.getElementById("horario-referencial").checked = Boolean(h.es_referencial);
  }
  modalHorario.show();
}

async function guardarHorario(e) {
  e.preventDefault();
  const id = document.getElementById("horario-id").value;
  const intervalo = document.getElementById("horario-intervalo").value;
  const payload = {
    recorrido_id: Number(document.getElementById("horario-recorrido-id").value),
    tipo_dia: document.getElementById("horario-tipo-dia").value,
    hora_inicio: document.getElementById("horario-inicio").value,
    hora_fin: document.getElementById("horario-fin").value,
    intervalo_min: intervalo ? Number(intervalo) : null,
    es_referencial: document.getElementById("horario-referencial").checked,
  };
  const res = await apiFetch(id ? `/horarios/${id}` : "/horarios", {
    method: id ? "PUT" : "POST",
    body: JSON.stringify(payload),
  });
  if (res?.ok && res.data?.ok) {
    modalHorario.hide();
    mostrarAlerta(res.data.mensaje, "success");
    await cargarHorarios();
  } else {
    mostrarAlerta(res?.data?.error || "Error al guardar horario", "danger");
  }
}

async function eliminarHorario(id) {
  if (!confirm("¿Eliminar este horario?")) return;
  const res = await apiFetch(`/horarios/${id}`, { method: "DELETE" });
  if (res?.ok && res.data?.ok) {
    mostrarAlerta(res.data.mensaje, "success");
    await cargarHorarios();
  } else {
    mostrarAlerta(res?.data?.error || "Error al eliminar horario", "danger");
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  if (!protegerVista(["administrador", "operador"])) return;

  const usuario = obtenerUsuarioActual();
  esAdmin = usuario?.rol === "administrador";

  modalUnidad = new bootstrap.Modal(document.getElementById("modalUnidad"));
  modalAsignacion = new bootstrap.Modal(document.getElementById("modalAsignacion"));
  modalHorario = new bootstrap.Modal(document.getElementById("modalHorario"));

  document.getElementById("form-unidad").addEventListener("submit", guardarUnidad);
  document.getElementById("form-asignacion").addEventListener("submit", guardarAsignacion);
  document.getElementById("form-horario").addEventListener("submit", guardarHorario);

  await cargarSelectores();
  await Promise.all([cargarUnidades(), cargarAsignaciones(), cargarHorarios()]);
});
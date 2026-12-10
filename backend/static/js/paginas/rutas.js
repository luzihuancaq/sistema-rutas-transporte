let modalRuta, modalParada;

async function cargarSelectoresRutasYParadas() {
  const [resTipos, resZonas] = await Promise.all([
    apiFetch("/catalogos/tipos-transporte"),
    apiFetch("/catalogos/zonas"),
  ]);

  const tipos = resTipos?.data?.datos || resTipos?.data?.data || [];
  document.getElementById("ruta-tipo").innerHTML = tipos
    .map((t) => `<option value="${t.id}">${t.nombre}</option>`)
    .join("");

  const zonas = resZonas?.data?.datos || resZonas?.data?.data || [];
  document.getElementById("parada-zona").innerHTML = zonas
    .map((z) => `<option value="${z.id}">${z.nombre} (${z.macrodistrito})</option>`)
    .join("");
}

/* ==================== RUTAS ==================== */
async function cargarRutasAdmin() {
  const estado = document.getElementById("switch-ver-inactivas").checked ? "todas" : "activa";
  const res = await apiFetch(`/rutas?estado=${estado}`);
  const grid = document.getElementById("grid-admin-rutas");
  if (!res?.ok) return;

  const rutas = res.data.datos || res.data.data || [];
  grid.innerHTML = rutas
    .map((r) => {
      const esActiva = r.estado === "Activa";
      const badgeEstado = esActiva ? "bg-success-subtle text-success" : "bg-danger-subtle text-danger";
      const nombreSeguro = (r.nombre || "").replace(/'/g, "\\'");
      const btnEstado = esActiva
        ? `<button class="btn btn-outline-danger btn-sm rounded-pill px-3" onclick="cambiarEstadoRuta(${r.id}, false)">Dar de baja</button>`
        : `<button class="btn btn-outline-success btn-sm rounded-pill px-3" onclick="cambiarEstadoRuta(${r.id}, true)">Reactivar</button>`;

      return `
        <article class="masonry-item ${esActiva ? "" : "opacity-75"}">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="badge bg-dark rounded-pill text-capitalize">${r.tipo_transporte}</span>
            <span class="badge ${badgeEstado} rounded-pill">${r.estado}</span>
          </div>
          <h3 class="h6 fw-bold mb-1">${r.nombre}</h3>
          <p class="text-muted small mb-3">${r.descripcion || "Sin descripción registrada."}</p>
          <div class="pt-2 border-top d-flex flex-wrap gap-1 justify-content-between">
            <button class="btn btn-outline-dark btn-sm rounded-pill px-3" onclick='abrirModalRuta(${JSON.stringify(r)})'>Editar</button>
            <button class="btn btn-outline-primary btn-sm rounded-pill px-3" onclick="abrirModalRecorrido(${r.id}, '${nombreSeguro}')">Recorrido</button>
            ${btnEstado}
          </div>
        </article>
      `;
    })
    .join("");
}
function abrirModalRuta(r = null) {
  document.getElementById("form-ruta").reset();
  document.getElementById("ruta-id").value = r ? r.id : "";
  document.getElementById("titulo-modal-ruta").textContent = r ? "Editar Ruta" : "Nueva Ruta";
  if (r) {
    document.getElementById("ruta-tipo").value = r.tipo_transporte_id;
    document.getElementById("ruta-nombre").value = r.nombre;
    document.getElementById("ruta-descripcion").value = r.descripcion || "";
  }
  modalRuta.show();
}

async function guardarRuta(e) {
  e.preventDefault();
  const id = document.getElementById("ruta-id").value;
  const payload = {
    tipo_transporte_id: Number(document.getElementById("ruta-tipo").value),
    nombre: document.getElementById("ruta-nombre").value.trim(),
    descripcion: document.getElementById("ruta-descripcion").value.trim(),
  };

  const res = await apiFetch(id ? `/rutas/${id}` : "/rutas", {
    method: id ? "PUT" : "POST",
    body: JSON.stringify(payload),
  });

  if (res?.ok && res.data?.ok) {
    modalRuta.hide();
    mostrarAlerta("Ruta guardada correctamente", "success");
    await cargarRutasAdmin();
  } else {
    mostrarAlerta(res?.data?.error || "Error al guardar ruta", "danger");
  }
}

async function cambiarEstadoRuta(id, reactivar) {
  const endpoint = reactivar ? `/rutas/${id}/reactivar` : `/rutas/${id}`;
  const method = reactivar ? "PATCH" : "DELETE";
  const res = await apiFetch(endpoint, { method });

  if (res?.ok && res.data?.ok) {
    mostrarAlerta(res.data.mensaje, "success");
    await cargarRutasAdmin();
  } else {
    mostrarAlerta(res?.data?.error || "No se pudo cambiar el estado de la ruta", "danger");
  }
}

/* ==================== PARADAS ==================== */
async function cargarParadasAdmin() {
  const estado = document.getElementById("switch-ver-inactivas").checked ? "todas" : "activa";
  const res = await apiFetch(`/paradas?estado=${estado}`);
  const grid = document.getElementById("grid-admin-paradas");
  if (!res?.ok) return;

  const paradas = res.data.datos || res.data.data || [];
  grid.innerHTML = paradas
    .map((p) => {
      const esActiva = p.estado === "Activa";
      const badgeEstado = esActiva ? "bg-success-subtle text-success" : "bg-danger-subtle text-danger";
      const btnEstado = esActiva
        ? `<button class="btn btn-outline-danger btn-sm rounded-pill px-3" onclick="cambiarEstadoParada(${p.id}, false)">Dar de baja</button>`
        : `<button class="btn btn-outline-success btn-sm rounded-pill px-3" onclick="cambiarEstadoParada(${p.id}, true)">Reactivar</button>`;

      return `
        <article class="masonry-item ${esActiva ? "" : "opacity-75"}">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="badge bg-secondary-subtle text-dark rounded-pill">${p.zona}</span>
            <span class="badge ${badgeEstado} rounded-pill">${p.estado}</span>
          </div>
          <h3 class="h6 fw-bold mb-1">${p.nombre}</h3>
          <p class="text-muted small mb-3"><i class="bi bi-signpost me-1"></i>${p.referencia}</p>
          <div class="pt-2 border-top d-flex justify-content-between">
            <button class="btn btn-outline-dark btn-sm rounded-pill px-3" onclick='abrirModalParada(${JSON.stringify(p)})'>Editar</button>
            ${btnEstado}
          </div>
        </article>
      `;
    })
    .join("");
}

function abrirModalParada(p = null) {
  document.getElementById("form-parada").reset();
  document.getElementById("parada-id").value = p ? p.id : "";
  document.getElementById("titulo-modal-parada").textContent = p ? "Editar Parada" : "Nueva Parada";
  if (p) {
    document.getElementById("parada-zona").value = p.zona_id;
    document.getElementById("parada-nombre").value = p.nombre;
    document.getElementById("parada-referencia").value = p.referencia;
  }
  modalParada.show();
}

async function guardarParada(e) {
  e.preventDefault();
  const id = document.getElementById("parada-id").value;
  const payload = {
    zona_id: Number(document.getElementById("parada-zona").value),
    nombre: document.getElementById("parada-nombre").value.trim(),
    referencia: document.getElementById("parada-referencia").value.trim(),
  };

  const res = await apiFetch(id ? `/paradas/${id}` : "/paradas", {
    method: id ? "PUT" : "POST",
    body: JSON.stringify(payload),
  });

  if (res?.ok && res.data?.ok) {
    modalParada.hide();
    mostrarAlerta("Parada guardada correctamente", "success");
    await cargarParadasAdmin();
  } else {
    mostrarAlerta(res?.data?.error || "Error al guardar parada", "danger");
  }
}

async function cambiarEstadoParada(id, reactivar) {
  const endpoint = reactivar ? `/paradas/${id}/reactivar` : `/paradas/${id}`;
  const method = reactivar ? "PATCH" : "DELETE";
  const res = await apiFetch(endpoint, { method });

  if (res?.ok && res.data?.ok) {
    mostrarAlerta(res.data.mensaje, "success");
    await cargarParadasAdmin();
  } else {
    mostrarAlerta(res?.data?.error || "No se pudo cambiar el estado de la parada", "danger");
  }
}

let modalRecorrido;
let paradasDisponibles = [];
let trazadoActual = { ida: [], vuelta: [] };

// En cargarSelectoresRutasYParadas(), llena también los selectores del modal de recorrido:
async function cargarParadasParaRecorrido() {
  const res = await apiFetch("/paradas?estado=activa");
  paradasDisponibles = res?.data?.datos || res?.data?.data || [];
  const opciones = paradasDisponibles
    .map((p) => `<option value="${p.id}">${p.nombre} (${p.zona})</option>`)
    .join("");
  document.getElementById("select-parada-ida").innerHTML = opciones;
  document.getElementById("select-parada-vuelta").innerHTML = opciones;
}

async function abrirModalRecorrido(rutaId, nombreRuta) {
  document.getElementById("rec-ruta-id").value = rutaId;
  document.getElementById("titulo-modal-recorrido").textContent = `Recorrido: ${nombreRuta}`;
  trazadoActual = { ida: [], vuelta: [] };

  const res = await apiFetch(`/rutas/${rutaId}/recorridos`);
  const recs = res?.data?.datos || [];
  recs.forEach((r) => {
    if (r.sentido === "ida" || r.sentido === "vuelta") {
      trazadoActual[r.sentido] = (r.paradas || []).map((p) => ({
        parada_id: p.parada_id,
        nombre: p.nombre,
      }));
    }
  });

  renderizarListasRecorrido();
  modalRecorrido.show();
}

function agregarParadaRecorrido(sentido) {
  const sel = document.getElementById(`select-parada-${sentido}`);
  const paradaId = Number(sel.value);
  const paradaObj = paradasDisponibles.find((p) => Number(p.id) === paradaId);
  if (!paradaObj) return;

  trazadoActual[sentido].push({ parada_id: paradaId, nombre: paradaObj.nombre });
  renderizarListasRecorrido();
}

function quitarParadaRecorrido(sentido, index) {
  trazadoActual[sentido].splice(index, 1);
  renderizarListasRecorrido();
}

function renderizarListasRecorrido() {
  ["ida", "vuelta"].forEach((sentido) => {
    const ul = document.getElementById(`lista-paradas-${sentido}`);
    ul.innerHTML = trazadoActual[sentido]
      .map(
        (item, idx) => `
        <li class="list-group-item d-flex justify-content-between align-items-center py-1">
          <span>${item.nombre}</span>
          <button type="button" class="btn btn-link text-danger p-0 small" onclick="quitarParadaRecorrido('${sentido}', ${idx})">
            <i class="bi bi-x-lg"></i>
          </button>
        </li>`
      )
      .join("");
  });
}

async function guardarRecorridos() {
  const rutaId = document.getElementById("rec-ruta-id").value;
  const payload = {
    ida: trazadoActual.ida.map((p) => p.parada_id),
    vuelta: trazadoActual.vuelta.map((p) => p.parada_id),
  };

  const res = await apiFetch(`/rutas/${rutaId}/recorridos`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });

  if (res?.ok && res.data?.ok) {
    modalRecorrido.hide();
    mostrarAlerta(res.data.mensaje, "success");
  } else {
    mostrarAlerta(res?.data?.error || "Error al guardar recorridos", "danger");
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  if (!protegerVista(["administrador"])) return;

  modalRuta = new bootstrap.Modal(document.getElementById("modalRuta"));
  modalParada = new bootstrap.Modal(document.getElementById("modalParada"));
  modalRecorrido = new bootstrap.Modal(document.getElementById("modalRecorrido"));

  document.getElementById("form-ruta").addEventListener("submit", guardarRuta);
  document.getElementById("form-parada").addEventListener("submit", guardarParada);
  document.getElementById("switch-ver-inactivas").addEventListener("change", async () => {
    await cargarRutasAdmin();
    await cargarParadasAdmin();
  });

  await cargarSelectoresRutasYParadas();
  await cargarParadasParaRecorrido();
  await Promise.all([cargarRutasAdmin(), cargarParadasAdmin()]);
});

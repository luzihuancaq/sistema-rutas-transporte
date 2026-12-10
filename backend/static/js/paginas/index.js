let rutasCache = [];

function obtenerColorTransporte(nombreTipo = "") {
  const tipo = nombreTipo.toLowerCase();
  if (tipo.includes("telef")) return "bg-primary-subtle text-primary";
  if (tipo.includes("puma")) return "bg-warning-subtle text-dark";
  if (tipo.includes("chiki")) return "bg-info-subtle text-info-emphasis";
  if (tipo.includes("minib")) return "bg-success-subtle text-success";
  if (tipo.includes("trufi")) return "bg-dark-subtle text-dark";
  return "bg-secondary-subtle text-secondary";
}

function renderizarTarjetasMasonry(rutas) {
  const contenedor = document.getElementById("contenedor-rutas");
  const estadoVacio = document.getElementById("estado-vacio");
  const contador = document.getElementById("contador-rutas");

  contador.textContent = `${rutas.length} ruta${rutas.length === 1 ? "" : "s"} disponible${rutas.length === 1 ? "" : "s"}`;

  if (!rutas.length) {
    contenedor.innerHTML = "";
    estadoVacio.classList.remove("d-none");
    return;
  }

  estadoVacio.classList.add("d-none");
  contenedor.innerHTML = rutas
    .map((ruta) => {
      const badgeClase = obtenerColorTransporte(ruta.tipo_transporte);
      const nombreSeguro = (ruta.nombre || "").replace(/'/g, "\\'");

      return `
        <article class="masonry-item">
          <div class="d-flex justify-content-between align-items-start gap-2 mb-2">
            <span class="badge bg-dark rounded-pill fw-semibold">Ruta #${ruta.id}</span>
            <span class="badge-transporte ${badgeClase} text-capitalize">${ruta.tipo_transporte || "Transporte"}</span>
          </div>

          <h2 class="h6 fw-bold mb-1">${ruta.nombre}</h2>
          <p class="text-muted small mb-3">
            ${ruta.descripcion || "Servicio regular de transporte urbano con recorridos de ida y vuelta."}
          </p>

          <div class="pt-2 border-top d-flex justify-content-end">
            <button class="btn btn-outline-dark btn-sm rounded-pill px-3 fw-medium"
                    onclick="abrirDetalleRuta(${ruta.id}, '${nombreSeguro}')">
              Ver recorrido y horarios <i class="bi bi-arrow-right ms-1"></i>
            </button>
          </div>
        </article>
      `;
    })
    .join("");
}

async function cargarFiltros() {
  const [resZonas, resTipos] = await Promise.all([
    apiFetch("/catalogos/zonas"),
    apiFetch("/catalogos/tipos-transporte"),
  ]);

  const zonas = resZonas?.data?.datos || resZonas?.data?.data || [];
  if (zonas.length) {
    const selZona = document.getElementById("filtro-zona");
    zonas.forEach((z) => {
      selZona.insertAdjacentHTML("beforeend", `<option value="${z.id}">${z.nombre}</option>`);
    });
  }

  const tipos = resTipos?.data?.datos || resTipos?.data?.data || [];
  if (tipos.length) {
    const selTipo = document.getElementById("filtro-tipo");
    tipos.forEach((t) => {
      selTipo.insertAdjacentHTML("beforeend", `<option value="${t.id}">${t.nombre}</option>`);
    });
  }
}

async function cargarRutas() {
  const texto = document.getElementById("filtro-texto").value.trim().toLowerCase();
  const zonaId = document.getElementById("filtro-zona").value;
  const tipoId = document.getElementById("filtro-tipo").value;

  const endpoint = zonaId ? `/consultas/rutas-por-zona?zona_id=${zonaId}` : "/rutas";
  const res = await apiFetch(endpoint);

  rutasCache = res?.data?.datos || res?.data?.data || [];

  const filtradas = rutasCache.filter((r) => {
    const coincideTipo = !tipoId || String(r.tipo_transporte_id) === String(tipoId);
    const coincideTexto =
      !texto ||
      (r.nombre || "").toLowerCase().includes(texto) ||
      (r.descripcion || "").toLowerCase().includes(texto) ||
      (r.tipo_transporte || "").toLowerCase().includes(texto);
    return coincideTipo && coincideTexto;
  });

  renderizarTarjetasMasonry(filtradas);
}

async function abrirDetalleRuta(rutaId, nombre) {
  document.getElementById("modal-ruta-codigo").textContent = `Ruta #${rutaId}`;
  document.getElementById("modal-ruta-nombre").textContent = nombre;
  const cuerpo = document.getElementById("modal-ruta-cuerpo");
  cuerpo.innerHTML = `<div class="text-center py-4 text-muted small">Cargando recorridos y horarios...</div>`;

  const modal = new bootstrap.Modal(document.getElementById("modalDetalleRuta"));
  modal.show();

  const res = await apiFetch(`/consultas/ruta-detalle/${rutaId}`);
  const info = res?.data?.data || res?.data?.datos;

  if (res?.ok && info) {
    const recorridosHtml = (info.recorridos || [])
      .map(
        (rec) => `
        <div class="mb-3">
          <h6 class="fw-bold text-uppercase small text-muted mb-2">Sentido: ${rec.sentido}</h6>
          ${
            (rec.paradas || []).length
              ? `<ol class="list-group list-group-numbered list-group-flush border rounded-3">
                  ${rec.paradas
                    .map(
                      (p) =>
                        `<li class="list-group-item small py-2">${p.nombre} <span class="text-muted">(${p.zona || ""})</span></li>`
                    )
                    .join("")}
                </ol>`
              : `<p class="text-muted small">Sin paradas asignadas en este sentido.</p>`
          }
        </div>`
      )
      .join("");

    const horariosHtml = (info.horarios || []).length
      ? `<div class="table-responsive mt-3">
           <table class="table table-sm table-bordered small mb-0">
             <thead class="table-light">
               <tr><th>Sentido</th><th>Día</th><th>Horario</th><th>Frecuencia</th></tr>
             </thead>
             <tbody>
               ${info.horarios
                 .map(
                   (h) => `
                   <tr>
                     <td class="text-capitalize">${h.sentido}</td>
                     <td>${h.tipo_dia}</td>
                     <td>${h.hora_inicio} - ${h.hora_fin}</td>
                     <td>${h.intervalo_min ? `Cada ${h.intervalo_min} min` : "Según demanda"}</td>
                   </tr>`
                 )
                 .join("")}
             </tbody>
           </table>
         </div>`
      : `<p class="text-muted small mb-0">Sin horarios registrados para esta ruta.</p>`;

    cuerpo.innerHTML = `${recorridosHtml || '<p class="text-muted small">Sin recorridos registrados.</p>'}<hr><h6 class="fw-bold small mb-2">Horarios de Salida</h6>${horariosHtml}`;
  } else {
    cuerpo.innerHTML = `<p class="small text-muted mb-0">No se pudo cargar el detalle de la ruta.</p>`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  cargarFiltros();
  cargarRutas();

  document.getElementById("form-filtros-rutas").addEventListener("submit", (e) => {
    e.preventDefault();
    cargarRutas();
  });

  document.getElementById("filtro-zona").addEventListener("change", cargarRutas);
  document.getElementById("filtro-tipo").addEventListener("change", cargarRutas);

  document.getElementById("btn-limpiar-filtros").addEventListener("click", () => {
    document.getElementById("filtro-texto").value = "";
    document.getElementById("filtro-zona").value = "";
    document.getElementById("filtro-tipo").value = "";
    cargarRutas();
  });
});
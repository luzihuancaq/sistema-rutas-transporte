async function cargarReporteUnidades() {
  const grid = document.getElementById("grid-unidades-ruta");
  try {
    const res = await apiFetch("/reportes/unidades-por-ruta");
    if (!res?.ok) {
      grid.innerHTML = `<p class="text-danger small">Error (${res?.status || "red"}): ${res?.data?.error || "No se pudo cargar unidades por ruta"}</p>`;
      return;
    }

    const items = res.data.data || res.data.datos || [];
    if (!items.length) {
      grid.innerHTML = `<p class="text-muted small">No hay rutas activas registradas.</p>`;
      return;
    }

    grid.innerHTML = items
      .map((r) => {
        const detalleUnidades =
          Array.isArray(r.unidades) && r.unidades.length
            ? `<div class="mt-3 pt-2 border-top">
                 <span class="text-muted d-block mb-2" style="font-size: 0.72rem;">UNIDADES ASIGNADAS</span>
                 <ul class="list-unstyled mb-0 small">
                   ${r.unidades
                     .map(
                       (u) => `
                       <li class="d-flex justify-content-between align-items-center py-1 border-bottom border-light">
                         <span class="fw-semibold">${u.placa}</span>
                         <span class="text-muted">${u.marca || ""} ${u.modelo || ""} (${u.capacidad} pax)</span>
                       </li>`
                     )
                     .join("")}
                 </ul>
               </div>`
            : "";

        return `
          <article class="masonry-item">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <span class="badge bg-dark rounded-pill text-capitalize">${r.tipo_transporte || "Ruta"}</span>
              <span class="badge bg-primary-subtle text-primary rounded-pill fw-semibold">
                ${r.total_unidades ?? 0} unidad(es)
              </span>
            </div>
            <h2 class="h6 fw-bold mb-1">${r.nombre || r.ruta}</h2>
            ${detalleUnidades}
          </article>
        `;
      })
      .join("");
  } catch (err) {
    grid.innerHTML = `<p class="text-danger small">Error inesperado: ${err.message}</p>`;
  }
}

async function cargarReporteFrecuencias() {
  const grid = document.getElementById("grid-frecuencias");
  try {
    const res = await apiFetch("/reportes/frecuencias");
    if (!res?.ok) {
      grid.innerHTML = `<p class="text-danger small">Error (${res?.status || "red"}): ${res?.data?.error || "No se pudo cargar frecuencias"}</p>`;
      return;
    }

    const items = res.data.data || res.data.datos || [];
    if (!items.length) {
      grid.innerHTML = `<p class="text-muted small">No hay horarios configurados para reportar.</p>`;
      return;
    }

    grid.innerHTML = items
      .map((f) => {
        const esReferencial =
          f.es_referencial !== undefined
            ? `<span class="badge ${f.es_referencial ? "bg-warning-subtle text-dark" : "bg-success-subtle text-success"} rounded-pill">
                 ${f.es_referencial ? "Horario Referencial" : "Horario Oficial"}
               </span>`
            : "";

        return `
          <article class="masonry-item">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <span class="badge bg-dark rounded-pill text-capitalize">${f.sentido || "Ida"}</span>
              <span class="text-muted small">${f.tipo_dia}</span>
            </div>

            <h2 class="h6 fw-bold mb-2">${f.ruta_nombre || f.ruta}</h2>

            <div class="bg-light rounded-3 p-2 mb-2 d-flex justify-content-between text-center small">
              <div>
                <span class="text-muted d-block" style="font-size: 0.7rem;">VENTANA</span>
                <span class="fw-semibold">${f.hora_inicio} - ${f.hora_fin}</span>
              </div>
              <div>
                <span class="text-muted d-block" style="font-size: 0.7rem;">INTERVALO</span>
                <span class="fw-semibold">${f.intervalo_min ? `${f.intervalo_min} min` : "N/A"}</span>
              </div>
              <div>
                <span class="text-muted d-block" style="font-size: 0.7rem;">SALIDAS EST.</span>
                <span class="fw-semibold">${f.salidas_estimadas ?? "—"}</span>
              </div>
            </div>

            <div class="d-flex justify-content-end">${esReferencial}</div>
          </article>
        `;
      })
      .join("");
  } catch (err) {
    grid.innerHTML = `<p class="text-danger small">Error inesperado: ${err.message}</p>`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  if (estaAutenticado()) {
    document.getElementById("badge-nivel-acceso").textContent = "Vista Operativa Detallada";
    document.getElementById("subtitulo-reportes").textContent =
      "Detalle operativo de placas asignadas, capacidades y planificación de frecuencias";
  }

  cargarReporteUnidades();
  cargarReporteFrecuencias();
});
let rutasCache = [];

function obtenerColorTransporte(nombreTipo = "") {
  const tipo = nombreTipo.toLowerCase();
  if (tipo.includes("telef")) return "bg-primary-subtle text-primary";
  if (tipo.includes("puma")) return "bg-warning-subtle text-dark";
  if (tipo.includes("chiki")) return "bg-info-subtle text-info-emphasis";
  if (tipo.includes("minib")) return "bg-success-subtle text-success";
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
  contenedor.innerHTML = rutas.map((ruta) => {
    const badgeClase = obtenerColorTransporte(ruta.tipo_transporte);
    const paradasPreview = Array.isArray(ruta.paradas_destacadas) && ruta.paradas_destacadas.length
      ? `<div class="mt-3 pt-2 border-top">
           <span class="text-muted d-block mb-1" style="font-size: 0.72rem;">PARADAS PRINCIPALES</span>
           <div class="d-flex flex-wrap gap-1">
             ${ruta.paradas_destacadas.map((p) => `<span class="badge bg-light text-dark border fw-normal">${p}</span>`).join("")}
           </div>
         </div>`
      : "";

    return `
      <article class="masonry-item">
        <div class="d-flex justify-content-between align-items-start gap-2 mb-2">
          <span class="badge bg-dark rounded-pill fw-semibold">${ruta.codigo}</span>
          <span class="badge-transporte ${badgeClase}">${ruta.tipo_transporte || "Transporte"}</span>
        </div>

        <h2 class="h6 fw-bold mb-1">${ruta.nombre}</h2>
        <p class="text-muted small mb-2">
          ${ruta.descripcion || "Servicio regular de transporte urbano con recorridos de ida y vuelta."}
        </p>

        <div class="d-flex align-items-center gap-3 text-muted small mt-2">
          <span><i class="bi bi-arrow-left-right me-1"></i>${ruta.origen || "Origen"} — ${ruta.destino || "Destino"}</span>
        </div>

        ${paradasPreview}

        <div class="mt-3 pt-2 d-flex justify-content-end">
          <button class="btn btn-outline-dark btn-sm rounded-pill px-3 fw-medium" onclick="abrirDetalleRuta(${ruta.id}, '${ruta.codigo}', '${ruta.nombre.replace(/'/g, "\\'")}')">
            Ver recorrido y horarios <i class="bi bi-arrow-right ms-1"></i>
          </button>
        </div>
      </article>
    `;
  }).join("");
}

async function cargarFiltros() {
  try {
    const [resZonas, resTipos] = await Promise.all([
      apiFetch("/catalogos/zonas"),
      apiFetch("/catalogos/tipos-transporte"),
    ]);

    if (resZonas?.ok && resZonas.data?.data) {
      const selZona = document.getElementById("filtro-zona");
      resZonas.data.data.forEach((z) => {
        selZona.insertAdjacentHTML("beforeend", `<option value="${z.id}">${z.nombre}</option>`);
      });
    }

    if (resTipos?.ok && resTipos.data?.data) {
      const selTipo = document.getElementById("filtro-tipo");
      resTipos.data.data.forEach((t) => {
        selTipo.insertAdjacentHTML("beforeend", `<option value="${t.id}">${t.nombre}</option>`);
      });
    }
  } catch {
    // Si aún no están integrados los catálogos, los selectores mantienen la opción general
  }
}

async function cargarRutas() {
  const texto = document.getElementById("filtro-texto").value.trim().toLowerCase();
  const zonaId = document.getElementById("filtro-zona").value;
  const tipoId = document.getElementById("filtro-tipo").value;

  try {
    // Si se filtra por zona, consultamos el endpoint especializado del Integrante 5
    const endpoint = zonaId ? `/consultas/rutas-por-zona?zona_id=${zonaId}` : "/rutas";
    const res = await apiFetch(endpoint);

    if (res?.ok && Array.isArray(res.data?.data)) {
      rutasCache = res.data.data;
    } else {
      throw new Error("Endpoint aún no disponible");
    }
  } catch {
    // Datos de muestra mientras se fusionan las ramas de los demás integrantes
    rutasCache = [
      {
        id: 1,
        codigo: "PK-01",
        nombre: "Inca Llojeta — Parque Urbano Central",
        tipo_transporte_id: 2,
        tipo_transporte: "PumaKatari",
        origen: "Inca Llojeta",
        destino: "PUC",
        descripcion: "Conexión directa desde la ladera oeste hacia el centro paceño con paradas señalizadas.",
        paradas_destacadas: ["Inca Llojeta", "Sopocachi", "El Prado", "PUC"],
      },
      {
        id: 2,
        codigo: "TL-ROJA",
        nombre: "Línea Roja (16 de Julio — Estación Central)",
        tipo_transporte_id: 1,
        tipo_transporte: "Mi Teleférico",
        origen: "El Alto (16 de Julio)",
        destino: "Estación Central",
        descripcion: "Transporte por cable de alta frecuencia entre El Alto y la zona norte de La Paz.",
        paradas_destacadas: ["16 de Julio", "Cementerio", "Estación Central"],
      },
      {
        id: 3,
        codigo: "MB-242",
        nombre: "Achumani — Pérez Velasco",
        tipo_transporte_id: 4,
        tipo_transporte: "Minibús",
        origen: "Achumani",
        destino: "Pérez Velasco",
        descripcion: "Servicio continuo Zona Sur – Centro.",
        paradas_destacadas: ["Calle 22 Achumani", "Obrajes", "Av. Arce"],
      },
    ];
  }

  const filtradas = rutasCache.filter((r) => {
    const coincideTipo = !tipoId || String(r.tipo_transporte_id) === String(tipoId);
    const coincideTexto =
      !texto ||
      (r.codigo || "").toLowerCase().includes(texto) ||
      (r.nombre || "").toLowerCase().includes(texto) ||
      (r.origen || "").toLowerCase().includes(texto) ||
      (r.destino || "").toLowerCase().includes(texto) ||
      (r.paradas_destacadas || []).some((p) => p.toLowerCase().includes(texto));
    return coincideTipo && coincideTexto;
  });

  renderizarTarjetasMasonry(filtradas);
}

async function abrirDetalleRuta(rutaId, codigo, nombre) {
  document.getElementById("modal-ruta-codigo").textContent = codigo;
  document.getElementById("modal-ruta-nombre").textContent = nombre;
  const cuerpo = document.getElementById("modal-ruta-cuerpo");
  cuerpo.innerHTML = `<div class="text-center py-4 text-muted small">Cargando recorridos y horarios...</div>`;

  const modal = new bootstrap.Modal(document.getElementById("modalDetalleRuta"));
  modal.show();

  try {
    const res = await apiFetch(`/consultas/ruta-detalle/${rutaId}`);
    if (res?.ok && res.data?.data) {
      const info = res.data.data;
      const recorridosHtml = (info.recorridos || []).map((rec) => `
        <div class="mb-3">
          <h6 class="fw-bold text-uppercase small text-muted mb-2">Sentido: ${rec.sentido}</h6>
          <ol class="list-group list-group-numbered list-group-flush border rounded-3">
            ${(rec.paradas || []).map((p) => `<li class="list-group-item small py-2">${p.nombre} <span class="text-muted">(${p.zona || ""})</span></li>`).join("")}
          </ol>
        </div>
      `).join("");

      const horariosHtml = (info.horarios || []).length
        ? `<div class="table-responsive mt-3">
             <table class="table table-sm table-bordered small mb-0">
               <thead class="table-light">
                 <tr><th>Sentido</th><th>Día</th><th>Horario</th><th>Frecuencia</th></tr>
               </thead>
               <tbody>
                 ${info.horarios.map((h) => `
                   <tr>
                     <td class="text-capitalize">${h.sentido}</td>
                     <td>${h.tipo_dia}</td>
                     <td>${h.hora_inicio} - ${h.hora_fin}</td>
                     <td>${h.intervalo_min ? `Cada ${h.intervalo_min} min` : "Según demanda"}</td>
                   </tr>
                 `).join("")}
               </tbody>
             </table>
           </div>`
        : `<p class="text-muted small mb-0">Sin horarios registrados para esta ruta.</p>`;

      cuerpo.innerHTML = `${recorridosHtml}<hr><h6 class="fw-bold small mb-2">Horarios de Salida</h6>${horariosHtml}`;
      return;
    }
  } catch {
    // Fallback informativo mientras el Integrante 5 conecta /consultas/ruta-detalle
  }

  cuerpo.innerHTML = `
    <p class="small text-muted mb-0">
      El detalle completo de paradas ordenadas y frecuencias estará disponible en cuanto se integre el endpoint <code>/api/consultas/ruta-detalle/${rutaId}</code>.
    </p>
  `;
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
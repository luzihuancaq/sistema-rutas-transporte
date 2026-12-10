let modalSimple, modalZona;
let macrodistritosCache = [];

async function cargarTiposTransporte() {
  const res = await apiFetch("/catalogos/tipos-transporte");
  const grid = document.getElementById("grid-tipos");
  if (!res?.ok) return;

  const lista = res.data.datos || res.data.data || [];
  grid.innerHTML = lista
    .map(
      (t) => `
      <article class="masonry-item">
        <div class="d-flex justify-content-between align-items-center">
          <div>
            <span class="text-muted small d-block">ID #${t.id}</span>
            <h3 class="h6 fw-bold mb-0 text-capitalize">${t.nombre}</h3>
          </div>
          <button class="btn btn-outline-dark btn-sm rounded-pill px-3"
                  onclick="abrirModalSimple('tipos-transporte', 'Tipo de Transporte', ${t.id}, '${t.nombre.replace(/'/g, "\\'")}')">
            Editar
          </button>
        </div>
      </article>`
    )
    .join("");
}

async function cargarMacrodistritos() {
  const res = await apiFetch("/catalogos/macrodistritos");
  const grid = document.getElementById("grid-macros");
  if (!res?.ok) return;

  macrodistritosCache = res.data.datos || res.data.data || [];

  const selectMacro = document.getElementById("zona-macrodistrito");
  selectMacro.innerHTML = macrodistritosCache
    .map((m) => `<option value="${m.id}">${m.nombre}</option>`)
    .join("");

  grid.innerHTML = macrodistritosCache
    .map(
      (m) => `
      <article class="masonry-item">
        <div class="d-flex justify-content-between align-items-center">
          <div>
            <span class="text-muted small d-block">Macrodistrito #${m.id}</span>
            <h3 class="h6 fw-bold mb-0">${m.nombre}</h3>
          </div>
          <button class="btn btn-outline-dark btn-sm rounded-pill px-3"
                  onclick="abrirModalSimple('macrodistritos', 'Macrodistrito', ${m.id}, '${m.nombre.replace(/'/g, "\\'")}')">
            Editar
          </button>
        </div>
      </article>`
    )
    .join("");
}

async function cargarZonas() {
  const res = await apiFetch("/catalogos/zonas");
  const grid = document.getElementById("grid-zonas");
  if (!res?.ok) return;

  const lista = res.data.datos || res.data.data || [];
  grid.innerHTML = lista
    .map(
      (z) => `
      <article class="masonry-item">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <span class="badge bg-secondary-subtle text-dark rounded-pill">${z.macrodistrito}</span>
        </div>
        <h3 class="h6 fw-bold mb-2">${z.nombre}</h3>
        <div class="pt-2 border-top d-flex justify-content-end">
          <button class="btn btn-outline-dark btn-sm rounded-pill px-3"
                  onclick='abrirModalZona(${JSON.stringify(z)})'>
            Editar
          </button>
        </div>
      </article>`
    )
    .join("");
}

function abrirModalSimple(recurso, etiqueta, id = "", nombre = "") {
  document.getElementById("simple-recurso").value = recurso;
  document.getElementById("simple-id").value = id;
  document.getElementById("simple-nombre").value = nombre;
  document.getElementById("titulo-modal-simple").textContent = id
    ? `Editar ${etiqueta}`
    : `Nuevo ${etiqueta}`;
  modalSimple.show();
}

async function guardarSimple(e) {
  e.preventDefault();
  const recurso = document.getElementById("simple-recurso").value;
  const id = document.getElementById("simple-id").value;
  const nombre = document.getElementById("simple-nombre").value.trim();

  const endpoint = id ? `/catalogos/${recurso}/${id}` : `/catalogos/${recurso}`;
  const method = id ? "PUT" : "POST";

  const res = await apiFetch(endpoint, {
    method,
    body: JSON.stringify({ nombre }),
  });

  if (res?.ok && res.data?.ok) {
    modalSimple.hide();
    mostrarAlerta("Registro guardado correctamente", "success");
    if (recurso === "tipos-transporte") await cargarTiposTransporte();
    if (recurso === "macrodistritos") {
      await cargarMacrodistritos();
      await cargarZonas();
    }
  } else {
    mostrarAlerta(res?.data?.error || "Error al guardar el registro", "danger");
  }
}

function abrirModalZona(z = null) {
  document.getElementById("form-zona").reset();
  document.getElementById("zona-id").value = z ? z.id : "";
  document.getElementById("titulo-modal-zona").textContent = z ? "Editar Zona" : "Nueva Zona";
  if (z) {
    document.getElementById("zona-macrodistrito").value = z.macrodistrito_id;
    document.getElementById("zona-nombre").value = z.nombre;
  }
  modalZona.show();
}

async function guardarZona(e) {
  e.preventDefault();
  const id = document.getElementById("zona-id").value;
  const payload = {
    macrodistrito_id: Number(document.getElementById("zona-macrodistrito").value),
    nombre: document.getElementById("zona-nombre").value.trim(),
  };

  const res = await apiFetch(id ? `/catalogos/zonas/${id}` : "/catalogos/zonas", {
    method: id ? "PUT" : "POST",
    body: JSON.stringify(payload),
  });

  if (res?.ok && res.data?.ok) {
    modalZona.hide();
    mostrarAlerta("Zona guardada correctamente", "success");
    await cargarZonas();
  } else {
    mostrarAlerta(res?.data?.error || "Error al guardar la zona", "danger");
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  if (!protegerVista(["administrador"])) return;

  modalSimple = new bootstrap.Modal(document.getElementById("modalCatalogoSimple"));
  modalZona = new bootstrap.Modal(document.getElementById("modalZona"));

  document.getElementById("form-catalogo-simple").addEventListener("submit", guardarSimple);
  document.getElementById("form-zona").addEventListener("submit", guardarZona);

  await cargarTiposTransporte();
  await cargarMacrodistritos();
  await cargarZonas();
});
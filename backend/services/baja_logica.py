"""
Servicio de baja lógica (soft delete) y reactivación.

Solo aplica a tablas que tienen columna `estado`:
parada, ruta y recorrido. (tipo_transporte, macrodistrito y zona no
tienen `estado`, así que no admiten baja lógica.)

Todas las funciones devuelven (resultado, error):
  - éxito: (True, None)
  - fallo: (None, (mensaje, codigo_http))
y el endpoint solo hace:  error_json(*error)
"""

from backend.services.validaciones import ESTADO_ACTIVA, ESTADO_INACTIVA

ESTADO_ACTIVO_M = "Activo"
ESTADO_INACTIVO_M = "Inactivo"

CONFIG = {
    "parada": {
        "activo": ESTADO_ACTIVA,
        "inactivo": ESTADO_INACTIVA,
        "no_encontrado": "Parada no encontrada",
        "ya_inactivo": "La parada ya está inactiva",
        "ya_activo": "La parada ya está activa",
        "bloqueos": [],
    },
    "ruta": {
        "activo": ESTADO_ACTIVA,
        "inactivo": ESTADO_INACTIVA,
        "no_encontrado": "Ruta no encontrada",
        "ya_inactivo": "La ruta ya está inactiva",
        "ya_activo": "La ruta ya está activa",
        "bloqueos": [
            (
                "SELECT COUNT(*) AS n FROM recorrido "
                "WHERE ruta_id = %s AND estado = '" + ESTADO_ACTIVO_M + "'",
                "No se puede dar de baja: la ruta tiene recorridos activos",
            ),
            (
                "SELECT COUNT(*) AS n FROM asignacion "
                "WHERE ruta_id = %s AND (fecha_fin IS NULL OR fecha_fin >= CURDATE())",
                "No se puede dar de baja: la ruta tiene unidades asignadas vigentes",
            ),
        ],
    },
    "recorrido": {
        "activo": ESTADO_ACTIVO_M,
        "inactivo": ESTADO_INACTIVO_M,
        "no_encontrado": "Recorrido no encontrado",
        "ya_inactivo": "El recorrido ya está inactivo",
        "ya_activo": "El recorrido ya está activo",
        "bloqueos": [],
    },
}


def _cambiar_estado(db, cur, tabla, registro_id, activar):
    cfg = CONFIG.get(tabla)
    if cfg is None:
        raise ValueError(f"Tabla no permitida para baja lógica: {tabla}")

    cur.execute(f"SELECT estado FROM {tabla} WHERE id = %s", (registro_id,))
    fila = cur.fetchone()

    if fila is None:
        return None, (cfg["no_encontrado"], 404)

    destino = cfg["activo"] if activar else cfg["inactivo"]
    if fila["estado"] == destino:
        return None, (cfg["ya_activo"] if activar else cfg["ya_inactivo"], 409)


    if not activar:
        for consulta, mensaje in cfg["bloqueos"]:
            cur.execute(consulta, (registro_id,))
            if cur.fetchone()["n"] > 0:
                return None, (mensaje, 409)

    cur.execute(f"UPDATE {tabla} SET estado = %s WHERE id = %s", (destino, registro_id))
    db.commit()
    return True, None


def dar_baja(db, cur, tabla, registro_id):
    """Marca el registro como inactivo. Devuelve (True, None) o (None, (msg, codigo))."""
    return _cambiar_estado(db, cur, tabla, registro_id, activar=False)


def reactivar(db, cur, tabla, registro_id):
    """Marca el registro como activo. Devuelve (True, None) o (None, (msg, codigo))."""
    return _cambiar_estado(db, cur, tabla, registro_id, activar=True)
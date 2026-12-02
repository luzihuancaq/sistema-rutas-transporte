from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, verify_jwt_in_request

from backend.db import get_db
from backend.security import require_roles
from backend.services.validaciones import (
    ESTADO_ACTIVA,
    ESTADO_INACTIVA,
    error_json,
    existe_registro,
    nombre_duplicado,
    obtener_json,
    validar_id,
    validar_texto,
)

paradas_bp = Blueprint("paradas", __name__)

# Permisos (según la tabla del equipo):
#   Visitante y Operador -> solo lectura de paradas ACTIVAS (GET, sin token)
#   Administrador        -> C R U D (baja lógica) + ver inactivas y reactivar

_PARADA_SELECT = """
    SELECT p.id, p.nombre, p.referencia, p.estado,
           p.zona_id, z.nombre AS zona,
           z.macrodistrito_id, m.nombre AS macrodistrito
    FROM parada p
    JOIN zona z ON z.id = p.zona_id
    JOIN macrodistrito m ON m.id = z.macrodistrito_id
"""


def _es_admin():
    """
    True si la petición trae un JWT válido con rol administrador.
    Si no hay token, devuelve False (no lanza error), porque el
    visitante puede consultar sin iniciar sesión.
    """
    verify_jwt_in_request(optional=True)
    return get_jwt().get("rol") == "administrador"


# ---------------------------------------------------------------------------
# Listar:  GET /api/paradas
#   Filtros opcionales: ?zona_id=3  ?macrodistrito_id=2  ?q=plaza
#   ?estado=activa (por defecto) | inactiva | todas   (inactiva/todas: solo admin)
# ---------------------------------------------------------------------------

@paradas_bp.route("", methods=["GET"])
def listar_paradas():
    estado = request.args.get("estado", "activa").strip().lower()
    if estado not in ("activa", "inactiva", "todas"):
        return error_json("El parámetro 'estado' debe ser: activa, inactiva o todas")

    if estado != "activa" and not _es_admin():
        return error_json("Solo el administrador puede ver paradas inactivas", 403)

    condiciones = []
    parametros = []

    if estado == "activa":
        condiciones.append("p.estado = %s")
        parametros.append(ESTADO_ACTIVA)
    elif estado == "inactiva":
        condiciones.append("p.estado = %s")
        parametros.append(ESTADO_INACTIVA)

    zona_id = request.args.get("zona_id", type=int)
    if zona_id is not None:
        condiciones.append("p.zona_id = %s")
        parametros.append(zona_id)

    macro_id = request.args.get("macrodistrito_id", type=int)
    if macro_id is not None:
        condiciones.append("z.macrodistrito_id = %s")
        parametros.append(macro_id)

    texto = request.args.get("q", "").strip()
    if texto:
        condiciones.append("p.nombre LIKE %s")
        parametros.append(f"%{texto}%")

    consulta = _PARADA_SELECT
    if condiciones:
        consulta += " WHERE " + " AND ".join(condiciones)
    consulta += " ORDER BY m.nombre, z.nombre, p.nombre"

    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(consulta, tuple(parametros))
        filas = cur.fetchall()
    finally:
        cur.close()

    return jsonify({"ok": True, "datos": filas}), 200


# ---------------------------------------------------------------------------
# Obtener una parada:  GET /api/paradas/<id>
# ---------------------------------------------------------------------------

@paradas_bp.route("/<int:parada_id>", methods=["GET"])
def obtener_parada(parada_id):
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(_PARADA_SELECT + " WHERE p.id = %s", (parada_id,))
        fila = cur.fetchone()
    finally:
        cur.close()

    # Una parada inactiva solo la ve el administrador; para los demás "no existe"
    if fila is None or (fila["estado"] != ESTADO_ACTIVA and not _es_admin()):
        return error_json("Parada no encontrada", 404)

    return jsonify({"ok": True, "datos": fila}), 200


# ---------------------------------------------------------------------------
# Crear:  POST /api/paradas     (solo administrador)
#   Body: {"zona_id": 1, "nombre": "...", "referencia": "..."}
# ---------------------------------------------------------------------------

@paradas_bp.route("", methods=["POST"])
@require_roles("administrador")
def crear_parada():
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", 120)
    if err:
        return error_json(err)

    referencia, err = validar_texto(datos, "referencia", 200)
    if err:
        return error_json(err)

    zona_id, err = validar_id(datos, "zona_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, "zona", zona_id):
            return error_json("La zona indicada no existe", 404)

        if nombre_duplicado(cur, "parada", nombre,
                            campo_extra="zona_id", valor_extra=zona_id):
            return error_json("Ya existe una parada con ese nombre en esa zona", 409)

        # Toda parada nueva nace activa
        cur.execute(
            "INSERT INTO parada (zona_id, nombre, referencia, estado) "
            "VALUES (%s, %s, %s, %s)",
            (zona_id, nombre, referencia, ESTADO_ACTIVA),
        )
        db.commit()
        nuevo_id = cur.lastrowid
    finally:
        cur.close()

    return jsonify({
        "ok": True,
        "datos": {
            "id": nuevo_id, "zona_id": zona_id, "nombre": nombre,
            "referencia": referencia, "estado": ESTADO_ACTIVA,
        },
    }), 201


# ---------------------------------------------------------------------------
# Actualizar:  PUT /api/paradas/<id>     (solo administrador)
#   Body: {"zona_id": 1, "nombre": "...", "referencia": "..."}
#   El estado no se cambia aquí: para eso están DELETE y reactivar.
# ---------------------------------------------------------------------------

@paradas_bp.route("/<int:parada_id>", methods=["PUT"])
@require_roles("administrador")
def actualizar_parada(parada_id):
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", 120)
    if err:
        return error_json(err)

    referencia, err = validar_texto(datos, "referencia", 200)
    if err:
        return error_json(err)

    zona_id, err = validar_id(datos, "zona_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, "parada", parada_id):
            return error_json("Parada no encontrada", 404)

        if not existe_registro(cur, "zona", zona_id):
            return error_json("La zona indicada no existe", 404)

        if nombre_duplicado(cur, "parada", nombre, excluir_id=parada_id,
                            campo_extra="zona_id", valor_extra=zona_id):
            return error_json("Ya existe otra parada con ese nombre en esa zona", 409)

        cur.execute(
            "UPDATE parada SET zona_id = %s, nombre = %s, referencia = %s WHERE id = %s",
            (zona_id, nombre, referencia, parada_id),
        )
        db.commit()
    finally:
        cur.close()

    return jsonify({
        "ok": True,
        "datos": {
            "id": parada_id, "zona_id": zona_id,
            "nombre": nombre, "referencia": referencia,
        },
    }), 200


# ---------------------------------------------------------------------------
# Baja lógica:  DELETE /api/paradas/<id>     (solo administrador)
#   No borra la fila: solo cambia el estado a "Inactiva".
#   Así no se rompen los recorridos que ya usaban esa parada.
# ---------------------------------------------------------------------------

@paradas_bp.route("/<int:parada_id>", methods=["DELETE"])
@require_roles("administrador")
def dar_baja_parada(parada_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT estado FROM parada WHERE id = %s", (parada_id,))
        fila = cur.fetchone()

        if fila is None:
            return error_json("Parada no encontrada", 404)

        if fila["estado"] == ESTADO_INACTIVA:
            return error_json("La parada ya está inactiva", 409)

        cur.execute(
            "UPDATE parada SET estado = %s WHERE id = %s",
            (ESTADO_INACTIVA, parada_id),
        )
        db.commit()
    finally:
        cur.close()

    return jsonify({"ok": True, "mensaje": "Parada dada de baja (inactiva)"}), 200


# ---------------------------------------------------------------------------
# Reactivar:  PATCH /api/paradas/<id>/reactivar     (solo administrador)
# ---------------------------------------------------------------------------

@paradas_bp.route("/<int:parada_id>/reactivar", methods=["PATCH"])
@require_roles("administrador")
def reactivar_parada(parada_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT estado FROM parada WHERE id = %s", (parada_id,))
        fila = cur.fetchone()

        if fila is None:
            return error_json("Parada no encontrada", 404)

        if fila["estado"] == ESTADO_ACTIVA:
            return error_json("La parada ya está activa", 409)

        cur.execute(
            "UPDATE parada SET estado = %s WHERE id = %s",
            (ESTADO_ACTIVA, parada_id),
        )
        db.commit()
    finally:
        cur.close()

    return jsonify({"ok": True, "mensaje": "Parada reactivada"}), 200
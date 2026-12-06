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

rutas_bp = Blueprint("rutas", __name__)

_TABLA = "ruta"
_TABLA_TIPO = "tipo_transporte"

_RUTA_SELECT = """
    SELECT r.id, r.nombre, r.descripcion, r.estado,
           r.tipo_transporte_id, t.nombre AS tipo_transporte
    FROM ruta r
    JOIN tipo_transporte t ON t.id = r.tipo_transporte_id
"""


def _es_admin():
    """
    True si la petición trae un JWT válido con rol administrador.
    Sin token devuelve False (no lanza error), porque el visitante
    puede consultar sin iniciar sesión.
    """
    verify_jwt_in_request(optional=True)
    return get_jwt().get("rol") == "administrador"



@rutas_bp.route("", methods=["GET"])
def listar_rutas():
    estado = request.args.get("estado", "activa").strip().lower()
    if estado not in ("activa", "inactiva", "todas"):
        return error_json("El parámetro 'estado' debe ser: activa, inactiva o todas")

    if estado != "activa" and not _es_admin():
        return error_json("Solo el administrador puede ver rutas inactivas", 403)

    condiciones = []
    parametros = []

    if estado == "activa":
        condiciones.append("r.estado = %s")
        parametros.append(ESTADO_ACTIVA)
    elif estado == "inactiva":
        condiciones.append("r.estado = %s")
        parametros.append(ESTADO_INACTIVA)

    tipo_id = request.args.get("tipo_transporte_id", type=int)
    if tipo_id is not None:
        condiciones.append("r.tipo_transporte_id = %s")
        parametros.append(tipo_id)

    texto = request.args.get("q", "").strip()
    if texto:
        condiciones.append("r.nombre LIKE %s")
        parametros.append(f"%{texto}%")

    consulta = _RUTA_SELECT
    if condiciones:
        consulta += " WHERE " + " AND ".join(condiciones)
    consulta += " ORDER BY t.nombre, r.nombre"

    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(consulta, tuple(parametros))
        filas = cur.fetchall()
    finally:
        cur.close()

    return jsonify({"ok": True, "datos": filas}), 200



@rutas_bp.route("/<int:ruta_id>", methods=["GET"])
def obtener_ruta(ruta_id):
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(_RUTA_SELECT + " WHERE r.id = %s", (ruta_id,))
        fila = cur.fetchone()
    finally:
        cur.close()

    if fila is None or (fila["estado"] != ESTADO_ACTIVA and not _es_admin()):
        return error_json("Ruta no encontrada", 404)

    return jsonify({"ok": True, "datos": fila}), 200



@rutas_bp.route("", methods=["POST"])
@require_roles("administrador")
def crear_ruta():
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", 120)
    if err:
        return error_json(err)

    descripcion, err = validar_texto(datos, "descripcion", 200)
    if err:
        return error_json(err)

    tipo_id, err = validar_id(datos, "tipo_transporte_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, _TABLA_TIPO, tipo_id):
            return error_json("El tipo de transporte indicado no existe", 404)

        if nombre_duplicado(cur, _TABLA, nombre,
                            campo_extra="tipo_transporte_id", valor_extra=tipo_id):
            return error_json("Ya existe una ruta con ese nombre para ese tipo de transporte", 409)


        cur.execute(
            "INSERT INTO ruta (tipo_transporte_id, nombre, descripcion, estado) "
            "VALUES (%s, %s, %s, %s)",
            (tipo_id, nombre, descripcion, ESTADO_ACTIVA),
        )
        db.commit()
        nuevo_id = cur.lastrowid
    finally:
        cur.close()

    return jsonify({
        "ok": True,
        "datos": {
            "id": nuevo_id, "tipo_transporte_id": tipo_id, "nombre": nombre,
            "descripcion": descripcion, "estado": ESTADO_ACTIVA,
        },
    }), 201



@rutas_bp.route("/<int:ruta_id>", methods=["PUT"])
@require_roles("administrador")
def actualizar_ruta(ruta_id):
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", 120)
    if err:
        return error_json(err)

    descripcion, err = validar_texto(datos, "descripcion", 200)
    if err:
        return error_json(err)

    tipo_id, err = validar_id(datos, "tipo_transporte_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, _TABLA, ruta_id):
            return error_json("Ruta no encontrada", 404)

        if not existe_registro(cur, _TABLA_TIPO, tipo_id):
            return error_json("El tipo de transporte indicado no existe", 404)

        if nombre_duplicado(cur, _TABLA, nombre, excluir_id=ruta_id,
                            campo_extra="tipo_transporte_id", valor_extra=tipo_id):
            return error_json("Ya existe otra ruta con ese nombre para ese tipo de transporte", 409)

        cur.execute(
            "UPDATE ruta SET tipo_transporte_id = %s, nombre = %s, descripcion = %s "
            "WHERE id = %s",
            (tipo_id, nombre, descripcion, ruta_id),
        )
        db.commit()
    finally:
        cur.close()

    return jsonify({
        "ok": True,
        "datos": {
            "id": ruta_id, "tipo_transporte_id": tipo_id,
            "nombre": nombre, "descripcion": descripcion,
        },
    }), 200


# ---------------------------------------------------------------------------
# Baja lógica:  DELETE /api/rutas/<id>     (solo administrador)
#   No borra la fila: solo cambia el estado a "Inactiva".
# ---------------------------------------------------------------------------

@rutas_bp.route("/<int:ruta_id>", methods=["DELETE"])
@require_roles("administrador")
def dar_baja_ruta(ruta_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT estado FROM ruta WHERE id = %s", (ruta_id,))
        fila = cur.fetchone()

        if fila is None:
            return error_json("Ruta no encontrada", 404)

        if fila["estado"] == ESTADO_INACTIVA:
            return error_json("La ruta ya está inactiva", 409)

        cur.execute(
            "UPDATE ruta SET estado = %s WHERE id = %s",
            (ESTADO_INACTIVA, ruta_id),
        )
        db.commit()
    finally:
        cur.close()

    return jsonify({"ok": True, "mensaje": "Ruta dada de baja (inactiva)"}), 200



@rutas_bp.route("/<int:ruta_id>/reactivar", methods=["PATCH"])
@require_roles("administrador")
def reactivar_ruta(ruta_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT estado FROM ruta WHERE id = %s", (ruta_id,))
        fila = cur.fetchone()

        if fila is None:
            return error_json("Ruta no encontrada", 404)

        if fila["estado"] == ESTADO_ACTIVA:
            return error_json("La ruta ya está activa", 409)

        cur.execute(
            "UPDATE ruta SET estado = %s WHERE id = %s",
            (ESTADO_ACTIVA, ruta_id),
        )
        db.commit()
    finally:
        cur.close()

    return jsonify({"ok": True, "mensaje": "Ruta reactivada"}), 200
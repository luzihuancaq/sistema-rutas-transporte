from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, verify_jwt_in_request

from backend.db import get_db
from backend.security import require_roles
from backend.services.baja_logica import dar_baja, reactivar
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

    nombre, err = validar_texto(datos, "nombre", 100)
    if err:
        return error_json(err)

    descripcion, err = validar_texto(datos, "descripcion", 255, obligatorio=False)
    if err:
        return error_json(err)

    tipo_id, err = validar_id(datos, "tipo_transporte_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, "tipo_transporte", tipo_id):
            return error_json("El tipo de transporte indicado no existe", 404)

        if nombre_duplicado(cur, "ruta", nombre,
                            campo_extra="tipo_transporte_id", valor_extra=tipo_id):
            return error_json("Ya existe una ruta con ese nombre para ese tipo de transporte", 409)

        # Toda ruta nueva nace activa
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

    nombre, err = validar_texto(datos, "nombre", 100)
    if err:
        return error_json(err)

    descripcion, err = validar_texto(datos, "descripcion", 255, obligatorio=False)
    if err:
        return error_json(err)

    tipo_id, err = validar_id(datos, "tipo_transporte_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, "ruta", ruta_id):
            return error_json("Ruta no encontrada", 404)

        if not existe_registro(cur, "tipo_transporte", tipo_id):
            return error_json("El tipo de transporte indicado no existe", 404)

        if nombre_duplicado(cur, "ruta", nombre, excluir_id=ruta_id,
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



@rutas_bp.route("/<int:ruta_id>", methods=["DELETE"])
@require_roles("administrador")
def dar_baja_ruta(ruta_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        _, error = dar_baja(db, cur, "ruta", ruta_id)
    finally:
        cur.close()

    if error:
        return error_json(*error)
    return jsonify({"ok": True, "mensaje": "Ruta dada de baja (inactiva)"}), 200



@rutas_bp.route("/<int:ruta_id>/reactivar", methods=["PATCH"])
@require_roles("administrador")
def reactivar_ruta(ruta_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        _, error = reactivar(db, cur, "ruta", ruta_id)
    finally:
        cur.close()

    if error:
        return error_json(*error)
    return jsonify({"ok": True, "mensaje": "Ruta reactivada"}), 200

@rutas_bp.route("/<int:ruta_id>/recorridos", methods=["GET"])
def obtener_recorridos_ruta(ruta_id):
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute("SELECT id, sentido FROM recorrido WHERE ruta_id = %s ORDER BY id", (ruta_id,))
        recorridos = cur.fetchall()
        for rec in recorridos:
            cur.execute("""
                SELECT rp.parada_id, rp.orden, p.nombre, z.nombre AS zona
                FROM recorrido_parada rp
                JOIN parada p ON rp.parada_id = p.id
                JOIN zona z ON p.zona_id = z.id
                WHERE rp.recorrido_id = %s
                ORDER BY rp.orden ASC
            """, (rec["id"],))
            rec["paradas"] = cur.fetchall()
        return jsonify({"ok": True, "datos": recorridos}), 200
    finally:
        cur.close()


@rutas_bp.route("/<int:ruta_id>/recorridos", methods=["PUT"])
@require_roles("administrador")
def guardar_recorridos_ruta(ruta_id):
    datos, err = obtener_json()
    if err:
        return error_json(err)

    paradas_ida = datos.get("ida", [])
    paradas_vuelta = datos.get("vuelta", [])

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, "ruta", ruta_id):
            return error_json("Ruta no encontrada", 404)

        for sentido, lista_paradas in (("ida", paradas_ida), ("vuelta", paradas_vuelta)):
            cur.execute(
                "SELECT id FROM recorrido WHERE ruta_id = %s AND sentido = %s",
                (ruta_id, sentido),
            )
            rec = cur.fetchone()
            if rec:
                rec_id = rec["id"]
                cur.execute("DELETE FROM recorrido_parada WHERE recorrido_id = %s", (rec_id,))
            else:
                cur.execute(
                    "INSERT INTO recorrido (ruta_id, sentido) VALUES (%s, %s)",
                    (ruta_id, sentido),
                )
                rec_id = cur.lastrowid

            for orden, parada_id in enumerate(lista_paradas, start=1):
                cur.execute(
                    "INSERT INTO recorrido_parada (recorrido_id, parada_id, orden) VALUES (%s, %s, %s)",
                    (rec_id, int(parada_id), orden),
                )

        db.commit()
        return jsonify({"ok": True, "mensaje": "Recorridos de ida y vuelta guardados"}), 200
    finally:
        cur.close()
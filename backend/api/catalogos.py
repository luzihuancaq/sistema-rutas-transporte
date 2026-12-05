from flask import Blueprint, jsonify, request

from backend.db import get_db
from backend.security import require_roles
from backend.services.validaciones import (
    error_json,
    existe_registro,
    nombre_duplicado,
    obtener_json,
    validar_id,
    validar_texto,
)

catalogos_bp = Blueprint("catalogos", __name__)

# Permisos (según la tabla del equipo):
#   Visitante y Operador -> solo lectura (GET, sin token)
#   Administrador        -> crear y actualizar (POST, PUT). Sin borrado.


# ---------------------------------------------------------------------------
# Funciones auxiliares para tipo_transporte y macrodistrito (misma estructura)
# ---------------------------------------------------------------------------

def _listar_simple(tabla):
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(f"SELECT id, nombre FROM {tabla} ORDER BY nombre")
        filas = cur.fetchall()
    finally:
        cur.close()
    return jsonify({"ok": True, "datos": filas}), 200


def _obtener_simple(tabla, registro_id):
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(f"SELECT id, nombre FROM {tabla} WHERE id = %s", (registro_id,))
        fila = cur.fetchone()
    finally:
        cur.close()

    if fila is None:
        return error_json("Registro no encontrado", 404)
    return jsonify({"ok": True, "datos": fila}), 200


def _crear_simple(tabla, max_len):
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", max_len)
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if nombre_duplicado(cur, tabla, nombre):
            return error_json("Ya existe un registro con ese nombre", 409)

        cur.execute(f"INSERT INTO {tabla} (nombre) VALUES (%s)", (nombre,))
        db.commit()
        nuevo_id = cur.lastrowid
    finally:
        cur.close()

    return jsonify({"ok": True, "datos": {"id": nuevo_id, "nombre": nombre}}), 201


def _actualizar_simple(tabla, registro_id, max_len):
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", max_len)
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, tabla, registro_id):
            return error_json("Registro no encontrado", 404)

        if nombre_duplicado(cur, tabla, nombre, excluir_id=registro_id):
            return error_json("Ya existe otro registro con ese nombre", 409)

        cur.execute(f"UPDATE {tabla} SET nombre = %s WHERE id = %s", (nombre, registro_id))
        db.commit()
    finally:
        cur.close()

    return jsonify({"ok": True, "datos": {"id": registro_id, "nombre": nombre}}), 200


# ---------------------------------------------------------------------------
# Tipos de transporte  ->  /api/catalogos/tipos-transporte
# ---------------------------------------------------------------------------

@catalogos_bp.route("/tipos-transporte", methods=["GET"])
def listar_tipos_transporte():
    return _listar_simple("tipo_transporte")


@catalogos_bp.route("/tipos-transporte/<int:tipo_id>", methods=["GET"])
def obtener_tipo_transporte(tipo_id):
    return _obtener_simple("tipo_transporte", tipo_id)


@catalogos_bp.route("/tipos-transporte", methods=["POST"])
@require_roles("administrador")
def crear_tipo_transporte():
    return _crear_simple("tipo_transporte", 50)


@catalogos_bp.route("/tipos-transporte/<int:tipo_id>", methods=["PUT"])
@require_roles("administrador")
def actualizar_tipo_transporte(tipo_id):
    return _actualizar_simple("tipo_transporte", tipo_id, 50)


# ---------------------------------------------------------------------------
# Macrodistritos  ->  /api/catalogos/macrodistritos
# ---------------------------------------------------------------------------

@catalogos_bp.route("/macrodistritos", methods=["GET"])
def listar_macrodistritos():
    return _listar_simple("macrodistrito")


@catalogos_bp.route("/macrodistritos/<int:macro_id>", methods=["GET"])
def obtener_macrodistrito(macro_id):
    return _obtener_simple("macrodistrito", macro_id)


@catalogos_bp.route("/macrodistritos", methods=["POST"])
@require_roles("administrador")
def crear_macrodistrito():
    return _crear_simple("macrodistrito", 80)


@catalogos_bp.route("/macrodistritos/<int:macro_id>", methods=["PUT"])
@require_roles("administrador")
def actualizar_macrodistrito(macro_id):
    return _actualizar_simple("macrodistrito", macro_id, 80)


# ---------------------------------------------------------------------------
# Zonas  ->  /api/catalogos/zonas   (cada zona pertenece a un macrodistrito)
# ---------------------------------------------------------------------------

_ZONA_SELECT = """
    SELECT z.id, z.nombre, z.macrodistrito_id, m.nombre AS macrodistrito
    FROM zona z
    JOIN macrodistrito m ON m.id = z.macrodistrito_id
"""


@catalogos_bp.route("/zonas", methods=["GET"])
def listar_zonas():
    # Filtro opcional: /api/catalogos/zonas?macrodistrito_id=2
    macro_id = request.args.get("macrodistrito_id", type=int)

    consulta = _ZONA_SELECT
    parametros = []
    if macro_id is not None:
        consulta += " WHERE z.macrodistrito_id = %s"
        parametros.append(macro_id)
    consulta += " ORDER BY m.nombre, z.nombre"

    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(consulta, tuple(parametros))
        filas = cur.fetchall()
    finally:
        cur.close()

    return jsonify({"ok": True, "datos": filas}), 200


@catalogos_bp.route("/zonas/<int:zona_id>", methods=["GET"])
def obtener_zona(zona_id):
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(_ZONA_SELECT + " WHERE z.id = %s", (zona_id,))
        fila = cur.fetchone()
    finally:
        cur.close()

    if fila is None:
        return error_json("Zona no encontrada", 404)
    return jsonify({"ok": True, "datos": fila}), 200


@catalogos_bp.route("/zonas", methods=["POST"])
@require_roles("administrador")
def crear_zona():
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", 100)
    if err:
        return error_json(err)

    macro_id, err = validar_id(datos, "macrodistrito_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, "macrodistrito", macro_id):
            return error_json("El macrodistrito indicado no existe", 404)

        if nombre_duplicado(cur, "zona", nombre,
                            campo_extra="macrodistrito_id", valor_extra=macro_id):
            return error_json("Ya existe una zona con ese nombre en ese macrodistrito", 409)

        cur.execute(
            "INSERT INTO zona (macrodistrito_id, nombre) VALUES (%s, %s)",
            (macro_id, nombre),
        )
        db.commit()
        nuevo_id = cur.lastrowid
    finally:
        cur.close()

    return jsonify({
        "ok": True,
        "datos": {"id": nuevo_id, "nombre": nombre, "macrodistrito_id": macro_id},
    }), 201


@catalogos_bp.route("/zonas/<int:zona_id>", methods=["PUT"])
@require_roles("administrador")
def actualizar_zona(zona_id):
    datos, err = obtener_json()
    if err:
        return error_json(err)

    nombre, err = validar_texto(datos, "nombre", 100)
    if err:
        return error_json(err)

    macro_id, err = validar_id(datos, "macrodistrito_id")
    if err:
        return error_json(err)

    db = get_db()
    cur = db.cursor(dictionary=True)
    try:
        if not existe_registro(cur, "zona", zona_id):
            return error_json("Zona no encontrada", 404)

        if not existe_registro(cur, "macrodistrito", macro_id):
            return error_json("El macrodistrito indicado no existe", 404)

        if nombre_duplicado(cur, "zona", nombre, excluir_id=zona_id,
                            campo_extra="macrodistrito_id", valor_extra=macro_id):
            return error_json("Ya existe una zona con ese nombre en ese macrodistrito", 409)

        cur.execute(
            "UPDATE zona SET nombre = %s, macrodistrito_id = %s WHERE id = %s",
            (nombre, macro_id, zona_id),
        )
        db.commit()
    finally:
        cur.close()

    return jsonify({
        "ok": True,
        "datos": {"id": zona_id, "nombre": nombre, "macrodistrito_id": macro_id},
    }), 200
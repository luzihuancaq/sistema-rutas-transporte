from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, verify_jwt_in_request
from backend.db import get_db
from backend.security import require_roles

unidades_bp = Blueprint("unidades", __name__)

ESTADOS_VALIDOS = ("Operativa", "Mantenimiento", "Baja")


def _es_staff():
    verify_jwt_in_request(optional=True)
    return get_jwt().get("rol") in ("administrador", "operador")


@unidades_bp.route("", methods=["GET"], strict_slashes=False)
def listar_unidades():
    incluir_bajas = request.args.get("incluir_bajas", "0") == "1"
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        sql = "SELECT id, placa, marca, modelo, capacidad, estado FROM unidad"
        if not (_es_staff() and incluir_bajas):
            sql += " WHERE estado != 'Baja'"
        sql += " ORDER BY id ASC"

        cur.execute(sql)
        return jsonify({"ok": True, "data": cur.fetchall()}), 200
    finally:
        cur.close()


@unidades_bp.route("/<int:id>", methods=["GET"])
def obtener_unidad(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute(
            "SELECT id, placa, marca, modelo, capacidad, estado FROM unidad WHERE id = %s",
            (id,),
        )
        unidad = cur.fetchone()

        if not unidad or (unidad["estado"] == "Baja" and not _es_staff()):
            return jsonify({"ok": False, "error": "Unidad no encontrada"}), 404

        return jsonify({"ok": True, "data": unidad}), 200
    finally:
        cur.close()


@unidades_bp.route("", methods=["POST"], strict_slashes=False)
@require_roles("administrador", "operador")
def crear_unidad():
    datos = request.get_json() or {}
    placa = (datos.get("placa") or "").strip().upper()
    capacidad = datos.get("capacidad")
    estado = datos.get("estado", "Operativa")

    if not placa or not capacidad:
        return jsonify({"ok": False, "error": "Placa y capacidad son obligatorios"}), 400

    if estado not in ("Operativa", "Mantenimiento"):
        return jsonify({"ok": False, "error": "Estado inicial debe ser Operativa o Mantenimiento"}), 400

    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id FROM unidad WHERE placa = %s", (placa,))
        if cur.fetchone():
            return jsonify({"ok": False, "error": "Ya existe una unidad con esa placa"}), 409

        sql = """
            INSERT INTO unidad (placa, marca, modelo, capacidad, estado)
            VALUES (%s, %s, %s, %s, %s)
        """
        valores = (
            placa,
            (datos.get("marca") or "").strip() or None,
            (datos.get("modelo") or "").strip() or None,
            capacidad,
            estado,
        )
        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "ok": True,
            "mensaje": "Unidad registrada correctamente",
            "id": cur.lastrowid,
        }), 201
    finally:
        cur.close()


@unidades_bp.route("/<int:id>", methods=["PUT"])
@require_roles("administrador", "operador")
def actualizar_unidad(id):
    datos = request.get_json() or {}
    placa = (datos.get("placa") or "").strip().upper()
    capacidad = datos.get("capacidad")
    estado = datos.get("estado", "Operativa")

    if not placa or not capacidad:
        return jsonify({"ok": False, "error": "Placa y capacidad son obligatorios"}), 400

    if estado not in ESTADOS_VALIDOS:
        return jsonify({"ok": False, "error": "Estado no válido"}), 400

    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id FROM unidad WHERE id = %s", (id,))
        if not cur.fetchone():
            return jsonify({"ok": False, "error": "Unidad no encontrada"}), 404

        cur.execute("SELECT id FROM unidad WHERE placa = %s AND id != %s", (placa, id))
        if cur.fetchone():
            return jsonify({"ok": False, "error": "La placa ya pertenece a otra unidad"}), 409

        sql = """
            UPDATE unidad
            SET placa = %s, marca = %s, modelo = %s, capacidad = %s, estado = %s
            WHERE id = %s
        """
        valores = (
            placa,
            (datos.get("marca") or "").strip() or None,
            (datos.get("modelo") or "").strip() or None,
            capacidad,
            estado,
            id,
        )
        cur.execute(sql, valores)
        db.commit()

        return jsonify({"ok": True, "mensaje": "Unidad actualizada correctamente"}), 200
    finally:
        cur.close()


@unidades_bp.route("/<int:id>", methods=["DELETE"])
@require_roles("administrador")
def eliminar_unidad(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id FROM unidad WHERE id = %s", (id,))
        if not cur.fetchone():
            return jsonify({"ok": False, "error": "Unidad no encontrada"}), 404

        cur.execute("SELECT id FROM asignacion WHERE unidad_id = %s AND fecha_fin IS NULL", (id,))
        if cur.fetchone():
            return jsonify({"ok": False, "error": "No se puede dar de baja una unidad con asignación vigente"}), 400

        cur.execute("UPDATE unidad SET estado = 'Baja' WHERE id = %s", (id,))
        db.commit()

        return jsonify({"ok": True, "mensaje": "Unidad dada de baja correctamente"}), 200
    finally:
        cur.close()
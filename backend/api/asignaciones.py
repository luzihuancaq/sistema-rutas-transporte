
from flask import Blueprint, jsonify, request
from backend.db import get_db

asignaciones_bp = Blueprint("asignaciones", __name__)


@asignaciones_bp.route("/", methods=["GET"])
def listar_asignaciones():
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT * FROM asignacion")
        asignaciones = cur.fetchall()
        return jsonify(asignaciones), 200
    finally:
        cur.close()


@asignaciones_bp.route("/<int:id>", methods=["GET"])
def obtener_asignacion(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT * FROM asignacion WHERE id = %s", (id,))
        asignacion = cur.fetchone()

        if not asignacion:
            return jsonify({"error": "Asignacion no encontrada"}), 404

        return jsonify(asignacion), 200
    finally:
        cur.close()


@asignaciones_bp.route("/", methods=["POST"])
def crear_asignacion():
    datos = request.get_json()

    if not datos:
        return jsonify({"error": "Debe enviar los datos"}), 400

    db = get_db()
    cur = db.cursor()

    try:
        sql = """
            INSERT INTO asignacion
            (unidad_id, ruta_id, fecha_inicio, fecha_fin)
            VALUES (%s, %s, %s, %s)
        """

        valores = (
            datos.get("unidad_id"),
            datos.get("ruta_id"),
            datos.get("fecha_inicio"),
            datos.get("fecha_fin")
        )

        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "mensaje": "Asignacion registrada correctamente",
            "id": cur.lastrowid
        }), 201
    finally:
        cur.close()


@asignaciones_bp.route("/<int:id>", methods=["PUT"])
def actualizar_asignacion(id):
    datos = request.get_json()

    if not datos:
        return jsonify({"error": "Debe enviar los datos"}), 400

    db = get_db()
    cur = db.cursor()

    try:
        cur.execute("SELECT id FROM asignacion WHERE id = %s", (id,))

        if not cur.fetchone():
            return jsonify({"error": "Asignacion no encontrada"}), 404

        sql = """
            UPDATE asignacion
            SET unidad_id = %s,
                ruta_id = %s,
                fecha_inicio = %s,
                fecha_fin = %s
            WHERE id = %s
        """

        valores = (
            datos.get("unidad_id"),
            datos.get("ruta_id"),
            datos.get("fecha_inicio"),
            datos.get("fecha_fin"),
            id
        )

        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "mensaje": "Asignacion actualizada correctamente"
        }), 200
    finally:
        cur.close()


@asignaciones_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_asignacion(id):
    db = get_db()
    cur = db.cursor()

    try:
        cur.execute("DELETE FROM asignacion WHERE id = %s", (id,))
        db.commit()

        if cur.rowcount == 0:
            return jsonify({"error": "Asignacion no encontrada"}), 404

        return jsonify({
            "mensaje": "Asignacion eliminada correctamente"
        }), 200
    finally:
        cur.close()

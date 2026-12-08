
from flask import Blueprint, jsonify, request
from backend.db import get_db

unidades_bp = Blueprint("unidades", __name__)


@unidades_bp.route("/", methods=["GET"])
def listar_unidades():
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT * FROM unidad")
        unidades = cur.fetchall()
        return jsonify(unidades), 200
    finally:
        cur.close()


@unidades_bp.route("/<int:id>", methods=["GET"])
def obtener_unidad(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT * FROM unidad WHERE id = %s", (id,))
        unidad = cur.fetchone()

        if not unidad:
            return jsonify({"error": "Unidad no encontrada"}), 404

        return jsonify(unidad), 200
    finally:
        cur.close()


@unidades_bp.route("/", methods=["POST"])
def crear_unidad():
    datos = request.get_json()

    if not datos:
        return jsonify({"error": "Debe enviar los datos"}), 400

    db = get_db()
    cur = db.cursor()

    try:
        sql = """
            INSERT INTO unidad
            (placa, marca, modelo, capacidad, estado)
            VALUES (%s, %s, %s, %s, %s)
        """

        valores = (
            datos.get("placa"),
            datos.get("marca"),
            datos.get("modelo"),
            datos.get("capacidad"),
            datos.get("estado", "Operativa")
        )

        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "mensaje": "Unidad registrada correctamente",
            "id": cur.lastrowid
        }), 201
    finally:
        cur.close()


@unidades_bp.route("/<int:id>", methods=["PUT"])
def actualizar_unidad(id):
    datos = request.get_json()

    if not datos:
        return jsonify({"error": "Debe enviar los datos"}), 400

    db = get_db()
    cur = db.cursor()

    try:
        cur.execute("SELECT id FROM unidad WHERE id = %s", (id,))

        if not cur.fetchone():
            return jsonify({"error": "Unidad no encontrada"}), 404

        sql = """
            UPDATE unidad
            SET placa = %s,
                marca = %s,
                modelo = %s,
                capacidad = %s,
                estado = %s
            WHERE id = %s
        """

        valores = (
            datos.get("placa"),
            datos.get("marca"),
            datos.get("modelo"),
            datos.get("capacidad"),
            datos.get("estado"),
            id
        )

        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "mensaje": "Unidad actualizada correctamente"
        }), 200
    finally:
        cur.close()


@unidades_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_unidad(id):
    db = get_db()
    cur = db.cursor()

    try:
        cur.execute("DELETE FROM unidad WHERE id = %s", (id,))
        db.commit()

        if cur.rowcount == 0:
            return jsonify({"error": "Unidad no encontrada"}), 404

        return jsonify({
            "mensaje": "Unidad eliminada correctamente"
        }), 200
    finally:
        cur.close()

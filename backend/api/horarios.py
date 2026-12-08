
from flask import Blueprint, jsonify, request
from backend.db import get_db
from datetime import timedelta, time

horarios_bp = Blueprint("horarios", __name__)


def convertir_horarios(horarios):
    for horario in horarios:
        for campo, valor in horario.items():

            if isinstance(valor, timedelta):
                segundos = int(valor.total_seconds())
                horas = segundos // 3600
                minutos = (segundos % 3600) // 60
                segundos = segundos % 60

                horario[campo] = (
                    f"{horas:02d}:{minutos:02d}:{segundos:02d}"
                )

            elif isinstance(valor, time):
                horario[campo] = valor.strftime("%H:%M:%S")

    return horarios


@horarios_bp.route("/", methods=["GET"])
def listar_horarios():
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT * FROM horario")
        horarios = cur.fetchall()

        horarios = convertir_horarios(horarios)

        return jsonify(horarios), 200
    finally:
        cur.close()


@horarios_bp.route("/<int:id>", methods=["GET"])
def obtener_horario(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT * FROM horario WHERE id = %s", (id,))
        horario = cur.fetchone()

        if not horario:
            return jsonify({"error": "Horario no encontrado"}), 404

        horario = convertir_horarios([horario])[0]

        return jsonify(horario), 200
    finally:
        cur.close()


@horarios_bp.route("/", methods=["POST"])
def crear_horario():
    datos = request.get_json()

    if not datos:
        return jsonify({"error": "Debe enviar los datos"}), 400

    tipo_dia = datos.get("tipo_dia")

    tipos_validos = ["dia_habil", "sabado", "domingo_feriado"]

    if tipo_dia not in tipos_validos:
        return jsonify({"error": "Tipo de dia no valido"}), 400

    db = get_db()
    cur = db.cursor()

    try:
        sql = """
            INSERT INTO horario
            (recorrido_id, tipo_dia, hora_inicio, hora_fin,
             intervalo_min, es_referencial)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        valores = (
            datos.get("recorrido_id"),
            tipo_dia,
            datos.get("hora_inicio"),
            datos.get("hora_fin"),
            datos.get("intervalo_min"),
            datos.get("es_referencial", False)
        )

        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "mensaje": "Horario registrado correctamente",
            "id": cur.lastrowid
        }), 201
    finally:
        cur.close()


@horarios_bp.route("/<int:id>", methods=["PUT"])
def actualizar_horario(id):
    datos = request.get_json()

    if not datos:
        return jsonify({"error": "Debe enviar los datos"}), 400

    tipo_dia = datos.get("tipo_dia")

    tipos_validos = ["dia_habil", "sabado", "domingo_feriado"]

    if tipo_dia not in tipos_validos:
        return jsonify({"error": "Tipo de dia no valido"}), 400

    db = get_db()
    cur = db.cursor()

    try:
        cur.execute("SELECT id FROM horario WHERE id = %s", (id,))

        if not cur.fetchone():
            return jsonify({"error": "Horario no encontrado"}), 404

        sql = """
            UPDATE horario
            SET recorrido_id = %s,
                tipo_dia = %s,
                hora_inicio = %s,
                hora_fin = %s,
                intervalo_min = %s,
                es_referencial = %s
            WHERE id = %s
        """

        valores = (
            datos.get("recorrido_id"),
            tipo_dia,
            datos.get("hora_inicio"),
            datos.get("hora_fin"),
            datos.get("intervalo_min"),
            datos.get("es_referencial", False),
            id
        )

        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "mensaje": "Horario actualizado correctamente"
        }), 200
    finally:
        cur.close()


@horarios_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_horario(id):
    db = get_db()
    cur = db.cursor()

    try:
        cur.execute("DELETE FROM horario WHERE id = %s", (id,))
        db.commit()

        if cur.rowcount == 0:
            return jsonify({"error": "Horario no encontrado"}), 404

        return jsonify({
            "mensaje": "Horario eliminado correctamente"
        }), 200
    finally:
        cur.close()

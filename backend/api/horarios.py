from datetime import time, timedelta
from flask import Blueprint, jsonify, request
from backend.db import get_db
from backend.security import require_roles

horarios_bp = Blueprint("horarios", __name__)

TIPOS_VALIDOS = ("dia_habil", "sabado", "domingo_feriado")


def convertir_horarios(horarios):
    for horario in horarios:
        for campo, valor in horario.items():
            if isinstance(valor, timedelta):
                segundos = int(valor.total_seconds())
                horas = segundos // 3600
                minutos = (segundos % 3600) // 60
                horario[campo] = f"{horas:02d}:{minutos:02d}"
            elif isinstance(valor, time):
                horario[campo] = valor.strftime("%H:%M")
    return horarios


@horarios_bp.route("", methods=["GET"], strict_slashes=False)
def listar_horarios():
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        sql = """
            SELECT h.id, h.recorrido_id, h.tipo_dia, h.hora_inicio, h.hora_fin,
                   h.intervalo_min, h.es_referencial,
                   rec.sentido, r.id AS ruta_id, r.nombre AS ruta_nombre
            FROM horario h
            JOIN recorrido rec ON h.recorrido_id = rec.id
            JOIN ruta r ON rec.ruta_id = r.id
            WHERE r.estado = 'Activa'
            ORDER BY r.nombre, rec.sentido, h.tipo_dia
        """
        cur.execute(sql)
        horarios = convertir_horarios(cur.fetchall())
        return jsonify({"ok": True, "data": horarios}), 200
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
            return jsonify({"ok": False, "error": "Horario no encontrado"}), 404

        horario = convertir_horarios([horario])[0]
        return jsonify({"ok": True, "data": horario}), 200
    finally:
        cur.close()


@horarios_bp.route("", methods=["POST"], strict_slashes=False)
@require_roles("administrador", "operador")
def crear_horario():
    datos = request.get_json() or {}
    tipo_dia = datos.get("tipo_dia")
    recorrido_id = datos.get("recorrido_id")
    hora_inicio = datos.get("hora_inicio")
    hora_fin = datos.get("hora_fin")

    if not recorrido_id or not hora_inicio or not hora_fin:
        return jsonify({"ok": False, "error": "recorrido_id, hora_inicio y hora_fin son obligatorios"}), 400

    if tipo_dia not in TIPOS_VALIDOS:
        return jsonify({"ok": False, "error": "Tipo de día no válido"}), 400

    if hora_fin <= hora_inicio:
        return jsonify({"ok": False, "error": "hora_fin debe ser mayor a hora_inicio"}), 400

    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id FROM recorrido WHERE id = %s", (recorrido_id,))
        if not cur.fetchone():
            return jsonify({"ok": False, "error": "El recorrido indicado no existe"}), 404

        sql = """
            INSERT INTO horario
            (recorrido_id, tipo_dia, hora_inicio, hora_fin, intervalo_min, es_referencial)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        valores = (
            recorrido_id,
            tipo_dia,
            hora_inicio,
            hora_fin,
            datos.get("intervalo_min"),
            1 if datos.get("es_referencial") else 0,
        )
        cur.execute(sql, valores)
        db.commit()

        return jsonify({
            "ok": True,
            "mensaje": "Horario registrado correctamente",
            "id": cur.lastrowid,
        }), 201
    finally:
        cur.close()


@horarios_bp.route("/<int:id>", methods=["PUT"])
@require_roles("administrador", "operador")
def actualizar_horario(id):
    datos = request.get_json() or {}
    tipo_dia = datos.get("tipo_dia")
    recorrido_id = datos.get("recorrido_id")
    hora_inicio = datos.get("hora_inicio")
    hora_fin = datos.get("hora_fin")

    if not recorrido_id or not hora_inicio or not hora_fin:
        return jsonify({"ok": False, "error": "recorrido_id, hora_inicio y hora_fin son obligatorios"}), 400

    if tipo_dia not in TIPOS_VALIDOS:
        return jsonify({"ok": False, "error": "Tipo de día no válido"}), 400

    if hora_fin <= hora_inicio:
        return jsonify({"ok": False, "error": "hora_fin debe ser mayor a hora_inicio"}), 400

    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id FROM horario WHERE id = %s", (id,))
        if not cur.fetchone():
            return jsonify({"ok": False, "error": "Horario no encontrado"}), 404

        sql = """
            UPDATE horario
            SET recorrido_id = %s, tipo_dia = %s, hora_inicio = %s,
                hora_fin = %s, intervalo_min = %s, es_referencial = %s
            WHERE id = %s
        """
        valores = (
            recorrido_id,
            tipo_dia,
            hora_inicio,
            hora_fin,
            datos.get("intervalo_min"),
            1 if datos.get("es_referencial") else 0,
            id,
        )
        cur.execute(sql, valores)
        db.commit()

        return jsonify({"ok": True, "mensaje": "Horario actualizado correctamente"}), 200
    finally:
        cur.close()


@horarios_bp.route("/<int:id>", methods=["DELETE"])
@require_roles("administrador")
def eliminar_horario(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("DELETE FROM horario WHERE id = %s", (id,))
        db.commit()

        if cur.rowcount == 0:
            return jsonify({"ok": False, "error": "Horario no encontrado"}), 404

        return jsonify({"ok": True, "mensaje": "Horario eliminado correctamente"}), 200
    finally:
        cur.close()
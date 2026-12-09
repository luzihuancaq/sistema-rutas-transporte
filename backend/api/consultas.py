from flask import Blueprint, jsonify, request
from backend.db import get_db

consultas_bp = Blueprint("consultas", __name__)


@consultas_bp.route("/por-parada/<string:parada_nombre>", methods=["GET"])
def obtener_rutas_por_parada(parada_nombre):
    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT DISTINCT r.id, r.nombre, r.descripcion,
                   tt.id AS tipo_transporte_id, tt.nombre AS tipo_transporte
            FROM ruta r
            JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id
            JOIN recorrido rec ON r.id = rec.ruta_id
            JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
            JOIN parada p ON rp.parada_id = p.id
            WHERE p.nombre LIKE %s AND r.estado = 'Activa' AND p.estado = 'Activa'
            ORDER BY r.nombre
        """
        cur.execute(query, (f"%{parada_nombre}%",))
        rutas = cur.fetchall()

        if not rutas:
            return jsonify({
                "ok": False,
                "mensaje": f"No se encontraron rutas para la parada: {parada_nombre}",
            }), 404

        return jsonify({"ok": True, "data": rutas, "datos": rutas}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        cur.close()


@consultas_bp.route("/por-zona/<string:zona_nombre>", methods=["GET"])
def obtener_rutas_por_zona(zona_nombre):
    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT r.id, r.nombre, r.descripcion, tt.nombre AS tipo_transporte,
                   GROUP_CONCAT(DISTINCT p.nombre ORDER BY p.nombre SEPARATOR ', ') AS paradas_en_zona
            FROM ruta r
            JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id
            JOIN recorrido rec ON r.id = rec.ruta_id
            JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
            JOIN parada p ON rp.parada_id = p.id
            JOIN zona z ON p.zona_id = z.id
            WHERE z.nombre LIKE %s AND r.estado = 'Activa' AND p.estado = 'Activa'
            GROUP BY r.id, r.nombre, r.descripcion, tt.nombre
            ORDER BY r.nombre
        """
        cur.execute(query, (f"%{zona_nombre}%",))
        rutas = cur.fetchall()

        if not rutas:
            return jsonify({
                "ok": False,
                "mensaje": f"No se encontraron rutas para la zona: {zona_nombre}",
            }), 404

        return jsonify({"ok": True, "data": rutas}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        cur.close()


@consultas_bp.route("/rutas-por-zona", methods=["GET"])
def filtrar_rutas_por_zona_id():
    zona_id = request.args.get("zona_id", type=int)
    if not zona_id:
        return jsonify({"ok": False, "error": "Debe enviar zona_id"}), 400

    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT DISTINCT r.id, r.nombre, r.descripcion,
                   r.tipo_transporte_id, tt.nombre AS tipo_transporte
            FROM ruta r
            JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id
            JOIN recorrido rec ON r.id = rec.ruta_id
            JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
            JOIN parada p ON rp.parada_id = p.id
            WHERE p.zona_id = %s AND r.estado = 'Activa' AND p.estado = 'Activa'
            ORDER BY r.nombre
        """
        cur.execute(query, (zona_id,))
        return jsonify({"ok": True, "data": cur.fetchall()}), 200
    finally:
        cur.close()


@consultas_bp.route("/ruta-detalle/<int:ruta_id>", methods=["GET"])
def obtener_detalle_completo_ruta(ruta_id):
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute("""
            SELECT r.id, r.nombre, r.descripcion, tt.nombre AS tipo_transporte
            FROM ruta r
            JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id
            WHERE r.id = %s AND r.estado = 'Activa'
        """, (ruta_id,))
        ruta = cur.fetchone()
        if not ruta:
            return jsonify({"ok": False, "error": "Ruta no encontrada"}), 404

        cur.execute("SELECT id, sentido FROM recorrido WHERE ruta_id = %s ORDER BY id", (ruta_id,))
        recorridos = cur.fetchall()

        for rec in recorridos:
            cur.execute("""
                SELECT rp.orden, p.id, p.nombre, p.referencia, z.nombre AS zona
                FROM recorrido_parada rp
                JOIN parada p ON rp.parada_id = p.id
                JOIN zona z ON p.zona_id = z.id
                WHERE rp.recorrido_id = %s AND p.estado = 'Activa'
                ORDER BY rp.orden ASC
            """, (rec["id"],))
            rec["paradas"] = cur.fetchall()

        cur.execute("""
            SELECT rec.sentido, h.tipo_dia,
                   TIME_FORMAT(h.hora_inicio, '%H:%i') AS hora_inicio,
                   TIME_FORMAT(h.hora_fin, '%H:%i') AS hora_fin,
                   h.intervalo_min, h.es_referencial
            FROM horario h
            JOIN recorrido rec ON h.recorrido_id = rec.id
            WHERE rec.ruta_id = %s
            ORDER BY rec.sentido, h.tipo_dia
        """, (ruta_id,))
        horarios = cur.fetchall()

        return jsonify({
            "ok": True,
            "data": {**ruta, "recorridos": recorridos, "horarios": horarios},
        }), 200
    finally:
        cur.close()
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, verify_jwt_in_request
from backend.db import get_db

reportes_bp = Blueprint("reportes", __name__)


def _es_staff():
    verify_jwt_in_request(optional=True)
    return get_jwt().get("rol") in ("administrador", "operador")


@reportes_bp.route("/frecuencias", methods=["GET"])
def reporte_frecuencias():
    ruta_id = request.args.get("ruta_id", type=int)
    staff = _es_staff()

    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT r.id AS ruta_id, r.nombre AS ruta_nombre,
                   rec.sentido, h.tipo_dia,
                   TIME_FORMAT(h.hora_inicio, '%H:%i') AS hora_inicio,
                   TIME_FORMAT(h.hora_fin, '%H:%i') AS hora_fin,
                   h.intervalo_min, h.es_referencial,
                   CASE
                     WHEN h.intervalo_min IS NOT NULL AND h.intervalo_min > 0
                     THEN FLOOR(TIMESTAMPDIFF(MINUTE, h.hora_inicio, h.hora_fin) / h.intervalo_min) + 1
                     ELSE NULL
                   END AS salidas_estimadas
            FROM horario h
            JOIN recorrido rec ON h.recorrido_id = rec.id
            JOIN ruta r ON rec.ruta_id = r.id
            WHERE r.estado = 'Activa'
        """
        params = []
        if ruta_id:
            query += " AND r.id = %s"
            params.append(ruta_id)

        query += " ORDER BY r.nombre, rec.sentido, h.tipo_dia"
        cur.execute(query, tuple(params))
        filas = cur.fetchall()

        if not staff:
            for f in filas:
                f.pop("es_referencial", None)

        return jsonify({"ok": True, "data": filas}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        cur.close()


@reportes_bp.route("/unidades-por-ruta", methods=["GET"])
@reportes_bp.route("/unidades-asignadas", methods=["GET"])
def reporte_unidades_asignadas():
    staff = _es_staff()
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute("""
            SELECT r.id, r.nombre, tt.nombre AS tipo_transporte,
                   COUNT(a.id) AS total_unidades
            FROM ruta r
            JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id
            LEFT JOIN asignacion a ON a.ruta_id = r.id
                 AND (a.fecha_fin IS NULL OR a.fecha_fin >= CURDATE())
            LEFT JOIN unidad u ON a.unidad_id = u.id AND u.estado = 'Operativa'
            WHERE r.estado = 'Activa'
            GROUP BY r.id, r.nombre, tt.nombre
            ORDER BY r.nombre
        """)
        rutas = cur.fetchall()

        if staff:
            for r in rutas:
                cur.execute("""
                    SELECT u.placa, u.marca, u.modelo, u.capacidad,
                           DATE_FORMAT(a.fecha_inicio, '%Y-%m-%d') AS fecha_inicio
                    FROM asignacion a
                    JOIN unidad u ON a.unidad_id = u.id
                    WHERE a.ruta_id = %s
                      AND (a.fecha_fin IS NULL OR a.fecha_fin >= CURDATE())
                      AND u.estado = 'Operativa'
                    ORDER BY u.placa
                """, (r["id"],))
                r["unidades"] = cur.fetchall()

        return jsonify({"ok": True, "data": rutas}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    finally:
        cur.close()
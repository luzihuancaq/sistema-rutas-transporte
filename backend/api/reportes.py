
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, verify_jwt_in_request

from backend.db import get_db
from backend.security import require_roles


reportes_bp = Blueprint('reportes', __name__)

def _es_admin():
    """
    True si la petición trae un JWT válido con rol administrador.
    Si no hay token, devuelve False (no lanza error), porque el
    visitante puede consultar sin iniciar sesión.
    """
    verify_jwt_in_request(optional=True)
    return get_jwt().get("rol") == "administrador"

def _es_operador():
    """
    True si la petición trae un JWT válido con rol operador.
    Si no hay token, devuelve False (no lanza error), porque el
    visitante puede consultar sin iniciar sesión.
    """
    verify_jwt_in_request(optional=True)
    return get_jwt().get("rol") == "operador"


# =====================================================================
# PUNTO 5.1: Consultar frecuencias
#GET /api/reportes/frecuencias
#te da toda la tabla de frecuencias
# =====================================================================

@reportes_bp.route('/frecuencias', methods=['GET'])
@require_roles(['administrador', 'operador']) 
def reporte_frecuencias():
    """Resuelve Punto 5: Reporte de frecuencias de salida"""
    ruta_id = request.args.get('ruta_id')
    
    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT r.nombre AS ruta, rec.sentido, h.tipo_dia, 
                   h.hora_inicio, h.hora_fin, h.intervalo_min, h.es_referencial
            FROM horario h
            JOIN recorrido rec ON h.recorrido_id = rec.id
            JOIN ruta r ON rec.ruta_id = r.id
        """
        params = []
        if ruta_id:
            query += " WHERE r.id = %s"
            params.append(ruta_id)
            
        query += " ORDER BY r.nombre, h.tipo_dia"
        
        cur.execute(query, tuple(params))
        frecuencias = cur.fetchall()
        return jsonify(frecuencias), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cur.close()
        
# =====================================================================
# PUNTO 5.2: Consultar unidades asignadas
#GET /api/reportes/unidades-asignadas
# =====================================================================

@reportes_bp.route('/unidades-asignadas', methods=['GET'])
@require_roles(['administrador', 'operador']) 
def reporte_unidades_asignadas():
    """Resuelve Punto 5: Reporte de unidades asignadas por ruta"""
    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT r.nombre AS ruta, u.placa, u.marca, u.modelo, 
                   u.capacidad, a.fecha_inicio, a.fecha_fin
            FROM asignacion a
            JOIN ruta r ON a.ruta_id = r.id
            JOIN unidad u ON a.unidad_id = u.id
            WHERE a.fecha_fin IS NULL OR a.fecha_fin >= CURDATE()
            ORDER BY r.nombre
        """
        cur.execute(query)
        asignaciones = cur.fetchall()
        return jsonify(asignaciones), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cur.close()
       
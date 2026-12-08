from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, verify_jwt_in_request

from backend.db import get_db
from backend.security import require_roles


consultas_bp = Blueprint('consultas', __name__)

# =====================================================================
# PUNTO 4.1: Consultar rutas disponibles según una PARADA (por URL)
#GET /api/consultas/por-parada/<string>
# Plaza Isabel La Católica, Plaza Villarroel, Plaza Triangula, Calle 17 de Obrajes, Calle 21 de Calacoto
# =====================================================================
@consultas_bp.route('/por-parada/<string:parada_nombre>', methods=['GET'])
def obtener_rutas_por_parada(parada_nombre):
    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT DISTINCT r.id, r.nombre, r.descripcion, tt.nombre as tipo_transporte
            FROM ruta r
            JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id
            JOIN recorrido rec ON r.id = rec.ruta_id
            JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
            JOIN parada p ON rp.parada_id = p.id
            WHERE p.nombre LIKE %s AND r.estado = 'Activa'
        """
        cur.execute(query, (f"%{parada_nombre}%",))
        rutas = cur.fetchall() 
        
        if not rutas:
            return jsonify({"mensaje": f"No se encontraron rutas para la parada: {parada_nombre}"}), 404
            
        return jsonify(rutas), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cur.close()

# =====================================================================
# PUNTO 4.2: Consultar rutas disponibles según una ZONA (por URL)
# GET /api/consultas/por-zona/<string>
#San jorge, Miraflores, Obrajes, Calacoto
# =====================================================================
@consultas_bp.route('/por-zona/<string:zona_nombre>', methods=['GET'])
def obtener_rutas_por_zona(zona_nombre):
    cur = get_db().cursor(dictionary=True)
    try:
        query = """
            SELECT DISTINCT r.nombre as ruta, p.nombre as parada
            FROM ruta r
            JOIN recorrido rec ON r.id = rec.ruta_id
            JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
            JOIN parada p ON rp.parada_id = p.id
            JOIN zona z ON p.zona_id = z.id
            WHERE z.nombre LIKE %s AND r.estado = 'Activa'
        """
        cur.execute(query, (f"%{zona_nombre}%",))
        rutas = cur.fetchall()
        
        if not rutas:
            return jsonify({"mensaje": f"No se encontraron rutas para la zona: {zona_nombre}"}), 404
            
        return jsonify(rutas), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cur.close()
from flask import jsonify
import mysql.connector

def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"ok": False, "error": "Solicitud inválida (400)"}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"ok": False, "error": "No autenticado (401)"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"ok": False, "error": "Sin permisos suficientes (403)"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"ok": False, "error": "Recurso no encontrado (404)"}), 404

    @app.errorhandler(409)
    def conflict(e):
        return jsonify({"ok": False, "error": "Conflicto de datos (409)"}), 409

    @app.errorhandler(mysql.connector.Error)
    def handle_mysql_error(e):
        return jsonify({"ok": False, "error": f"Error de base de datos: {e.msg}"}), 400

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"ok": False, "error": "Error interno del servidor (500)"}), 500
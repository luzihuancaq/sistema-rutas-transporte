from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from backend.config import Config
from backend.db import init_db
from backend.errors import register_error_handlers
from backend.api import register_api_blueprints
from backend.web.views import web_bp



jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    jwt.init_app(app)
    init_db(app)
    register_error_handlers(app)
    register_api_blueprints(app)
    app.register_blueprint(web_bp)

    # mensajes para errores de jwt
    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({"ok": False, "error": "Token JWT requerido"}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({"ok": False, "error": "Token JWT inválido"}), 401

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return jsonify({"ok": False, "error": "El token JWT ha expirado"}), 401

    return app
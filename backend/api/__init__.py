from flask import jsonify


def register_api_blueprints(app):
    # endpoint de prueba inicial para verificar que la api responde
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"ok": True, "mensaje": "API Transporte funcionando"}), 200

    ### IMPORTANTE
    ### QUITAR EL COMENTARIO PARA REALIZAR LAS PRUEBAS EN LOCAL CADA UNO,
    ### UNA VEZ LA FUNCIONALIDAD QUEDE HECHA, PARA REALIZAR EL COMMIT Y HACER PULLREQUEST
    ### QUITAR EL COMENTARIO SOLO DE ESA FUNCIONALIDAD TRABAJADA PARA EVITAR CONFLICTOS

    from backend.api.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")

    from backend.api.usuarios import usuarios_bp
    app.register_blueprint(usuarios_bp, url_prefix="/api/usuarios")

    from backend.api.catalogos import catalogos_bp
    app.register_blueprint(catalogos_bp, url_prefix="/api/catalogos")

    from backend.api.paradas import paradas_bp
    app.register_blueprint(paradas_bp, url_prefix="/api/paradas")

    from backend.api.rutas import rutas_bp
    app.register_blueprint(rutas_bp, url_prefix="/api/rutas")

    from backend.api.horarios import horarios_bp
    app.register_blueprint(horarios_bp, url_prefix="/api/horarios")

    from backend.api.unidades import unidades_bp
    app.register_blueprint(unidades_bp, url_prefix="/api/unidades")

    from backend.api.asignaciones import asignaciones_bp
    app.register_blueprint(asignaciones_bp, url_prefix="/api/asignaciones")

    from backend.api.consultas import consultas_bp
    app.register_blueprint(consultas_bp, url_prefix="/api/consultas")

    from backend.api.reportes import reportes_bp
    app.register_blueprint(reportes_bp, url_prefix="/api/reportes")
    
    from backend.api.reportes import reportes_bp
    app.register_blueprint(reportes_bp, url_prefix="/api/reportes")

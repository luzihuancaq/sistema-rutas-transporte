from flask import Blueprint, render_template

web_bp = Blueprint("web", __name__)


@web_bp.route("/")
def index():
    return render_template("publico/index.html")


@web_bp.route("/reportes")
def reportes():
    return render_template("reportes/index.html")


@web_bp.route("/login")
def login():
    return render_template("auth/login.html")


@web_bp.route("/perfil")
def perfil():
    return render_template("auth/perfil.html")


@web_bp.route("/panel/usuarios")
def admin_usuarios():
    return render_template("admin/usuarios.html")
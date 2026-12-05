from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from backend.db import get_db
from backend.security import verify_password, hash_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    body = request.get_json() or {}
    correo = (body.get("correo") or "").strip().lower()
    password = body.get("password") or ""

    if not correo or not password:
        return jsonify({"ok": False, "error": "Correo y contraseña requeridos"}), 400

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT u.id, u.nombre, u.correo, u.password_hash, u.estado, r.nombre AS rol
        FROM usuario u
        INNER JOIN rol r ON u.rol_id = r.id
        WHERE u.correo = %s
        """,
        (correo,),
    )
    user = cursor.fetchone()

    if not user or not verify_password(password, user["password_hash"]):
        return jsonify({"ok": False, "error": "Credenciales incorrectas"}), 401

    if user["estado"] != "Activa":
        return jsonify({"ok": False, "error": "El usuario se encuentra inactivo"}), 403

    # Guardamos el rol en additional_claims para que @require_roles lo lea
    access_token = create_access_token(
        identity=str(user["id"]),
        additional_claims={"rol": user["rol"], "nombre": user["nombre"]},
    )

    return jsonify({
        "ok": True,
        "access_token": access_token,
        "usuario": {
            "id": user["id"],
            "nombre": user["nombre"],
            "correo": user["correo"],
            "rol": user["rol"],
        },
    }), 200


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    user_id = get_jwt_identity()
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT u.id, u.nombre, u.correo, u.estado, r.id AS rol_id, r.nombre AS rol
        FROM usuario u
        INNER JOIN rol r ON u.rol_id = r.id
        WHERE u.id = %s
        """,
        (user_id,),
    )
    user = cursor.fetchone()

    if not user:
        return jsonify({"ok": False, "error": "Usuario no encontrado"}), 404

    return jsonify({"ok": True, "data": user}), 200


@auth_bp.route("/password", methods=["PUT"])
@jwt_required()
def cambiar_password():
    user_id = get_jwt_identity()
    body = request.get_json() or {}
    password_actual = body.get("password_actual") or ""
    password_nueva = body.get("password_nueva") or ""

    if not password_actual or not password_nueva:
        return jsonify({"ok": False, "error": "Debe ingresar la contraseña actual y la nueva"}), 400

    if len(password_nueva) < 6:
        return jsonify({"ok": False, "error": "La nueva contraseña debe tener al menos 6 caracteres"}), 400

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT password_hash FROM usuario WHERE id = %s", (user_id,))
    user = cursor.fetchone()

    if not user or not verify_password(password_actual, user["password_hash"]):
        return jsonify({"ok": False, "error": "La contraseña actual es incorrecta"}), 401

    nuevo_hash = hash_password(password_nueva)
    cursor.execute(
        "UPDATE usuario SET password_hash = %s WHERE id = %s",
        (nuevo_hash, user_id),
    )
    db.commit()

    return jsonify({"ok": True, "mensaje": "Contraseña actualizada correctamente"}), 200
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.db import get_db
from backend.security import require_roles, hash_password

usuarios_bp = Blueprint("usuarios", __name__)


@usuarios_bp.route("/roles", methods=["GET"])
@jwt_required()
@require_roles("administrador")
def listar_roles():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre FROM rol ORDER BY id ASC")
    roles = cursor.fetchall()
    return jsonify({"ok": True, "data": roles}), 200


@usuarios_bp.route("", methods=["GET"])
@jwt_required()
@require_roles("administrador")
def listar_usuarios():
    incluir_inactivos = request.args.get("incluir_inactivos", "0") == "1"
    db = get_db()
    cursor = db.cursor(dictionary=True)

    query = """
        SELECT u.id, u.nombre, u.correo, u.estado, r.id AS rol_id, r.nombre AS rol
        FROM usuario u
        INNER JOIN rol r ON u.rol_id = r.id
    """
    if not incluir_inactivos:
        query += " WHERE u.estado = 'Activa'"
    query += " ORDER BY u.id ASC"

    cursor.execute(query)
    usuarios = cursor.fetchall()
    return jsonify({"ok": True, "data": usuarios}), 200


@usuarios_bp.route("/<int:usuario_id>", methods=["GET"])
@jwt_required()
@require_roles("administrador")
def obtener_usuario(usuario_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT u.id, u.nombre, u.correo, u.estado, r.id AS rol_id, r.nombre AS rol
        FROM usuario u
        INNER JOIN rol r ON u.rol_id = r.id
        WHERE u.id = %s
        """,
        (usuario_id,),
    )
    usuario = cursor.fetchone()
    if not usuario:
        return jsonify({"ok": False, "error": "Usuario no encontrado"}), 404
    return jsonify({"ok": True, "data": usuario}), 200


@usuarios_bp.route("", methods=["POST"])
@jwt_required()
@require_roles("administrador")
def crear_usuario():
    body = request.get_json() or {}
    nombre = (body.get("nombre") or "").strip()
    correo = (body.get("correo") or "").strip().lower()
    password = body.get("password") or ""
    rol_id = body.get("rol_id")

    if not nombre or not correo or not password or not rol_id:
        return jsonify({"ok": False, "error": "Todos los campos son obligatorios (nombre, correo, password, rol_id)"}), 400

    if len(password) < 6:
        return jsonify({"ok": False, "error": "La contraseña debe tener al menos 6 caracteres"}), 400

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Validar que el rol exista
    cursor.execute("SELECT id FROM rol WHERE id = %s", (rol_id,))
    if not cursor.fetchone():
        return jsonify({"ok": False, "error": "El rol especificado no existe"}), 400

    # Validar correo único
    cursor.execute("SELECT id FROM usuario WHERE correo = %s", (correo,))
    if cursor.fetchone():
        return jsonify({"ok": False, "error": "El correo ya está registrado"}), 409

    password_hash = hash_password(password)
    cursor.execute(
        """
        INSERT INTO usuario (rol_id, nombre, correo, password_hash, estado)
        VALUES (%s, %s, %s, %s, 'Activa')
        """,
        (rol_id, nombre, correo, password_hash),
    )
    db.commit()

    return jsonify({
        "ok": True,
        "mensaje": "Usuario creado correctamente",
        "id": cursor.lastrowid,
    }), 201


@usuarios_bp.route("/<int:usuario_id>", methods=["PUT"])
@jwt_required()
@require_roles("administrador")
def actualizar_usuario(usuario_id):
    body = request.get_json() or {}
    nombre = (body.get("nombre") or "").strip()
    correo = (body.get("correo") or "").strip().lower()
    rol_id = body.get("rol_id")
    password = body.get("password")  # Opcional al editar

    if not nombre or not correo or not rol_id:
        return jsonify({"ok": False, "error": "Nombre, correo y rol_id son obligatorios"}), 400

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT id FROM usuario WHERE id = %s", (usuario_id,))
    if not cursor.fetchone():
        return jsonify({"ok": False, "error": "Usuario no encontrado"}), 404

    cursor.execute("SELECT id FROM rol WHERE id = %s", (rol_id,))
    if not cursor.fetchone():
        return jsonify({"ok": False, "error": "El rol especificado no existe"}), 400

    cursor.execute(
        "SELECT id FROM usuario WHERE correo = %s AND id != %s",
        (correo, usuario_id),
    )
    if cursor.fetchone():
        return jsonify({"ok": False, "error": "El correo ya pertenece a otro usuario"}), 409

    if password:
        if len(password) < 6:
            return jsonify({"ok": False, "error": "La contraseña debe tener al menos 6 caracteres"}), 400
        cursor.execute(
            """
            UPDATE usuario
            SET nombre = %s, correo = %s, rol_id = %s, password_hash = %s
            WHERE id = %s
            """,
            (nombre, correo, rol_id, hash_password(password), usuario_id),
        )
    else:
        cursor.execute(
            """
            UPDATE usuario
            SET nombre = %s, correo = %s, rol_id = %s
            WHERE id = %s
            """,
            (nombre, correo, rol_id, usuario_id),
        )

    db.commit()
    return jsonify({"ok": True, "mensaje": "Usuario actualizado correctamente"}), 200


@usuarios_bp.route("/<int:usuario_id>", methods=["DELETE"])
@jwt_required()
@require_roles("administrador")
def baja_logica_usuario(usuario_id):
    admin_actual_id = int(get_jwt_identity())
    if admin_actual_id == usuario_id:
        return jsonify({"ok": False, "error": "No puedes dar de baja tu propio usuario activo"}), 400

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, estado FROM usuario WHERE id = %s", (usuario_id,))
    usuario = cursor.fetchone()

    if not usuario:
        return jsonify({"ok": False, "error": "Usuario no encontrado"}), 404

    if usuario["estado"] == "Inactiva":
        return jsonify({"ok": False, "error": "El usuario ya se encuentra inactivo"}), 400

    cursor.execute("UPDATE usuario SET estado = 'Inactiva' WHERE id = %s", (usuario_id,))
    db.commit()
    return jsonify({"ok": True, "mensaje": "Usuario dado de baja correctamente"}), 200


@usuarios_bp.route("/<int:usuario_id>/reactivar", methods=["PUT"])
@jwt_required()
@require_roles("administrador")
def reactivar_usuario(usuario_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, estado FROM usuario WHERE id = %s", (usuario_id,))
    usuario = cursor.fetchone()

    if not usuario:
        return jsonify({"ok": False, "error": "Usuario no encontrado"}), 404

    if usuario["estado"] == "Activa":
        return jsonify({"ok": False, "error": "El usuario ya está activo"}), 400

    cursor.execute("UPDATE usuario SET estado = 'Activa' WHERE id = %s", (usuario_id,))
    db.commit()
    return jsonify({"ok": True, "mensaje": "Usuario reactivado correctamente"}), 200
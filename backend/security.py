from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request
from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(password: str) -> str:
    return generate_password_hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)

def require_roles(*allowed_roles):
    """
    Decorador para validar el rol guardado en los claims del JWT.
    Uso: @require_roles("administrador") o @require_roles("administrador", "operador")
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            rol_usuario = claims.get("rol")
            if rol_usuario not in allowed_roles:
                return jsonify({
                    "ok": False,
                    "error": f"Acceso denegado. Se requiere rol: {', '.join(allowed_roles)}"
                }), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper
from flask import jsonify, request

# Estados que usa la tabla parada (igual que en datos_prueba.sql)
ESTADO_ACTIVA = "Activa"
ESTADO_INACTIVA = "Inactiva"
TABLAS_PERMITIDAS = {"tipo_transporte", "macrodistrito", "zona", "parada", "ruta"}
CAMPOS_EXTRA_PERMITIDOS = {"macrodistrito_id", "zona_id", "tipo_transporte_id"}


def error_json(mensaje, codigo=400):
    """Respuesta de error con el mismo formato que errors.py."""
    return jsonify({"ok": False, "error": mensaje}), codigo


def obtener_json():
    """Devuelve (datos, error). Falla si el body no es un JSON tipo objeto."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return None, "Se esperaba un cuerpo JSON válido"
    return datos, None


def validar_texto(datos, campo, max_len, obligatorio=True):
    """Valida un campo de texto. Devuelve (valor_limpio, error)."""
    valor = datos.get(campo)

    if valor is None or (isinstance(valor, str) and not valor.strip()):
        if obligatorio:
            return None, f"El campo '{campo}' es obligatorio"
        return None, None

    if not isinstance(valor, str):
        return None, f"El campo '{campo}' debe ser texto"

    valor = valor.strip()
    if len(valor) > max_len:
        return None, f"El campo '{campo}' no puede superar {max_len} caracteres"

    return valor, None


def validar_id(datos, campo):
    """Valida que el campo sea un entero positivo. Devuelve (valor, error)."""
    valor = datos.get(campo)

    if valor is None:
        return None, f"El campo '{campo}' es obligatorio"
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        return None, f"El campo '{campo}' debe ser un número entero positivo"

    return valor, None


def existe_registro(cursor, tabla, registro_id):
    """True si existe una fila con ese id en la tabla."""
    if tabla not in TABLAS_PERMITIDAS:
        raise ValueError(f"Tabla no permitida: {tabla}")

    cursor.execute(f"SELECT id FROM {tabla} WHERE id = %s", (registro_id,))
    return cursor.fetchone() is not None


def nombre_duplicado(cursor, tabla, nombre, excluir_id=None,
                     campo_extra=None, valor_extra=None):
    """
    True si ya existe otro registro con ese nombre.
    - excluir_id: se usa al actualizar, para no compararse consigo mismo.
    - campo_extra/valor_extra: para que el nombre sea único solo dentro de
      un grupo (ej: una zona repetida solo cuenta dentro del mismo macrodistrito).
    """
    if tabla not in TABLAS_PERMITIDAS:
        raise ValueError(f"Tabla no permitida: {tabla}")

    consulta = f"SELECT id FROM {tabla} WHERE nombre = %s"
    parametros = [nombre]

    if campo_extra is not None:
        if campo_extra not in CAMPOS_EXTRA_PERMITIDOS:
            raise ValueError(f"Campo no permitido: {campo_extra}")
        consulta += f" AND {campo_extra} = %s"
        parametros.append(valor_extra)

    if excluir_id is not None:
        consulta += " AND id <> %s"
        parametros.append(excluir_id)

    cursor.execute(consulta, tuple(parametros))
    return cursor.fetchone() is not None
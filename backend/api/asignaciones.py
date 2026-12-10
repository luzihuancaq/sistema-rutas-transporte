from flask import Blueprint, jsonify, request
from backend.db import get_db
from backend.security import require_roles

asignaciones_bp = Blueprint("asignaciones", __name__)


@asignaciones_bp.route("", methods=["GET"], strict_slashes=False)
@require_roles("administrador", "operador")
def listar_asignaciones():
    solo_vigentes = request.args.get("vigentes", "0") == "1"
    ruta_id = request.args.get("ruta_id", type=int)

    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        sql = """
            SELECT a.id, a.unidad_id, a.ruta_id,
                   DATE_FORMAT(a.fecha_inicio, '%Y-%m-%d') AS fecha_inicio,
                   DATE_FORMAT(a.fecha_fin, '%Y-%m-%d') AS fecha_fin,
                   r.nombre AS ruta_nombre,
                   u.placa, u.marca, u.modelo, u.estado AS unidad_estado
            FROM asignacion a
            JOIN ruta r ON a.ruta_id = r.id
            JOIN unidad u ON a.unidad_id = u.id
            WHERE 1=1
        """
        valores = []
        if solo_vigentes:
            sql += " AND a.fecha_fin IS NULL"
        if ruta_id:
            sql += " AND a.ruta_id = %s"
            valores.append(ruta_id)

        sql += " ORDER BY a.fecha_inicio DESC, a.id DESC"
        cur.execute(sql, tuple(valores))
        return jsonify({"ok": True, "data": cur.fetchall()}), 200
    finally:
        cur.close()


@asignaciones_bp.route("/<int:id>", methods=["GET"])
@require_roles("administrador", "operador")
def obtener_asignacion(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("""
            SELECT a.id, a.unidad_id, a.ruta_id,
                   DATE_FORMAT(a.fecha_inicio, '%Y-%m-%d') AS fecha_inicio,
                   DATE_FORMAT(a.fecha_fin, '%Y-%m-%d') AS fecha_fin,
                   r.nombre AS ruta_nombre, u.placa
            FROM asignacion a
            JOIN ruta r ON a.ruta_id = r.id
            JOIN unidad u ON a.unidad_id = u.id
            WHERE a.id = %s
        """, (id,))
        asignacion = cur.fetchone()

        if not asignacion:
            return jsonify({"ok": False, "error": "Asignación no encontrada"}), 404

        return jsonify({"ok": True, "data": asignacion}), 200
    finally:
        cur.close()


@asignaciones_bp.route("", methods=["POST"], strict_slashes=False)
@require_roles("administrador", "operador")
def crear_asignacion():
    datos = request.get_json() or {}
    unidad_id = datos.get("unidad_id")
    ruta_id = datos.get("ruta_id")
    fecha_inicio = datos.get("fecha_inicio")
    fecha_fin = datos.get("fecha_fin") or None

    if not unidad_id or not ruta_id or not fecha_inicio:
        return jsonify({"ok": False, "error": "unidad_id, ruta_id y fecha_inicio son obligatorios"}), 400

    if fecha_fin and fecha_fin < fecha_inicio:
        return jsonify({"ok": False, "error": "fecha_fin no puede ser menor a fecha_inicio"}), 400

    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id, estado FROM ruta WHERE id = %s", (ruta_id,))
        ruta = cur.fetchone()
        if not ruta or ruta["estado"] != "Activa":
            return jsonify({"ok": False, "error": "La ruta no existe o está inactiva"}), 400

        cur.execute("SELECT id, estado FROM unidad WHERE id = %s", (unidad_id,))
        unidad = cur.fetchone()
        if not unidad or unidad["estado"] != "Operativa":
            return jsonify({"ok": False, "error": "La unidad no existe o no está operativa"}), 400

        cur.execute("SELECT id FROM asignacion WHERE unidad_id = %s AND fecha_fin IS NULL", (unidad_id,))
        if cur.fetchone():
            return jsonify({"ok": False, "error": "La unidad ya tiene una asignación vigente activa"}), 409

        cur.execute(
            "INSERT INTO asignacion (unidad_id, ruta_id, fecha_inicio, fecha_fin) VALUES (%s, %s, %s, %s)",
            (unidad_id, ruta_id, fecha_inicio, fecha_fin),
        )
        db.commit()

        return jsonify({
            "ok": True,
            "mensaje": "Asignación registrada correctamente",
            "id": cur.lastrowid,
        }), 201
    finally:
        cur.close()


@asignaciones_bp.route("/<int:id>", methods=["PUT"])
@require_roles("administrador", "operador")
def actualizar_asignacion(id):
    datos = request.get_json() or {}
    unidad_id = datos.get("unidad_id")
    ruta_id = datos.get("ruta_id")
    fecha_inicio = datos.get("fecha_inicio")
    fecha_fin = datos.get("fecha_fin") or None

    if not unidad_id or not ruta_id or not fecha_inicio:
        return jsonify({"ok": False, "error": "unidad_id, ruta_id y fecha_inicio son obligatorios"}), 400

    if fecha_fin and fecha_fin < fecha_inicio:
        return jsonify({"ok": False, "error": "fecha_fin no puede ser menor a fecha_inicio"}), 400

    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id FROM asignacion WHERE id = %s", (id,))
        if not cur.fetchone():
            return jsonify({"ok": False, "error": "Asignación no encontrada"}), 404

        cur.execute("SELECT id, estado FROM ruta WHERE id = %s", (ruta_id,))
        ruta = cur.fetchone()
        if not ruta or ruta["estado"] != "Activa":
            return jsonify({"ok": False, "error": "La ruta no existe o está inactiva"}), 400

        cur.execute("SELECT id, estado FROM unidad WHERE id = %s", (unidad_id,))
        unidad = cur.fetchone()
        if not unidad or unidad["estado"] == "Baja":
            return jsonify({"ok": False, "error": "La unidad no existe o está dada de baja"}), 400

        if fecha_fin is None:
            cur.execute(
                "SELECT id FROM asignacion WHERE unidad_id = %s AND fecha_fin IS NULL AND id != %s",
                (unidad_id, id),
            )
            if cur.fetchone():
                return jsonify({"ok": False, "error": "La unidad ya tiene otra asignación vigente activa"}), 409

        cur.execute(
            """
            UPDATE asignacion
            SET unidad_id = %s, ruta_id = %s, fecha_inicio = %s, fecha_fin = %s
            WHERE id = %s
            """,
            (unidad_id, ruta_id, fecha_inicio, fecha_fin, id),
        )
        db.commit()

        return jsonify({"ok": True, "mensaje": "Asignación actualizada correctamente"}), 200
    finally:
        cur.close()


@asignaciones_bp.route("/<int:id>", methods=["DELETE"])
@require_roles("administrador")
def eliminar_asignacion(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    try:
        cur.execute("SELECT id, fecha_fin FROM asignacion WHERE id = %s", (id,))
        asignacion = cur.fetchone()

        if not asignacion:
            return jsonify({"ok": False, "error": "Asignación no encontrada"}), 404

        if asignacion["fecha_fin"] is not None:
            return jsonify({"ok": False, "error": "La asignación ya fue finalizada previamente"}), 400

        cur.execute("UPDATE asignacion SET fecha_fin = CURDATE() WHERE id = %s", (id,))
        db.commit()

        return jsonify({"ok": True, "mensaje": "Asignación finalizada correctamente"}), 200
    finally:
        cur.close()
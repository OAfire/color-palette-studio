import re

from flask import Blueprint, jsonify, render_template, request

from palette_app.database import get_db
from palette_app.randomizer import randomize_palette

api = Blueprint("api", __name__)
HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
MIN_COLORS = 3
MAX_COLORS = 8


def _palette_from_row(row):
    color_rows = get_db().execute(
        """
        SELECT position, hex, is_locked
        FROM palette_colors
        WHERE palette_id = ?
        ORDER BY position
        """,
        (row["id"],),
    ).fetchall()
    return {
        "id": row["id"],
        "name": row["name"],
        "created_at": row["created_at"],
        "colors": [
            {
                "position": color["position"],
                "hex": color["hex"],
                "locked": bool(color["is_locked"]),
            }
            for color in color_rows
        ],
    }


def _validate_colors(value):
    if not isinstance(value, list) or not MIN_COLORS <= len(value) <= MAX_COLORS:
        return None
    if any(not isinstance(color, str) or not HEX_COLOR.fullmatch(color) for color in value):
        return None
    return [color.upper() for color in value]


def _validate_locked(value, count):
    if not isinstance(value, list):
        return None
    if any(type(position) is not int or not 0 <= position < count for position in value):
        return None
    if len(set(value)) != len(value):
        return None
    return set(value)


@api.get("/")
def index():
    return render_template("index.html")


@api.get("/api/palettes")
def list_palettes():
    rows = get_db().execute(
        "SELECT id, name, created_at FROM palettes ORDER BY id DESC"
    ).fetchall()
    return jsonify([_palette_from_row(row) for row in rows])


@api.post("/api/palettes")
def create_palette():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="invalid_json"), 400

    name = payload.get("name")
    colors = _validate_colors(payload.get("colors"))
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 80:
        return jsonify(error="invalid_name"), 422
    if colors is None:
        return jsonify(error="invalid_colors"), 422

    locked = _validate_locked(payload.get("locked", []), len(colors))
    if locked is None:
        return jsonify(error="invalid_locked_positions"), 422

    db = get_db()
    cursor = db.execute("INSERT INTO palettes (name) VALUES (?)", (name.strip(),))
    palette_id = cursor.lastrowid
    db.executemany(
        """
        INSERT INTO palette_colors (palette_id, position, hex, is_locked)
        VALUES (?, ?, ?, ?)
        """,
        [
            (palette_id, position, color, int(position in locked))
            for position, color in enumerate(colors)
        ],
    )
    db.commit()
    row = db.execute(
        "SELECT id, name, created_at FROM palettes WHERE id = ?", (palette_id,)
    ).fetchone()
    return jsonify(_palette_from_row(row)), 201


@api.get("/api/palettes/<int:palette_id>")
def get_palette(palette_id):
    row = get_db().execute(
        "SELECT id, name, created_at FROM palettes WHERE id = ?", (palette_id,)
    ).fetchone()
    if row is None:
        return jsonify(error="palette_not_found"), 404
    return jsonify(_palette_from_row(row))


@api.delete("/api/palettes/<int:palette_id>")
def delete_palette(palette_id):
    db = get_db()
    cursor = db.execute("DELETE FROM palettes WHERE id = ?", (palette_id,))
    db.commit()
    if cursor.rowcount == 0:
        return jsonify(error="palette_not_found"), 404
    return "", 204


@api.post("/api/randomize")
def randomize():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="invalid_json"), 400

    colors = _validate_colors(payload.get("colors"))
    if colors is None:
        return jsonify(error="invalid_colors"), 422
    locked = _validate_locked(payload.get("locked", []), len(colors))
    if locked is None:
        return jsonify(error="invalid_locked_positions"), 422

    lock_flags = [position in locked for position in range(len(colors))]
    result = randomize_palette(colors, lock_flags)
    return jsonify(colors=result)

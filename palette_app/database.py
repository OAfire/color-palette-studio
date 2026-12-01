import sqlite3

import click
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    with app.app_context():
        db = get_db()
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS palettes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 80),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS palette_colors (
                palette_id INTEGER NOT NULL REFERENCES palettes(id) ON DELETE CASCADE,
                position INTEGER NOT NULL CHECK(position BETWEEN 0 AND 7),
                hex TEXT NOT NULL CHECK(length(hex) = 7),
                is_locked INTEGER NOT NULL DEFAULT 0 CHECK(is_locked IN (0, 1)),
                PRIMARY KEY (palette_id, position)
            )
            """
        )
        db.commit()

    @app.cli.command("init-db")
    def init_db_command():
        init_db(app)
        click.echo("Initialized the palette database.")


def seed_demo_data(app):
    examples = [
        ("Тёплый песок", ["#D8A47F", "#E6C79C", "#F2E8CF", "#A7A284", "#6F8F72"]),
        ("Сумеречный сад", ["#25283D", "#3A506B", "#5BC0BE", "#C6D8D3", "#F0F3BD"]),
        ("Ягодный акцент", ["#4A2545", "#7B466A", "#C06C84", "#F67280", "#F8B195"]),
        ("Морской воздух", ["#16425B", "#2F6690", "#3A7CA5", "#D9DCD6", "#81C3D7"]),
    ]
    with app.app_context():
        db = get_db()
        has_palettes = db.execute("SELECT EXISTS(SELECT 1 FROM palettes)").fetchone()[0]
        if has_palettes:
            return
        for name, colors in examples:
            cursor = db.execute("INSERT INTO palettes (name) VALUES (?)", (name,))
            db.executemany(
                """
                INSERT INTO palette_colors (palette_id, position, hex, is_locked)
                VALUES (?, ?, ?, 0)
                """,
                [
                    (cursor.lastrowid, position, color)
                    for position, color in enumerate(colors)
                ],
            )
        db.commit()

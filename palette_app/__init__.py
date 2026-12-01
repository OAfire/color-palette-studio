import os

from flask import Flask

from palette_app.api import api
from palette_app.database import close_db, init_db, seed_demo_data


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=os.environ.get(
            "PALETTE_DATABASE",
            os.path.join(app.instance_path, "palettes.sqlite3"),
        ),
        MAX_CONTENT_LENGTH=16 * 1024,
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    if app.config["DATABASE"] != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(app.config["DATABASE"])), exist_ok=True)
    app.teardown_appcontext(close_db)
    app.register_blueprint(api)
    init_db(app)
    if not app.config["TESTING"]:
        seed_demo_data(app)
    return app

from __future__ import annotations

from pathlib import Path

from flask import Flask

from agri_supply_web.db import close_db, init_app
from agri_supply_web.routes import register_routes


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_mapping(
        DATABASE=str(Path("instance") / "agri_supply.sqlite3"),
        JSON_AS_ASCII=False,
    )

    if test_config:
        app.config.update(test_config)

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    init_app(app)
    app.teardown_appcontext(close_db)
    register_routes(app)
    return app

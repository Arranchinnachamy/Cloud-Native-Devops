import logging

from flask import Flask

from app.config import Config
from app.extensions import db, jwt


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s"
    )

    db.init_app(app)
    jwt.init_app(app)

    from app.models.employee import Employee

    from app.routes.health import health_bp
    from app.routes.employees import employees_bp
    from app.routes.auth import auth_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(auth_bp)

    with app.app_context():
        db.create_all()

    app.logger.info("DevOpsify API application started")

    return app

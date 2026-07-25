from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object("config.Config")

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    migrate.init_app(app, db)

    @app.route("/")
    def home():
        return render_template("home/index.html")
    
    from app.models import User

    from app.auth import auth
    app.register_blueprint(auth)

    from app.dashboard import dashboard
    app.register_blueprint(dashboard)

    from app.projects import projects
    app.register_blueprint(projects)

    from app.deployments import deployments
    app.register_blueprint(deployments)

    from app.docker import docker
    app.register_blueprint(docker)

    from app.reports import reports
    app.register_blueprint(reports)

    from app.monitoring import monitoring
    app.register_blueprint(
        monitoring,
        url_prefix="/monitoring"
    )
    from app.settings import settings
    app.register_blueprint(
        settings,
        url_prefix="/settings"
    )

    from app.cloud import cloud
    app.register_blueprint(cloud)
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    return app
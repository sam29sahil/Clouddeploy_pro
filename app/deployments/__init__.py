from flask import Blueprint

deployments = Blueprint(
    "deployments",
    __name__,
    url_prefix="/deployments"
)

from app.deployments import routes
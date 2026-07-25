from flask import Blueprint

monitoring = Blueprint(
    "monitoring",
    __name__,
    template_folder="templates"
)

from app.monitoring import routes
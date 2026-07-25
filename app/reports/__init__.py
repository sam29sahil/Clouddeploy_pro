from flask import Blueprint

reports = Blueprint(
    "reports",
    __name__,
    url_prefix="/reports",
    template_folder="../templates/reports"
)

from app.reports import routes
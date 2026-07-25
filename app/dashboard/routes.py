from flask import render_template
from flask_login import login_required, current_user

from app.dashboard import dashboard
from app.models import Project, Deployment
from app.services.system_monitor import get_system_stats
from app.services.docker_service import (
    get_container_count,
    get_running_container_count
)


@dashboard.route("/")
@login_required
def index():

    stats = get_system_stats()

    project_count = Project.query.filter_by(
        user_id=current_user.id
    ).count()

    deployment_count = Deployment.query.filter_by(
        user_id=current_user.id
    ).count()

    docker_total = get_container_count()

    docker_running = get_running_container_count()

    docker_stopped = docker_total - docker_running


    return render_template(
        "dashboard/dashboard.html",

        project_count=project_count,

        deployment_count=deployment_count,

        docker_total=docker_total,

        docker_running=docker_running,

        docker_stopped=docker_stopped,

        stats=stats,

)
    
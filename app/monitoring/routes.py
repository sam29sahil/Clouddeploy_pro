import platform
from datetime import datetime

from flask import render_template
from flask_login import login_required

from app.monitoring import monitoring

from app.services.system_monitor import get_system_stats

from app.services.docker_service import (
    get_all_containers,
    get_container_count,
    get_running_container_count,
)


@monitoring.route("/")
@login_required
def index():

    stats = get_system_stats()

    containers = get_all_containers()

    docker_total = get_container_count()

    docker_running = get_running_container_count()

    docker_stopped = docker_total - docker_running

    system = {

        "os": platform.system(),

        "hostname": platform.node(),

        "processor": platform.processor(),

        "architecture": platform.machine(),

        "python": platform.python_version(),

        "time": datetime.now().strftime("%d %B %Y %I:%M:%S %p"),

    }

    return render_template(

        "monitoring/index.html",

        stats=stats,

        system=system,

        containers=containers,

        docker_total=docker_total,

        docker_running=docker_running,

        docker_stopped=docker_stopped,

    )
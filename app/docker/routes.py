from re import search

from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required

from app.docker import docker
from app.services.docker_service import (
    get_all_containers,
    get_container_info,
    get_container_logs,
    stop_container,
    start_container,
    restart_container,
    get_container_logs,
    inspect_container
)


@docker.route("/")
@login_required
def index():

    search = request.args.get("search", "").lower().strip()

    containers = [
        get_container_info(c)
        for c in get_all_containers()
    ]

    if search:

        containers = [

            c for c in containers

            if (
                search in c["name"].lower()
                or
                search in c["image"].lower()
            )

        ]

    return render_template(
        "docker/index.html",
        containers=containers,
        search=search
    )

@docker.route("/stop/<container_id>")
@login_required
def stop(container_id):

    try:
        stop_container(container_id)
        flash("Container stopped successfully.", "success")
    except Exception as e:
        flash(str(e), "danger")

    return redirect(url_for("docker.index"))


@docker.route("/start/<container_id>")
@login_required
def start(container_id):

    try:
        start_container(container_id)
        flash("Container started successfully.", "success")
    except Exception as e:
        flash(str(e), "danger")

    return redirect(url_for("docker.index"))


@docker.route("/restart/<container_id>")
@login_required
def restart(container_id):

    try:
        restart_container(container_id)
        flash("Container restarted successfully.", "success")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(url_for("docker.index"))    
    
@docker.route("/logs/<container_id>")
@login_required
def logs(container_id):

    try:

        logs = get_container_logs(container_id)

        return render_template(
            "docker/logs.html",
            logs=logs,
            container_id=container_id
        )

    except Exception as e:

        flash(str(e), "danger")

    return redirect(url_for("docker.index"))    
@docker.route("/details/<container_id>")
@login_required
def details(container_id):

    try:

        container = inspect_container(container_id)

        return render_template(

            "docker/details.html",

            container=container

        )

    except Exception as e:

        flash(str(e), "danger")

        return redirect(url_for("docker.index"))
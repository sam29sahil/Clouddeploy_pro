from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app import db
from app.models import Deployment, Project
from app.deployments import deployments


# ==========================
# Deployment History
# ==========================

@deployments.route("/")
@login_required
def index():

    search = request.args.get("search", "").strip()

    query = (
        Deployment.query
        .filter_by(user_id=current_user.id)
    )

    if search:

        query = query.join(Project).filter(
            Project.name.ilike(f"%{search}%")
        )

    page = request.args.get("page", 1, type=int)

    deployment_list = (
        query
        .order_by(Deployment.created_at.desc())
        .paginate(
            page=page,
            per_page=4,
            error_out=False
        )
    )

    return render_template(
        "deployments/index.html",
        deployments=deployment_list,
        search=search
    )

# ==========================
# Create Deployment
# ==========================

@deployments.route("/deploy/<int:project_id>")
@login_required
def deploy_project(project_id):

    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("projects.index"))

    deployment = Deployment(
        project_id=project.id,
        user_id=current_user.id,
        environment="Development",
        status="Pending",
        progress=0
    )

    db.session.add(deployment)
    db.session.commit()

    flash("Deployment created successfully!", "success")

    return redirect(url_for("deployments.index"))


# ==========================
# Start Deployment
# ==========================

@deployments.route("/start/<int:id>")
@login_required
def start_deployment(id):

    deployment = Deployment.query.get_or_404(id)

    if deployment.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("deployments.index"))

    deployment.status = "Running"
    deployment.progress = 50

    db.session.commit()

    flash("Deployment started.", "success")

    return redirect(url_for("deployments.index"))


# ==========================
# Complete Deployment
# ==========================

@deployments.route("/complete/<int:id>")
@login_required
def complete_deployment(id):

    deployment = Deployment.query.get_or_404(id)

    if deployment.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("deployments.index"))

    deployment.status = "Success"
    deployment.progress = 100

    db.session.commit()

    flash("Deployment completed successfully!", "success")

    return redirect(url_for("deployments.index"))
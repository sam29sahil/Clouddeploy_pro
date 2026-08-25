from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app import db
from app.models import Deployment, Project
from app.deployments import deployments
from app.services.deployment_service import DeploymentService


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
# Start Real Deployment
# ==========================

@deployments.route("/start/<int:id>")
@login_required
def start_deployment(id):

    deployment = Deployment.query.get_or_404(id)

    # Security: deployment must belong to logged-in user
    if deployment.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("deployments.index"))

    # Prevent duplicate deployment execution
    if deployment.status == "Running":
        flash("Deployment is already running.", "warning")
        return redirect(url_for("deployments.index"))

    # Make sure project exists
    project = Project.query.get_or_404(
        deployment.project_id
    )

    # Make sure project belongs to user
    if project.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("deployments.index"))

    # Check repository configuration
    if not project.repository_url:
        deployment.status = "Failed"
        deployment.progress = 0
        deployment.logs = (
            deployment.logs or ""
        ) + "\nDeployment failed: repository URL is missing."

        db.session.commit()

        flash(
            "Deployment failed: repository URL is missing.",
            "danger"
        )

        return redirect(url_for("deployments.index"))

    # ==========================
    # REAL DOCKER DEPLOYMENT
    # ==========================

    service = DeploymentService(deployment)

    success = service.deploy()

    if success:
        flash(
            "Deployment completed successfully!",
            "success"
        )
    else:
        flash(
            "Deployment failed. Check deployment logs.",
            "danger"
        )

    return redirect(
        url_for("deployments.index")
    )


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

    flash(
        "Deployment completed successfully!",
        "success"
    )

    return redirect(url_for("deployments.index"))
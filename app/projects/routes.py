from flask import (
    render_template,
      redirect, url_for, 
      flash , 
      request
)      
from flask_login import login_required, current_user

from app import db
from app.models import Project
from app.projects import projects
from app.projects.forms import ProjectForm


# ==========================
# Show All Projects
# ==========================

@projects.route("/")
@login_required
def index():

    search = request.args.get("search", "").strip()

    query = (
        Project.query
        .filter_by(user_id=current_user.id)
    )

    if search:

        query = query.filter(
            Project.name.ilike(f"%{search}%")
        )

    page = request.args.get("page", 1, type=int)

    project_list = (
        query
        .order_by(Project.created_at.desc())
        .paginate(
            page=page,
            per_page=4,
            error_out=False
        )
    )

    return render_template(
        "projects/index.html",
        projects=project_list,
        search=search
    )

# ==========================
# Create New Project
# ==========================

@projects.route("/new", methods=["GET", "POST"])
@login_required
def new_project():

    form = ProjectForm()

    if form.validate_on_submit():

        project = Project(
            name=form.name.data,
            description=form.description.data,
            user_id=current_user.id
        )

        db.session.add(project)
        db.session.commit()

        flash("Project created successfully!", "success")

        return redirect(url_for("projects.index"))

    return render_template(
        "projects/new.html",
        form=form
    )


# ==========================
# Edit Project
# ==========================

@projects.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_project(id):

    project = Project.query.get_or_404(id)

    if project.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("projects.index"))

    form = ProjectForm(obj=project)

    if form.validate_on_submit():

        project.name = form.name.data
        project.description = form.description.data

        db.session.commit()

        flash("Project updated successfully!", "success")

        return redirect(url_for("projects.index"))

    return render_template(
        "projects/new.html",
        form=form
    )


# ==========================
# Delete Project
# ==========================

@projects.route("/delete/<int:id>")
@login_required
def delete_project(id):

    project = Project.query.get_or_404(id)

    if project.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("projects.index"))

    db.session.delete(project)
    db.session.commit()

    flash("Project deleted successfully!", "success")

    return redirect(url_for("projects.index"))
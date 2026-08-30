from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db


# ============================================================
# USER
# ============================================================

class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # --------------------------------------------------------
    # User → Projects
    # --------------------------------------------------------

    projects = db.relationship(
        "Project",
        backref="owner",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # --------------------------------------------------------
    # User → Deployments
    # --------------------------------------------------------

    deployments = db.relationship(
        "Deployment",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # --------------------------------------------------------
    # Authentication helpers
    # --------------------------------------------------------

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(
            self.password_hash,
            password
        )


# ============================================================
# PROJECT
# ============================================================

class Project(db.Model):

    __tablename__ = "projects"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(120),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    repository_url = db.Column(
        db.String(500),
        nullable=True
    )

    branch = db.Column(
        db.String(120),
        default="main",
        nullable=False
    )

    dockerfile_path = db.Column(
        db.String(255),
        default="Dockerfile",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # --------------------------------------------------------
    # Project → Deployments
    #
    # backref="project" automatically provides:
    #
    # deployment.project
    #
    # DO NOT define Deployment.project separately.
    # --------------------------------------------------------

    deployments = db.relationship(
        "Deployment",
        backref="project",
        lazy=True,
        cascade="all, delete-orphan"
    )


# ============================================================
# DEPLOYMENT
# ============================================================

class Deployment(db.Model):

    __tablename__ = "deployments"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    environment = db.Column(
        db.String(50),
        default="Development"
    )

    status = db.Column(
        db.String(50),
        default="Pending"
    )

    progress = db.Column(
        db.Integer,
        default=0
    )

    logs = db.Column(
        db.Text,
        nullable=True
    )

    image_name = db.Column(
        db.String(255),
        nullable=True
    )

    container_id = db.Column(
        db.String(255),
        nullable=True
    )

    container_name = db.Column(
        db.String(255),
        nullable=True
    )

    started_at = db.Column(
        db.DateTime,
        nullable=True
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
from datetime import datetime

from app import db


class Project(db.Model):

    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(120),
        nullable=False
    )

    description = db.Column(
        db.Text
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

    deployments = db.relationship(
        "Deployment",
        backref="project",
        lazy=True,
        cascade="all, delete-orphan"
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
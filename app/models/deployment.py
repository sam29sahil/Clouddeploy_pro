from datetime import datetime

from app import db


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
    
    project = db.relationship(
        "Project",
        backref="deployments",
        lazy=True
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
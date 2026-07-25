from datetime import datetime

from app import db


class Deployment(db.Model):

    __tablename__ = "deployments"

    id = db.Column(db.Integer, primary_key=True)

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

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
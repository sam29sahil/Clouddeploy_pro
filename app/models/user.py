from datetime import datetime

from flask_login import UserMixin

from app import db


class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    last_login = db.Column(
        db.DateTime
    )

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    # ==========================
    # Notification Preferences
    # ==========================

    email_notifications = db.Column(
        db.Boolean,
        default=True
    )

    deployment_alerts = db.Column(
        db.Boolean,
        default=True
    )

    docker_alerts = db.Column(
        db.Boolean,
        default=False
    )

    # ==========================
    # Relationships
    # ==========================

    projects = db.relationship(
        "Project",
        backref="owner",
        lazy=True,
        cascade="all, delete-orphan"
    )

    deployments = db.relationship(
        "Deployment",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User {self.email}>"
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    BooleanField,
    SelectField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    EqualTo
)


class ProfileForm(FlaskForm):

    name = StringField(
        "Full Name",
        validators=[
            DataRequired(),
            Length(min=2, max=100)
        ]
    )

    email = StringField(
        "Email",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    submit = SubmitField("Save Changes")


class PasswordForm(FlaskForm):

    current_password = PasswordField(
        "Current Password",
        validators=[DataRequired()]
    )

    new_password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(min=6)
        ]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo(
                "new_password",
                message="Passwords must match."
            )
        ]
    )

    password_submit = SubmitField(
        "Update Password"
    )

class NotificationForm(FlaskForm):

    email_notifications = BooleanField(
        "Email Notifications"
    )

    deployment_alerts = BooleanField(
        "Deployment Alerts"
    )

    docker_alerts = BooleanField(
        "Docker Alerts"
    )

    notification_submit = SubmitField(
        "Save Preferences"
    )

class DeleteAccountForm(FlaskForm):

    delete_submit = SubmitField(
        "Delete My Account"
    )
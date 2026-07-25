from app.models import User
from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user,logout_user
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app import db
from app.settings import settings
from app.settings.forms import (
    ProfileForm,
    PasswordForm,
    NotificationForm,
    DeleteAccountForm
)


@settings.route("/", methods=["GET", "POST"])
@login_required
def index():

    print(request.form)

    profile_form = ProfileForm()
    password_form = PasswordForm()
    notification_form = NotificationForm()
    delete_form = DeleteAccountForm()

    print("Delete form created:", delete_form)
    # -----------------------------
    # Update Profile
    # -----------------------------
    if (
        profile_form.submit.data and
        profile_form.validate_on_submit()
    ):

        current_user.name = profile_form.name.data
        current_user.email = profile_form.email.data

        db.session.commit()

        flash(
            "Profile updated successfully.",
            "success"
        )

        return redirect(url_for("settings.index"))

    # -----------------------------
    # Change Password
    # -----------------------------
    if (
        password_form.password_submit.data and
        password_form.validate_on_submit()
    ):

        if not check_password_hash(
            current_user.password,
            password_form.current_password.data
        ):

            flash(
                "Current password is incorrect.",
                "danger"
            )

            return redirect(url_for("settings.index"))

        current_user.password = generate_password_hash(
            password_form.new_password.data
        )

        db.session.commit()

        flash(
            "Password updated successfully.",
            "success"
        )

        return redirect(url_for("settings.index"))
         
    # -----------------------------
    # Delete Account
    # -----------------------------
    if request.method == "POST":
        print(request.form) 

    if (
        delete_form.delete_submit.data and
        delete_form.validate_on_submit()
    ):

        user = User.query.get(current_user.id)

        if user is None:
            flash("User not found.", "danger")
            return redirect(url_for("settings.index"))

        db.session.delete(user)
        db.session.commit()

        logout_user()

        flash(
            "Your account has been deleted successfully.",
            "success"
        )

        return redirect(url_for("auth.register"))    
    
    # -----------------------------
    # Notification Preferences
    # -----------------------------

    if (
        notification_form.notification_submit.data and
        notification_form.validate_on_submit()
    ):

        current_user.email_notifications = (
            notification_form.email_notifications.data
        )

        current_user.deployment_alerts = (
            notification_form.deployment_alerts.data
        )

        current_user.docker_alerts = (
            notification_form.docker_alerts.data
        )

        db.session.commit()

        flash(
            "Notification preferences updated.",
            "success"
        )

        return redirect(url_for("settings.index"))    
    

    # -----------------------------
    # Load Profile Data
    # -----------------------------
    if request.method == "GET":

        profile_form.name.data = current_user.name
        profile_form.email.data = current_user.email

        notification_form.email_notifications.data = (
            current_user.email_notifications
        )

        notification_form.deployment_alerts.data = (
            current_user.deployment_alerts
        )

        notification_form.docker_alerts.data = (
            current_user.docker_alerts
        )


    return render_template(
        "settings/index.html",
        profile_form=profile_form,
        password_form=password_form,
        notification_form=notification_form,
        delete_form=delete_form
    )
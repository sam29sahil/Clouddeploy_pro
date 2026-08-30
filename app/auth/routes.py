from flask import render_template, redirect, url_for, flash

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from flask_login import login_user, logout_user, login_required

from datetime import datetime

from app import db
from app.auth import auth
from app.auth.forms import RegisterForm, LoginForm
from app.models import User


@auth.route("/register", methods=["GET", "POST"])
def register():

    form = RegisterForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_user:

            flash(
                "Email already exists.",
                "danger"
            )

            return redirect(
                url_for("auth.register")
            )

        hashed_password = generate_password_hash(
            form.password.data
        )

        user = User(
            name=form.name.data,
            email=form.email.data,
            password_hash=hashed_password
        )

        db.session.add(user)
        db.session.commit()

        flash(
            "Account created successfully!",
            "success"
        )

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "auth/register.html",
        form=form
    )


@auth.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        # Make sure the user exists and has a password hash.
        if user and user.password_hash:

            if check_password_hash(
                user.password_hash,
                form.password.data
            ):

                user.last_login = datetime.utcnow()

                db.session.commit()

                login_user(user)

                flash(
                    "Welcome back!",
                    "success"
                )

                return redirect(
                    url_for("dashboard.index")
                )

        flash(
            "Invalid email or password.",
            "danger"
        )

    return render_template(
        "auth/login.html",
        form=form
    )


@auth.route("/logout")
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )
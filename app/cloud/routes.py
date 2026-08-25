from flask import render_template, redirect, url_for, flash
from flask_login import login_required

from app.cloud import cloud
from app.services.cloud_service import (
    get_subscription,
    get_resource_groups,
    get_virtual_machines,
    get_public_ips,
    get_vm_status
)
from flask import flash, redirect, url_for

from app.services.cloud_service import (
    start_vm,
    stop_vm,
    restart_vm
)


@cloud.route("/")
@login_required
def index():

    providers = [

        {
            "name": "Microsoft Azure",
            "status": "Connected",
            "description": "Manage Azure Virtual Machines, Storage, Monitoring and Security.",
            "available": True
        },

        {
            "name": "Amazon Web Services",
            "status": "Coming Soon",
            "description": "Future Integration",
            "available": False
        },

        {
            "name": "Google Cloud Platform",
            "status": "Coming Soon",
            "description": "Future Integration",
            "available": False
        },

        {
            "name": "DigitalOcean",
            "status": "Coming Soon",
            "description": "Future Integration",
            "available": False
        }

    ]

    return render_template(
        "cloud/index.html",
        providers=providers
    )


from azure.identity import CredentialUnavailableError

@cloud.route("/azure")
@login_required
def azure_dashboard():

    try:

        subscription = get_subscription()
        resource_groups = get_resource_groups()
        virtual_machines = get_virtual_machines()
        public_ips = get_public_ips()
        vm_status = get_vm_status()

    except Exception:

        flash(
            "Azure services are unavailable in the hosted demo. Use the local application for Azure management.",
            "warning"
        )

        subscription = "Unavailable"
        resource_groups = []
        virtual_machines = []
        public_ips = []
        vm_status = "Unavailable"

    return render_template(
        "cloud/azure.html",
        subscription=subscription,
        resource_groups=resource_groups,
        virtual_machines=virtual_machines,
        public_ips=public_ips,
        vm_status=vm_status,
    )

@cloud.route("/azure/start")
@login_required
def azure_start():

    try:
        start_vm()

        flash(
            "Azure Virtual Machine started successfully.",
            "success"
        )

    except Exception as e:

        flash(
            f"Failed to start VM: {e}",
            "danger"
        )

    return redirect(url_for("cloud.azure_dashboard"))

@cloud.route("/azure/stop")
@login_required
def azure_stop():

    try:
        stop_vm()

        flash(
            "Azure Virtual Machine stopped successfully.",
            "success"
        )

    except Exception as e:

        flash(
            f"Failed to stop VM: {e}",
            "danger"
        )

    return redirect(url_for("cloud.azure_dashboard"))

@cloud.route("/azure/restart")
@login_required
def azure_restart():

    try:
        restart_vm()

        flash(
            "Azure Virtual Machine restarted successfully.",
            "success"
        )

    except Exception as e:

        flash(
            f"Failed to restart VM: {e}",
            "danger"
        )

    return redirect(url_for("cloud.azure_dashboard"))
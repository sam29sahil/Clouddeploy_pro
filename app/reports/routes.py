import csv
import io
from flask import Response
from flask import render_template, send_file
from flask_login import login_required, current_user

from app.reports import reports
from app.services.report_service import generate_enterprise_report


@reports.route("/")
@login_required
def index():

    return render_template("reports/index.html")


@reports.route("/pdf")
@login_required
def download_pdf():

    pdf = generate_enterprise_report(current_user)

    return send_file(
        pdf,
        download_name="CloudDeploy_Enterprise_Report.pdf",
        as_attachment=True,
        mimetype="application/pdf"
    )

@reports.route("/csv")
@login_required
def export_csv():

    from app.models import Deployment

    deployments = (
        Deployment.query
        .filter_by(user_id=current_user.id)
        .order_by(Deployment.created_at.desc())
        .all()
    )

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Project",
        "Environment",
        "Status",
        "Progress",
        "Created Date"
    ])

    for deployment in deployments:

        writer.writerow([

            deployment.project.name
            if deployment.project else "N/A",

            deployment.environment,

            deployment.status,

            deployment.progress,

            deployment.created_at.strftime("%d-%m-%Y %H:%M")

        ])

    output.seek(0)

    return Response(

        output.getvalue(),

        mimetype="text/csv",

        headers={
            "Content-Disposition":
            "attachment; filename=CloudDeploy_Deployments.csv"
        }

    )

@reports.route("/docker")
@login_required
def docker_report():

    from app.services.report_service import generate_docker_report

    pdf = generate_docker_report()

    return send_file(
        pdf,
        download_name="CloudDeploy_Docker_Report.pdf",
        as_attachment=True,
        mimetype="application/pdf",
    )

@reports.route("/system")
@login_required
def system_report():

    from app.services.report_service import generate_system_report

    pdf = generate_system_report()

    return send_file(
        pdf,
        download_name="CloudDeploy_System_Report.pdf",
        as_attachment=True,
        mimetype="application/pdf",
    )
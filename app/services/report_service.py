import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from app.models import Project, Deployment
from app.services.system_monitor import get_system_stats
from app.services.docker_service import (
    get_all_containers,
    get_container_count,
    get_running_container_count,
)


def generate_enterprise_report(user):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=30,
        rightMargin=30,
        topMargin=40,
        bottomMargin=35,
    )

    styles = getSampleStyleSheet()

    title_style = styles["Heading1"]
    title_style.alignment = TA_CENTER

    heading_style = styles["Heading2"]

    normal_style = styles["BodyText"]

    story = []

    # ==================================================
    # COVER
    # ==================================================

    story.append(
       Paragraph(
            "<font size='28' color='#2563EB'><b>☁ CloudDeploy Pro</b></font>",
            title_style,
        )
    )

    story.append(
        Paragraph(
            "<font size='18'><b>Enterprise Deployment Report</b></font>",
            heading_style,
        )
   )

    story.append(Spacer(1, 0.15 * inch))

    story.append(
        Paragraph(
            "<font color='#64748B'>Professional DevOps Deployment & Infrastructure Report</font>",
            normal_style,
        )
   )

    story.append(Spacer(1, 0.35 * inch))

    story.append(Spacer(1, 0.30 * inch))

    story.append(
        Paragraph(
            f"<b>Report Owner:</b> {user.name}",
            normal_style,
        )
    )

    story.append(
        Paragraph(
        f"<b>Generated:</b> {datetime.now().strftime('%d %B %Y  %I:%M %p')}",
            normal_style,
        )
    )

    story.append(
        Paragraph(
            "<b>Application:</b> CloudDeploy Pro Enterprise",
            normal_style,
        )
    )

    story.append(
        Paragraph(
            "<b>Version:</b> 2.0",
            normal_style,
        )
    )

    story.append(Spacer(1, 0.30 * inch))

    story.append(Spacer(1, 0.40 * inch))

    # ==================================================
    # DATA
    # ==================================================

    project_count = Project.query.filter_by(
        user_id=user.id
    ).count()

    deployment_count = Deployment.query.filter_by(
        user_id=user.id
    ).count()

    deployment_rows = (
        Deployment.query
        .filter_by(user_id=user.id)
        .order_by(Deployment.created_at.desc())
        .all()
    )

    containers = get_all_containers()

    container_count = get_container_count()

    running_count = get_running_container_count()

    stats = get_system_stats()

    # ==================================================
    # EXECUTIVE SUMMARY
    # ==================================================

    story.append(
        Paragraph(
            "Executive Summary",
            heading_style,
        )
    )

    summary_data = [

        ["Metric", "Value"],

        ["Projects", project_count],

        ["Deployments", deployment_count],

        ["Containers", container_count],

        ["Running", running_count],

        ["CPU Usage", f"{stats['cpu']} %"],

        ["Memory Usage", f"{stats['memory']} %"],

        ["Disk Usage", f"{stats['disk']} %"],

    ]
    
    card_data = [

        [
            Paragraph(
                f"<b><font size='18' color='#2563EB'>{project_count}</font></b><br/>Projects",
                normal_style,
            ),

            Paragraph(
                f"<b><font size='18' color='#16A34A'>{deployment_count}</font></b><br/>Deployments",
                normal_style,
            ),
        ],

        [
            Paragraph(
                f"<b><font size='18' color='#0EA5E9'>{container_count}</font></b><br/>Containers",
                normal_style,
            ),

            Paragraph(
                f"<b><font size='18' color='#F97316'>{running_count}</font></b><br/>Running",
                normal_style,
            ),
        ]

    ]

    cards = Table(
        card_data,
        colWidths=[220,220],
        rowHeights=[70,70]
    )

    cards.setStyle(TableStyle([

        ("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#F8FAFC")),

        ("BOX",(0,0),(-1,-1),1,colors.HexColor("#CBD5E1")),

        ("GRID",(0,0),(-1,-1),1,colors.white),

        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),

        ("ALIGN",(0,0),(-1,-1),"CENTER"),

    ]))

    story.append(cards)

    story.append(Spacer(1,0.35*inch))
    # ==================================================
    # SYSTEM HEALTH
    # ==================================================

    story.append(
        Paragraph(
            "System Health",
            heading_style,
        )
    )

    health_data = [

        ["Metric", "Current"],

        ["CPU Usage", f"{stats['cpu']} %"],

        ["Memory Usage", f"{stats['memory']} %"],

        ["Disk Usage", f"{stats['disk']} %"],

        ["Network Sent", str(stats.get("network_sent", "N/A"))],

        ["Network Received", str(stats.get("network_recv", "N/A"))],

    ]

    health_table = Table(
        health_data,
        colWidths=[220, 220]
    )

    health_table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),

        ("BACKGROUND", (0, 1), (-1, -1), colors.white),

        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),

    ]))

    story.append(health_table)

    story.append(Spacer(1, 0.40 * inch))

    # ==================================================
    # DEPLOYMENT HISTORY
    # ==================================================

    story.append(
        Paragraph(
            "Deployment History",
            heading_style,
        )
    )

    deployment_data = [

        ["Project", "Environment", "Status", "Progress", "Created"]

    ]

    for deployment in deployment_rows:

        deployment_data.append([

            deployment.project.name
            if deployment.project
            else "N/A",

            deployment.environment,

            Paragraph(

                f"""

                <font color="{

                    '#16A34A' if deployment.status.lower()=='success'

                    else '#DC2626' if deployment.status.lower()=='failed'

                    else '#F59E0B'

                }">

                <b>{deployment.status}</b>

                </font>

                """,

                normal_style

            ),

            f"{deployment.progress}%",

            deployment.created_at.strftime("%d %b %Y"),

        ])

    if len(deployment_data) == 1:

        deployment_data.append([
            "-",
            "-",
            "No Deployments",
            "-",
            "-"
        ])

    deployment_table = Table(
        deployment_data,
        colWidths=[120, 90, 80, 70, 110]
    )

    deployment_table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),

        ("ROWBACKGROUNDS",
         (0, 1),
         (-1, -1),
         [colors.white, colors.HexColor("#F8FAFC")]
        ),

        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),

    ]))

    story.append(deployment_table)

    story.append(Spacer(1, 0.45 * inch))

        # ==================================================
    # DOCKER CONTAINERS
    # ==================================================

    story.append(
        Paragraph(
            "Docker Containers",
            heading_style,
        )
    )

    docker_data = [

        ["Container", "Image", "Status"]

    ]

    for container in containers:

        try:
            image = (
                container.image.tags[0]
                if container.image.tags
                else "Unknown"
            )
        except Exception:
            image = "Unknown"

        docker_data.append([

            container.name,

            image,

            Paragraph(

                f"""

                <font color="{

                    '#16A34A'

                    if 'running' in container.status.lower()

                    else '#DC2626'

                }">

                <b>{container.status.title()}</b>

                </font>

                """,

                normal_style

            ),        

        ])

    if len(docker_data) == 1:

        docker_data.append([
            "-",
            "No Containers",
            "-"
        ])

    docker_table = Table(
        docker_data,
        colWidths=[170, 190, 90]
    )

    docker_table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0EA5E9")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),

        ("ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [colors.white, colors.HexColor("#F8FAFC")]
        ),

        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),

    ]))

    story.append(docker_table)

    story.append(Spacer(1, 0.40 * inch))

    # ==================================================
    # FOOTER
    # ==================================================

    footer = Table(

        [[

            Paragraph(

                "<b>CloudDeploy Pro Enterprise Edition</b>",

                normal_style

            ),

            Paragraph(

                datetime.now().strftime("%d %B %Y"),

                normal_style

            )

        ]],

        colWidths=[300,140]

    )

    footer.setStyle(TableStyle([

        ("LINEABOVE",(0,0),(-1,0),1,colors.HexColor("#CBD5E1")),

        ("TOPPADDING",(0,0),(-1,0),12),

    ]))

    story.append(footer)    

    # ==================================================
    # BUILD PDF
    # ==================================================

    doc.build(story)
 
    buffer.seek(0) 

    return buffer

def generate_docker_report():

    import io

    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "<font color='#2563EB'><b>CloudDeploy Pro</b></font>",
            styles["Heading1"],
        )
    )

    story.append(
        Paragraph(
            "Docker Infrastructure Report",
            styles["Heading2"],
        )
    )

    story.append(Spacer(1, 20))

    # Get Docker Data
    containers = get_all_containers()

    data = [
        ["Container", "Image", "Status"]
    ]

    for container in containers:

        image = (
            container.image.tags[0]
            if container.image.tags
            else "Unknown"
        )

        data.append([
            container.name,
            image,
            container.status.title()
        ])

    # Create Table
    table = Table(data)

    table.setStyle(TableStyle([

        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#2563EB")),

        ("TEXTCOLOR",(0,0),(-1,0),colors.white),

        ("GRID",(0,0),(-1,-1),0.5,colors.grey),

        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

        ("BOTTOMPADDING",(0,0),(-1,0),10),

    ]))

    story.append(table)

    doc.build(story)

    buffer.seek(0)

    return buffer

def generate_system_report():

    import io
    import platform
    import sys
    from datetime import datetime

    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "<font color='#2563EB'><b>CloudDeploy Pro</b></font>",
            styles["Heading1"],
        )
    )

    story.append(
        Paragraph(
            "System Health Report",
            styles["Heading2"],
        )
    )

    story.append(Spacer(1, 20))

    stats = get_system_stats()

    data = [

        ["Property", "Value"],

        ["Operating System", platform.system()],

        ["OS Version", platform.release()],

        ["Python", sys.version.split()[0]],

        ["CPU Usage", f"{stats['cpu']} %"],

        ["Memory Usage", f"{stats['memory']} %"],

        ["Disk Usage", f"{stats['disk']} %"],

        ["Network Sent", str(stats.get("network_sent", "N/A"))],

        ["Network Received", str(stats.get("network_recv", "N/A"))],

        ["Docker Containers", str(get_container_count())],

        ["Running Containers", str(get_running_container_count())],

        ["Generated", datetime.now().strftime("%d %B %Y %H:%M")],

    ]

    table = Table(data, colWidths=[180, 260])

    table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2563EB")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),

        ("ROWBACKGROUNDS",
         (0,1),
         (-1,-1),
         [colors.white, colors.HexColor("#F8FAFC")]
        ),

        ("BOTTOMPADDING", (0,0), (-1,0), 10),

    ]))

    story.append(table)

    doc.build(story)

    buffer.seek(0)

    return buffer
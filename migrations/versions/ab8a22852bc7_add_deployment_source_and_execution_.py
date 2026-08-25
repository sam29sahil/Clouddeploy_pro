"""Add deployment source and execution fields

Revision ID: ab8a22852bc7
Revises: 213a5ed7ef9c
"""

from alembic import op
import sqlalchemy as sa


revision = "ab8a22852bc7"
down_revision = "213a5ed7ef9c"
branch_labels = None
depends_on = None


def upgrade():

    # repository_url and created_at already exist
    # from the partially applied migration.

    with op.batch_alter_table("projects", schema=None) as batch_op:

        batch_op.add_column(
            sa.Column(
                "branch",
                sa.String(length=120),
                nullable=False,
                server_default="main"
            )
        )

        batch_op.add_column(
            sa.Column(
                "dockerfile_path",
                sa.String(length=255),
                nullable=False,
                server_default="Dockerfile"
            )
        )


def downgrade():

    with op.batch_alter_table("projects", schema=None) as batch_op:

        batch_op.drop_column("dockerfile_path")
        batch_op.drop_column("branch")
"""Add password hash to users

Revision ID: e55dd7da446f
Revises: ab8a22852bc7
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "e55dd7da446f"
down_revision = "ab8a22852bc7"
branch_labels = None
depends_on = None


def upgrade():
    # SQLite cannot safely add a required column to an existing table
    # without providing values for existing rows.
    #
    # Therefore:
    # 1. Add password_hash as nullable temporarily.
    # 2. Copy existing password values into password_hash.
    # 3. Make password_hash NOT NULL.
    # 4. Remove the old password column.

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "password_hash",
                sa.String(length=255),
                nullable=True
            )
        )

    # Copy existing password hashes into the new column.
    connection = op.get_bind()

    connection.execute(
        sa.text(
            """
            UPDATE users
            SET password_hash = password
            WHERE password IS NOT NULL
            """
        )
    )

    # Make the new column required and remove the old column.
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.alter_column(
            "password_hash",
            existing_type=sa.String(length=255),
            nullable=False
        )

        batch_op.drop_column("password")


def downgrade():
    # Restore the old password column.
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "password",
                sa.String(length=255),
                nullable=True
            )
        )

    connection = op.get_bind()

    connection.execute(
        sa.text(
            """
            UPDATE users
            SET password = password_hash
            WHERE password_hash IS NOT NULL
            """
        )
    )

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.alter_column(
            "password",
            existing_type=sa.String(length=255),
            nullable=False
        )

        batch_op.drop_column("password_hash")
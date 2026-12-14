from alembic import op

from backend.database.goals import schema

revision = "0005"
down_revision = "0004"


def upgrade() -> None:
    schema.create_all(op.get_bind(), checkfirst=False)


def downgrade() -> None:
    raise RuntimeError("Backup required to remove plans")

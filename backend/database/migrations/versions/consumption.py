from alembic import op

from backend.database.consumption import schema

revision = "0004"
down_revision = "0003"


def upgrade() -> None:
    schema.create_all(op.get_bind(), checkfirst=False)


def downgrade() -> None:
    raise RuntimeError("Backup required to remove feedback")

from alembic import op

from backend.database.classification import schema

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    schema.create_all(op.get_bind(), checkfirst=False)


def downgrade() -> None:
    raise RuntimeError("Backup required before changing owner classifications")

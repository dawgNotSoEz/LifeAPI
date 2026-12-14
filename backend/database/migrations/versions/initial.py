from alembic import op

from backend.database.schema_v1 import schema

revision = "0001"
down_revision = None


def upgrade() -> None:
    schema.create_all(op.get_bind(), checkfirst=False)


def downgrade() -> None:
    raise RuntimeError("Restore an approved backup to reverse initial schema creation")

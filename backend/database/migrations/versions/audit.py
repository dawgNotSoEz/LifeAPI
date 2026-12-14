from alembic import op

from backend.database.audit import audit

revision = "0006"
down_revision = "0005"


def upgrade() -> None:
    audit.create(op.get_bind())


def downgrade() -> None:
    raise RuntimeError("Review and preserve audit records first")

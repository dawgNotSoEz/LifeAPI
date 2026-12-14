from alembic import op

from backend.database.browser import browser

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    browser.create(op.get_bind())


def downgrade() -> None:
    raise RuntimeError("Backup and approval required before removing browser data")

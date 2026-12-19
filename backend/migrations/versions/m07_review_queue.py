"""007: bounded review queue and owner history indexes, no source retention changes."""

from alembic import op

revision = "m07"
down_revision = "m06"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "CREATE INDEX pending_reviews ON case_reviews(created_at,review_id) WHERE state='PENDING'"
    )
    op.execute(
        "CREATE INDEX owner_review_history ON case_reviews(request_id,created_at DESC,review_id DESC)"
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

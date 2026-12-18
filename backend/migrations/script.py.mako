"""${message}"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade():
    ${upgrades if upgrades else 'raise NotImplementedError("Implement and test this migration before upgrade")'}


def downgrade():
    ${downgrades if downgrades else 'raise RuntimeError("Restore a verified backup or use a compatible reader.")'}

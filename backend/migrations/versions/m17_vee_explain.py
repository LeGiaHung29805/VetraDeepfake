"""Durable one-use EXPLAIN budget and safe fixture output for one Vee session."""

from alembic import op
from sqlalchemy import text

revision = "m17"
down_revision = "m16"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in {"vetra", "vetra_test"}:
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        """
CREATE TABLE vee_explain_attempts (
 request_id uuid PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
 version bigint NOT NULL,
 fixture text NOT NULL CHECK(fixture = 'EXPLAIN_PAY_V1'),
 scenario text NOT NULL CHECK(scenario IN ('SUCCESS','BAD_GROUNDING','TIMEOUT')),
 status text NOT NULL CHECK(status IN ('RESERVED','DISPATCHED','ACCEPTED','FALLBACK')),
 source_issue bigint NOT NULL CHECK(source_issue >= 0),
 variants text[],
 reason text,
 reserved_at timestamptz NOT NULL,
 expires_at timestamptz NOT NULL,
 dispatched_at timestamptz,
 completed_at timestamptz,
 used_at timestamptz,
 FOREIGN KEY(request_id,version) REFERENCES vee_session_versions ON DELETE CASCADE,
 CHECK((variants IS NOT NULL) = (status = 'ACCEPTED')),
 CHECK(variants IS NULL OR cardinality(variants) BETWEEN 1 AND 3),
 CHECK((reason IS NOT NULL) = (status = 'FALLBACK')),
 CHECK((completed_at IS NOT NULL) = (status IN ('ACCEPTED','FALLBACK'))),
 CHECK(dispatched_at IS NOT NULL OR status IN ('RESERVED','FALLBACK')),
 CHECK(used_at IS NULL OR dispatched_at IS NOT NULL),
 CHECK(expires_at > reserved_at)
);
CREATE TRIGGER guard_vee_explain_case BEFORE INSERT ON vee_explain_attempts
 FOR EACH ROW EXECUTE FUNCTION require_live_request();
GRANT SELECT,INSERT ON vee_explain_attempts TO @db@_app;
GRANT UPDATE(status,variants,reason,dispatched_at,completed_at,used_at) ON vee_explain_attempts TO @db@_app;
""".replace("@db@", database),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration; restore a verified backup")

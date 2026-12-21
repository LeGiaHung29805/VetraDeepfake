"""Agent 001: append-only Vee sessions owned and removed with their analysis request."""

from alembic import op
from sqlalchemy import text

revision = "m15"
down_revision = "m14"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in {"vetra", "vetra_test"}:
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        """
CREATE TABLE vee_session_versions (
 request_id uuid NOT NULL REFERENCES analysis_requests ON DELETE CASCADE,
 version bigint NOT NULL CHECK(version >= 0),
 bundle_digest text NOT NULL CHECK(bundle_digest ~ '^[0-9a-f]{64}$'),
 state jsonb NOT NULL CHECK(jsonb_typeof(state) = 'object'),
 client_event_id uuid,
 payload_mac bytea CHECK(octet_length(payload_mac)=32),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(request_id, version),
 UNIQUE(request_id, client_event_id),
 CHECK((version = 0) = (client_event_id IS NULL)),
 CHECK((client_event_id IS NULL) = (payload_mac IS NULL))
);
CREATE TRIGGER guard_vee_session_case BEFORE INSERT ON vee_session_versions
 FOR EACH ROW EXECUTE FUNCTION require_live_request();
GRANT SELECT,INSERT ON vee_session_versions TO @db@_app;
""".replace("@db@", database),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration; restore a verified backup")

"""Internal comparison records, retained and purged with their source session."""

from alembic import op
from sqlalchemy import text

revision = "m18"
down_revision = "m17"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in {"vetra", "vetra_test"}:
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        """
CREATE TABLE vee_risk_shadow (
 request_id uuid NOT NULL,
 evidence_revision bigint NOT NULL,
 policy text NOT NULL CHECK(policy='VETRA_RISK_1.0'),
 action_ref text NOT NULL,
 operation text NOT NULL CHECK(operation IN
   ('NONE','AUTH','PAY','FIRST','SCREEN_REQUEST','INSTALL_REQUEST')),
 snapshot jsonb NOT NULL CHECK(jsonb_typeof(snapshot)='object' AND snapshot->>'mode'='SHADOW'),
 result jsonb NOT NULL CHECK(jsonb_typeof(result)='object'),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(request_id,evidence_revision,policy,action_ref,operation),
 FOREIGN KEY(request_id,evidence_revision) REFERENCES vee_session_versions ON DELETE CASCADE
);
CREATE TRIGGER guard_vee_risk_case BEFORE INSERT ON vee_risk_shadow
 FOR EACH ROW EXECUTE FUNCTION require_live_request();
GRANT SELECT,INSERT ON vee_risk_shadow TO @db@_app;
""".replace("@db@", database),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration. Restore a verified backup")

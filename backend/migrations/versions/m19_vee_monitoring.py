"""Append-only, case-bound, redacted observations of Vee V2."""

from alembic import op
from sqlalchemy import text

revision = "m19"
down_revision = "m18"
branch_labels = None
depends_on = None


def upgrade():
    db = op.get_bind().scalar(text("SELECT current_database()"))
    if db not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        """
    CREATE TABLE vee_monitoring_steps (
      event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
      request_id uuid NOT NULL,
      version bigint NOT NULL CHECK(version >= 0),
      revision bigint CHECK(revision BETWEEN 0 AND version),
      batch uuid NOT NULL,
      ordinal smallint NOT NULL CHECK(ordinal >= 0),
      observed_at timestamptz NOT NULL,
      kind text NOT NULL CHECK(kind IN ('SESSION','TECHNICAL','RULE','QUESTION','KNOWLEDGE','SHADOW','EXPLAIN')),
      status text NOT NULL CHECK(status IN ('OK','SKIPPED','DEFERRED','PENDING','ERROR','FALLBACK','UNKNOWN')),
      reason text NOT NULL CHECK(reason ~ '^[A-Z][A-Z0-9_]{0,39}$'),
      duration_ms integer CHECK(duration_ms >= 0),
      work_index integer CHECK(work_index > 0),
      context jsonb NOT NULL CHECK(jsonb_typeof(context)='object' AND pg_column_size(context)<2048),
      UNIQUE(request_id,batch,ordinal),
      FOREIGN KEY(request_id,version) REFERENCES vee_session_versions ON DELETE CASCADE
    );
    CREATE INDEX vee_monitoring_time ON vee_monitoring_steps(request_id,observed_at,batch,ordinal);
    CREATE TRIGGER guard_vee_step BEFORE INSERT ON vee_monitoring_steps
    FOR EACH ROW EXECUTE FUNCTION require_live_request();
    CREATE FUNCTION check_vee_duplicate() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF EXISTS (
          SELECT 1 FROM vee_monitoring_steps s
          WHERE (s.request_id,s.batch,s.ordinal)=(NEW.request_id,NEW.batch,NEW.ordinal)
          AND (s.version,s.revision,s.kind,s.status,s.reason,s.duration_ms,s.work_index,s.context)
            IS DISTINCT FROM
              (NEW.version,NEW.revision,NEW.kind,NEW.status,NEW.reason,NEW.duration_ms,NEW.work_index,NEW.context)
        ) THEN
          RAISE EXCEPTION 'VEE_OBSERVATION_CONFLICT' USING ERRCODE='23505';
        END IF;
        RETURN NEW;
    END $$;
    CREATE TRIGGER verify_vee_step BEFORE INSERT ON vee_monitoring_steps
    FOR EACH ROW EXECUTE FUNCTION check_vee_duplicate();
    GRANT SELECT,INSERT ON vee_monitoring_steps TO @db@_app;
    """.replace("@db@", db),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration. Use a compatible reader.")

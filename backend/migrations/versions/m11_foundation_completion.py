"""Versioned retention, durable deletion status and an offline recovery gate."""

from alembic import op
from sqlalchemy import text

revision = "m11"
down_revision = "m10"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        r"""
ALTER TABLE retention_policies ADD COLUMN notice_version text NOT NULL DEFAULT 'retention-notice-v1';
ALTER TABLE retention_policies ADD COLUMN deletion_ttl interval NOT NULL DEFAULT interval '1 hour';
ALTER TABLE retention_policies ADD COLUMN backup_ttl interval NOT NULL DEFAULT interval '7 days';
ALTER TABLE retention_policies ADD COLUMN receipt_ttl interval NOT NULL DEFAULT interval '8 days';
ALTER TABLE retention_policies ADD CONSTRAINT retention_windows CHECK
 (deletion_ttl>interval '0' AND backup_ttl>=interval '0' AND receipt_ttl>backup_ttl AND receipt_ttl>deletion_ttl);
CREATE TABLE retention_policy_heads(
 environment text PRIMARY KEY, retention_policy_id text NOT NULL REFERENCES retention_policies,
 version bigint NOT NULL DEFAULT 0 CHECK(version>=0)
);
INSERT INTO retention_policy_heads VALUES('fixture','fixture-v1',0);
ALTER TABLE analysis_requests ADD COLUMN retention_snapshot jsonb
 CHECK(retention_snapshot IS NULL OR (jsonb_typeof(retention_snapshot)='object' AND pg_column_size(retention_snapshot)<=8192));
CREATE INDEX retention_backfill ON analysis_requests(request_id) WHERE retention_snapshot IS NULL;
CREATE FUNCTION immutable_retention_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF OLD.retention_snapshot IS NOT NULL AND NEW.retention_snapshot IS DISTINCT FROM OLD.retention_snapshot THEN
  RAISE EXCEPTION 'Retention snapshot is immutable' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER retention_snapshot_guard BEFORE UPDATE ON analysis_requests
 FOR EACH ROW EXECUTE FUNCTION immutable_retention_snapshot();
CREATE FUNCTION immutable_retention_policy() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'Create a new retention policy version' USING ERRCODE='23514';
END $$;
CREATE TRIGGER retention_policy_guard BEFORE UPDATE OR DELETE ON retention_policies
 FOR EACH ROW EXECUTE FUNCTION immutable_retention_policy();
ALTER TABLE deletion_jobs ADD COLUMN updated_at timestamptz;
ALTER TABLE deletion_jobs ADD COLUMN receipt_expires_at timestamptz;
ALTER TABLE deletion_jobs ADD COLUMN backup_expires_at timestamptz;
UPDATE deletion_jobs SET updated_at=coalesce(completed_at,requested_at),
 receipt_expires_at=requested_at+interval '8 days',backup_expires_at=requested_at+interval '7 days';
ALTER TABLE deletion_jobs ALTER COLUMN updated_at SET NOT NULL;
ALTER TABLE deletion_jobs ALTER COLUMN receipt_expires_at SET NOT NULL;
ALTER TABLE deletion_jobs ALTER COLUMN backup_expires_at SET NOT NULL;
-- Older application processes can keep inserting while this additive migration rolls out.
ALTER TABLE deletion_jobs ALTER COLUMN updated_at SET DEFAULT now();
ALTER TABLE deletion_jobs ALTER COLUMN receipt_expires_at SET DEFAULT now()+interval '8 days';
ALTER TABLE deletion_jobs ALTER COLUMN backup_expires_at SET DEFAULT now()+interval '7 days';
CREATE FUNCTION stamp_deletion_update() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF (NEW.state,NEW.attempts) IS DISTINCT FROM (OLD.state,OLD.attempts)
    AND NEW.updated_at IS NOT DISTINCT FROM OLD.updated_at THEN
  NEW.updated_at=clock_timestamp();
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER deletion_updated BEFORE UPDATE ON deletion_jobs FOR EACH ROW EXECUTE FUNCTION stamp_deletion_update();
ALTER TABLE deletion_jobs ADD CONSTRAINT receipt_window CHECK
 (receipt_expires_at>backup_expires_at AND receipt_expires_at>deadline AND backup_expires_at>=requested_at);
CREATE INDEX deletion_owner_history ON deletion_jobs(actor_key_mac,requested_at DESC,receipt_id DESC);
CREATE INDEX deletion_receipt_expiry ON deletion_jobs(receipt_expires_at);
CREATE TABLE recovery_state(
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 instance_id uuid NOT NULL DEFAULT gen_random_uuid(),
 state text NOT NULL DEFAULT 'READY' CHECK(state IN ('READY','LOCKED')),
 checkpoint timestamptz, updated_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO recovery_state(singleton) VALUES(true);
GRANT SELECT ON retention_policy_heads,recovery_state TO @db@_app;
GRANT SELECT ON recovery_state TO @db@_worker;
GRANT SELECT ON retention_policies TO @db@_purge;
GRANT DELETE ON deletion_jobs TO @db@_purge;
""".replace("@db@", database),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup into an isolated database."
    )

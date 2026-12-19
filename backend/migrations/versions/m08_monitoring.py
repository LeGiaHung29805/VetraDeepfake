"""008: bounded, structured observations and expiring process heartbeats."""

from alembic import op
from sqlalchemy import text

revision = "m08"
down_revision = "m07"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
ALTER TABLE job_leases ADD COLUMN first_started_at timestamptz;
ALTER TABLE job_leases ADD COLUMN started_at timestamptz;
CREATE TABLE monitoring_events(
 event_id uuid PRIMARY KEY,org_id uuid NOT NULL REFERENCES organizations,
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,trace_id uuid NOT NULL,
 kind text NOT NULL CHECK(kind IN ('ACCEPTED','REJECTED','DUPLICATE','START','COMPLETE','ERROR','TIMEOUT','RETRY','FINALIZE')),
 synthetic boolean NOT NULL,environment text NOT NULL CHECK(environment IN ('fixture','production')),
 device text NOT NULL CHECK(device IN ('cpu','cuda','unknown')),worker_count int NOT NULL CHECK(worker_count BETWEEN 1 AND 64),
 model_id uuid REFERENCES model_bundles,observed_at timestamptz NOT NULL,expires_at timestamptz NOT NULL,received_at timestamptz,
 wait_ms bigint CHECK(wait_ms>=0),process_ms bigint CHECK(process_ms>=0),total_ms bigint CHECK(total_ms>=0),
 ram_peak_bytes bigint CHECK(ram_peak_bytes>0),vram_peak_bytes bigint CHECK(vram_peak_bytes>0),
 deliveries bigint NOT NULL DEFAULT 1 CHECK(deliveries>0),payload_hash bytea NOT NULL CHECK(octet_length(payload_hash)=32),
 CHECK(expires_at>observed_at),CHECK(kind='REJECTED' OR request_id IS NOT NULL),
 CHECK(synthetic=(environment='fixture'))
);
CREATE INDEX monitoring_window ON monitoring_events(org_id,synthetic,observed_at,event_id);
CREATE INDEX monitoring_case ON monitoring_events(request_id,observed_at,event_id);
CREATE INDEX monitoring_trace ON monitoring_events(org_id,trace_id,observed_at,event_id);
CREATE INDEX monitoring_expiry ON monitoring_events(expires_at);
CREATE UNIQUE INDEX monitoring_admission_once ON monitoring_events(request_id) WHERE kind='ACCEPTED';
CREATE TABLE monitoring_channels(
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,channel text CHECK(channel IN ('visual','audio','sync')),
 usable boolean NOT NULL,PRIMARY KEY(request_id,channel)
);
CREATE TABLE service_heartbeats(
 org_id uuid REFERENCES organizations,source text CHECK(source IN ('api','worker')),
 instance_id uuid NOT NULL,synthetic boolean NOT NULL,environment text NOT NULL CHECK(environment IN ('fixture','production')),
 device text NOT NULL CHECK(device IN ('cpu','cuda','unknown')),worker_count int NOT NULL CHECK(worker_count BETWEEN 1 AND 64),
 observed_at timestamptz NOT NULL,expires_at timestamptz NOT NULL,
 PRIMARY KEY(org_id,source,instance_id,synthetic,environment,device,worker_count),CHECK(expires_at>observed_at),
 CHECK(synthetic=(environment='fixture'))
);
CREATE INDEX service_freshness ON service_heartbeats(org_id,synthetic,source,observed_at DESC);
CREATE FUNCTION monitoring_case_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.request_id IS NOT NULL AND NOT EXISTS(SELECT FROM analysis_requests r JOIN ku_pins p USING(request_id)
   WHERE r.request_id=NEW.request_id AND r.org_id=NEW.org_id AND r.trace_id=NEW.trace_id
   AND r.synthetic=NEW.synthetic AND r.deleted_at IS NULL AND r.expires_at>=NEW.expires_at
   AND (NEW.model_id IS NULL OR NEW.model_id=p.bundle_id)) THEN
   RAISE EXCEPTION 'Invalid observation scope' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER monitoring_scope BEFORE INSERT ON monitoring_events FOR EACH ROW EXECUTE FUNCTION monitoring_case_guard();
GRANT SELECT,INSERT ON monitoring_events,service_heartbeats TO @db@_app,@db@_worker;
GRANT UPDATE(deliveries) ON monitoring_events TO @db@_app,@db@_worker;
GRANT UPDATE(observed_at,expires_at) ON service_heartbeats TO @db@_app,@db@_worker;
GRANT SELECT,INSERT ON monitoring_channels TO @db@_app,@db@_worker;
GRANT SELECT,DELETE ON monitoring_events,service_heartbeats TO @db@_purge;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

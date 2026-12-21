"""010 US3: immutable result snapshots, generation guards and measured resources."""

from alembic import op
from sqlalchemy import text

revision = "m14"
down_revision = "m13"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        r"""
ALTER TABLE ku_pins ADD UNIQUE(request_id,bundle_id,bundle_manifest_hash,environment);
ALTER TABLE model_predictions ADD COLUMN inference_generation bigint CHECK(inference_generation>0);
CREATE FUNCTION guard_prediction_generation() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE active record;
BEGIN
 SELECT r.state,r.deleted_at,r.expires_at,r.deadline,l.generation,l.lease_until,p.environment,b.components
 INTO active FROM analysis_requests r JOIN job_leases l USING(request_id)
 JOIN ku_pins p USING(request_id) JOIN model_bundles b ON b.bundle_id=p.bundle_id
 WHERE r.request_id=NEW.request_id FOR SHARE OF r,l;
 IF active.environment IS DISTINCT FROM 'fixture' THEN
  IF active.state IS DISTINCT FROM 'RUNNING' OR active.deleted_at IS NOT NULL
   OR active.expires_at<=clock_timestamp() OR active.deadline<=clock_timestamp()
   OR active.lease_until IS NULL OR active.lease_until<=clock_timestamp()
   OR NEW.inference_generation IS DISTINCT FROM active.generation OR NOT EXISTS(
    SELECT FROM jsonb_array_elements(active.components->'manifest'->'branches') part
    WHERE part->>'kind'=NEW.branch AND part->>'target'=NEW.channel
      AND part->>'model_version'=NEW.model_version) THEN
   RAISE EXCEPTION 'Stale channel generation' USING ERRCODE='23514';
  END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER prediction_generation BEFORE INSERT ON model_predictions
 FOR EACH ROW EXECUTE FUNCTION guard_prediction_generation();
CREATE TABLE inference_results(
 request_id uuid PRIMARY KEY REFERENCES p1_assessments ON DELETE CASCADE,
 bundle_id uuid NOT NULL,manifest_hash bytea NOT NULL CHECK(octet_length(manifest_hash)=32),
 source_sha256 bytea NOT NULL CHECK(octet_length(source_sha256)=32),
 environment text NOT NULL CHECK(environment IN ('research','inference-test')),
 synthetic boolean NOT NULL,duration_ms int NOT NULL CHECK(duration_ms BETWEEN 1 AND 30000),
 generation bigint NOT NULL CHECK(generation>0),
 device text CHECK(device IN ('cpu','cuda')),dtype text CHECK(dtype IN ('float32','float16')),
 above_threshold boolean,CHECK((device IS NULL)=(dtype IS NULL)),
 technical jsonb NOT NULL CHECK(jsonb_typeof(technical)='object'),
 missing_reasons jsonb NOT NULL CHECK(jsonb_typeof(missing_reasons)='object'),
 evidence_ids uuid[] NOT NULL DEFAULT '{}' CHECK(cardinality(evidence_ids)<=1000),
 ram_peak_bytes bigint CHECK(ram_peak_bytes>0),
 memory_kind text NOT NULL CHECK(memory_kind IN ('JOB_COMMIT','NOT_MEASURED')),
 committed_at timestamptz NOT NULL,expires_at timestamptz NOT NULL,
 CHECK(synthetic=(environment='inference-test')),
 CHECK((ram_peak_bytes IS NULL)=(memory_kind='NOT_MEASURED')),
 CHECK(technical->>'mode'='B3' OR above_threshold IS NULL),
 FOREIGN KEY(request_id,source_sha256) REFERENCES analysis_requests(request_id,source_sha256) ON DELETE CASCADE,
 FOREIGN KEY(request_id,bundle_id,manifest_hash,environment)
 REFERENCES ku_pins(request_id,bundle_id,bundle_manifest_hash,environment) ON DELETE CASCADE
);
CREATE INDEX inference_result_expiry ON inference_results(expires_at);
CREATE FUNCTION guard_inference_result() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE r analysis_requests; l job_leases; t p1_assessments;
BEGIN
 IF TG_OP='UPDATE' THEN RAISE EXCEPTION 'Immutable inference result' USING ERRCODE='23514'; END IF;
 SELECT * INTO r FROM analysis_requests WHERE request_id=NEW.request_id FOR SHARE;
 SELECT * INTO l FROM job_leases WHERE request_id=NEW.request_id FOR SHARE;
 SELECT * INTO t FROM p1_assessments WHERE request_id=NEW.request_id;
 IF r.deleted_at IS NOT NULL OR r.state<>'COMPLETED' OR r.expires_at<=clock_timestamp()
 OR r.deadline<=clock_timestamp() OR l.lease_until IS NULL OR l.lease_until<=clock_timestamp()
 OR l.generation<>NEW.generation OR r.synthetic<>NEW.synthetic OR NEW.expires_at<>r.expires_at
 OR NEW.committed_at<>t.committed_at THEN
  RAISE EXCEPTION 'Stale inference result' USING ERRCODE='23514';
 END IF;
 IF NOT(NEW.technical ?& ARRAY['mode','status','strategy','p1','category','model_version','preprocess_version','branches'])
 OR (NEW.technical->>'mode',NEW.technical->>'status',NEW.technical->>'strategy',
     (NEW.technical->>'p1')::double precision,NEW.technical->>'calibration_version',NEW.technical->>'reason')
 IS DISTINCT FROM(t.mode,t.status,t.strategy,t.score,t.calibration_version,t.reason)
 OR jsonb_typeof(NEW.technical->'branches') IS DISTINCT FROM 'array'
 OR jsonb_array_length(NEW.technical->'branches')<>2
 OR (SELECT count(*) FROM model_predictions WHERE request_id=NEW.request_id
       AND inference_generation=NEW.generation)<>2
 OR cardinality(NEW.evidence_ids)<>(SELECT count(DISTINCT id) FROM unnest(NEW.evidence_ids) id)
 OR EXISTS(SELECT FROM unnest(NEW.evidence_ids) id WHERE NOT EXISTS(
    SELECT FROM evidence_items e WHERE e.request_id=NEW.request_id AND e.evidence_id=id
    AND e.duration_ms=NEW.duration_ms)) THEN
  RAISE EXCEPTION 'Invalid inference snapshot' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER inference_snapshot_guard BEFORE INSERT OR UPDATE ON inference_results
 FOR EACH ROW EXECUTE FUNCTION guard_inference_result();
GRANT SELECT ON inference_results TO @db@_app,@db@_worker;
GRANT INSERT ON inference_results TO @db@_worker;
GRANT SELECT,DELETE ON inference_results TO @db@_purge;
-- Identify the original generated constraint names rather than guessing checkN.
DO $$ DECLARE item record; BEGIN
 FOR item IN SELECT conrelid::regclass tbl,conname FROM pg_constraint
 WHERE conrelid IN ('monitoring_events'::regclass,'service_heartbeats'::regclass)
 AND contype='c' AND pg_get_constraintdef(oid) LIKE '%environment%' LOOP
  EXECUTE format('ALTER TABLE %s DROP CONSTRAINT %I',item.tbl,item.conname);
 END LOOP;
END $$;
ALTER TABLE monitoring_events ADD CHECK(environment IN ('fixture','production','inference-test','research'));
ALTER TABLE monitoring_events ADD CHECK(synthetic=(environment IN ('fixture','inference-test')));
ALTER TABLE service_heartbeats ADD CHECK(environment IN ('fixture','production','inference-test','research'));
ALTER TABLE service_heartbeats ADD CHECK(synthetic=(environment IN ('fixture','inference-test')));
ALTER TABLE monitoring_events ADD COLUMN memory_kind text CHECK(memory_kind IN ('PROCESS_HIGH_WATER','JOB_COMMIT'));
UPDATE monitoring_events SET memory_kind='PROCESS_HIGH_WATER' WHERE ram_peak_bytes IS NOT NULL;
""".replace("@db@", database),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration; restore a verified backup")

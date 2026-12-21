"""010: immutable model identity and environment-bound manifest pins; no new tables."""

from alembic import op
from sqlalchemy import text

revision = "m13"
down_revision = "m12"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        r"""
ALTER TABLE model_bundles ADD UNIQUE(bundle_id,manifest_hash);
ALTER TABLE ku_pins ADD COLUMN bundle_manifest_hash bytea;
UPDATE ku_pins p SET bundle_manifest_hash=b.manifest_hash FROM model_bundles b WHERE b.bundle_id=p.bundle_id;
ALTER TABLE ku_pins ALTER COLUMN bundle_manifest_hash SET NOT NULL;
ALTER TABLE ku_pins ADD CHECK(octet_length(bundle_manifest_hash)=32);
ALTER TABLE ku_pins ADD FOREIGN KEY(bundle_id,bundle_manifest_hash) REFERENCES model_bundles(bundle_id,manifest_hash);
CREATE FUNCTION guard_inference_pin() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE b model_bundles; r analysis_requests;
BEGIN
 IF TG_OP='UPDATE' AND (NEW.request_id,NEW.bundle_id,NEW.environment,NEW.bundle_manifest_hash) IS DISTINCT FROM (OLD.request_id,OLD.bundle_id,OLD.environment,OLD.bundle_manifest_hash) THEN
  RAISE EXCEPTION 'Immutable inference pin' USING ERRCODE='23514';
 END IF;
 SELECT * INTO b FROM model_bundles WHERE bundle_id=NEW.bundle_id;
 SELECT * INTO r FROM analysis_requests WHERE request_id=NEW.request_id;
 IF NOT FOUND OR b.bundle_id IS NULL OR b.synthetic IS DISTINCT FROM r.synthetic THEN
  RAISE EXCEPTION 'Source mismatch' USING ERRCODE='23514';
 END IF;
 IF NEW.bundle_manifest_hash IS NULL THEN NEW.bundle_manifest_hash=b.manifest_hash; END IF;
 IF NEW.environment='fixture' THEN
  IF NOT b.synthetic OR b.pipeline_id<>'fixture' THEN RAISE EXCEPTION 'Fixture mismatch' USING ERRCODE='23514'; END IF;
 ELSIF NEW.environment NOT IN ('research','inference-test') OR
       b.components->'manifest'->>'schema_version' IS DISTINCT FROM 'inference-bundle/v1' OR
       b.components->'manifest'->'identity'->>'environment' IS DISTINCT FROM NEW.environment OR
       (NEW.environment='inference-test' AND (current_database()<>'vetra_test' OR NOT b.synthetic)) OR
       (NEW.environment='research' AND b.synthetic) THEN
  RAISE EXCEPTION 'Inference environment mismatch' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER immutable_inference_pin BEFORE INSERT OR UPDATE ON ku_pins FOR EACH ROW EXECUTE FUNCTION guard_inference_pin();
CREATE FUNCTION freeze_model_identity() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW IS DISTINCT FROM OLD THEN RAISE EXCEPTION 'Immutable model bundle' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER immutable_model_bundle BEFORE UPDATE ON model_bundles FOR EACH ROW EXECUTE FUNCTION freeze_model_identity();
CREATE FUNCTION freeze_pinned_source() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.synthetic IS DISTINCT FROM OLD.synthetic AND EXISTS(SELECT FROM ku_pins WHERE request_id=OLD.request_id) THEN
  RAISE EXCEPTION 'Immutable source environment' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER immutable_pinned_source BEFORE UPDATE ON analysis_requests FOR EACH ROW EXECUTE FUNCTION freeze_pinned_source();
ALTER TABLE job_leases ADD COLUMN attempt_limit int NOT NULL DEFAULT 3 CHECK(attempt_limit BETWEEN 1 AND 3);
ALTER TABLE job_leases ADD COLUMN lease_seconds int NOT NULL DEFAULT 30 CHECK(lease_seconds BETWEEN 5 AND 120);
ALTER TABLE job_leases ADD COLUMN heartbeat_seconds int NOT NULL DEFAULT 5 CHECK(heartbeat_seconds>0 AND heartbeat_seconds*2<lease_seconds);
CREATE INDEX inference_claim_scope ON ku_pins(environment,request_id,bundle_id);
""",
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration; restore a verified backup")

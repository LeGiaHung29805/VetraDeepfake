"""Vetra 2 — analysis."""

from alembic import op
from sqlalchemy import text

revision = "m02"
down_revision = "m01"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("select current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
CREATE TABLE job_leases(
 request_id uuid PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,generation bigint NOT NULL DEFAULT 0,
 worker_id text,lease_until timestamptz,heartbeat_at timestamptz,attempt int NOT NULL DEFAULT 0,
 available_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX lease_deadline ON job_leases(lease_until);
CREATE TABLE media_stream_snapshots(
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,stream_no int,kind text NOT NULL,codec text,
 duration_ms integer NOT NULL CHECK(duration_ms BETWEEN 1 AND 30000),time_base text,pts_origin bigint,
 width int,height int,status text NOT NULL,reason text,expires_at timestamptz NOT NULL,
 PRIMARY KEY(request_id,stream_no),CHECK(width>0 AND height>0 AND width::bigint*height<=9437184)
);
CREATE TABLE media_assets(
 request_id uuid NOT NULL,asset_id uuid DEFAULT gen_random_uuid(),kind text NOT NULL,object_ref uuid UNIQUE,
 source_sha256 bytea NOT NULL,sha256 bytea NOT NULL CHECK(octet_length(sha256)=32),content_type text NOT NULL,
 byte_length bigint NOT NULL CHECK(byte_length>0),expires_at timestamptz NOT NULL,purge_state text NOT NULL DEFAULT 'LIVE'
 CHECK(purge_state IN ('LIVE','PURGING','PURGED')),CHECK((object_ref IS NULL)=(purge_state='PURGED')),
 PRIMARY KEY(request_id,asset_id),
 FOREIGN KEY(request_id,source_sha256) REFERENCES analysis_requests(request_id,source_sha256) ON DELETE CASCADE
);
CREATE INDEX asset_expiry ON media_assets(purge_state,expires_at);
CREATE TABLE extracted_features(
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,extractor_version text,part_id uuid,mask int NOT NULL,
 asset_id uuid,expires_at timestamptz NOT NULL,PRIMARY KEY(request_id,extractor_version,part_id),
 FOREIGN KEY(request_id,asset_id) REFERENCES media_assets
);
CREATE TABLE model_predictions(
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,branch text,model_version text,channel text NOT NULL,
 logit double precision,calibrated_score double precision CHECK(calibrated_score BETWEEN 0 AND 1),
 calibration_version text,quality double precision CHECK(quality BETWEEN 0 AND 1),latency_ms int CHECK(latency_ms>=0),
 status text NOT NULL,reason text,PRIMARY KEY(request_id,branch,model_version),
 CHECK(calibrated_score IS NULL OR calibration_version IS NOT NULL)
);
CREATE TABLE p1_assessments(
 request_id uuid PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
 mode text NOT NULL CHECK(mode IN ('NONE','B1','B2','B3')),
 status text NOT NULL CHECK(status IN ('OK','DEGRADED','ABSTAIN')),
 strategy text,score double precision CHECK(score BETWEEN 0 AND 1),target text,
 category text CHECK(category IN ('V0A0','V0A1','V1A0','V1A1')), calibration_version text,
 reason text,xai_json jsonb,committed_at timestamptz NOT NULL DEFAULT now(),
 CHECK(score IS NULL OR (target IS NOT NULL AND calibration_version IS NOT NULL)),
 CHECK(mode='B3' OR category IS NULL), CHECK(status='OK' OR reason IS NOT NULL),
 CHECK((mode='NONE' AND status='ABSTAIN' AND strategy IS NULL AND score IS NULL)
 OR (strategy IS NOT NULL AND ((mode='B1' AND strategy='M1' AND status='DEGRADED')
 OR (mode='B2' AND strategy='M2' AND status='DEGRADED')
 OR (mode='B3' AND strategy IN ('M3','M4') AND status IN ('OK','DEGRADED')))))
);
CREATE TABLE evidence_items(
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,evidence_id uuid DEFAULT gen_random_uuid(),
 source text NOT NULL CHECK(source IN ('VISUAL','AUDIO','ASR','OCR','SYNC','MANUAL')),
 start_ms int,end_ms int, duration_ms int NOT NULL CHECK(duration_ms BETWEEN 1 AND 30000),
 label text NOT NULL,quality_codes text[] NOT NULL DEFAULT '{}',asset_id uuid, extractor_version text NOT NULL,
 illustrative boolean NOT NULL, xai_meta jsonb,frame_ms int CHECK(frame_ms>=0 AND frame_ms<duration_ms),
 PRIMARY KEY(request_id,evidence_id),FOREIGN KEY(request_id,asset_id) REFERENCES media_assets,
 CHECK((source='MANUAL' AND start_ms IS NULL AND end_ms IS NULL) OR
 (start_ms IS NOT NULL AND end_ms IS NOT NULL AND 0<=start_ms AND start_ms<end_ms AND end_ms<=duration_ms))
);
CREATE INDEX timeline ON evidence_items(request_id,start_ms,evidence_id);
CREATE TABLE audit_and_orchestration_logs(
 event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),trace_id uuid NOT NULL,attempt_id uuid,request_ref uuid,
 stage text NOT NULL,event_type text NOT NULL,result text NOT NULL,elapsed_ms int CHECK(elapsed_ms>=0),
 synthetic boolean NOT NULL,expires_at timestamptz NOT NULL,created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX trace_time ON audit_and_orchestration_logs(trace_id,created_at);
CREATE TABLE deletion_jobs(
 deletion_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), request_ref bytea NOT NULL UNIQUE,actor_key_mac bytea NOT NULL,
 delete_key_mac bytea NOT NULL,receipt_id uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
 state text NOT NULL DEFAULT 'REQUESTED' CHECK(state IN ('REQUESTED','PURGING','RETRY_WAIT','BLOCKED','VERIFIED')),
 requested_at timestamptz NOT NULL, deadline timestamptz NOT NULL,attempts int NOT NULL DEFAULT 0,
 next_attempt_at timestamptz NOT NULL, completed_at timestamptz,error_code text
);
CREATE INDEX purge_queue ON deletion_jobs(state,next_attempt_at);
CREATE TABLE deletion_inventory(
 deletion_id uuid PRIMARY KEY REFERENCES deletion_jobs,request_id uuid NOT NULL UNIQUE
);
GRANT SELECT,INSERT,UPDATE ON job_leases TO @db@_app,@db@_worker;
GRANT SELECT ON p1_assessments,evidence_items,media_assets,media_stream_snapshots TO @db@_app;
GRANT INSERT ON media_assets TO @db@_app;
GRANT SELECT,INSERT ON media_assets,media_stream_snapshots,model_predictions,extracted_features,p1_assessments,evidence_items TO @db@_worker;
GRANT SELECT,INSERT ON deletion_jobs,deletion_inventory TO @db@_app;
GRANT INSERT ON audit_and_orchestration_logs TO @db@_app,@db@_worker;
GRANT SELECT,UPDATE ON deletion_jobs,media_assets TO @db@_purge;
GRANT SELECT,DELETE ON deletion_inventory,audit_and_orchestration_logs,extracted_features TO @db@_purge;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

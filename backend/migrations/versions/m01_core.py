"""Vetra 1 — core."""

from alembic import op
from sqlalchemy import text

revision = "m01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("select current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE TABLE organizations(
 org_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), code text UNIQUE NOT NULL,
 created_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO organizations(code) VALUES ('local');
CREATE TABLE principals(
 principal_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), org_id uuid NOT NULL REFERENCES organizations,
 realm text NOT NULL CHECK(realm IN ('USER','STAFF')), handle_norm varchar(60) NOT NULL,
 display_name varchar(100) NOT NULL, password_hash text NOT NULL, subject_ref uuid UNIQUE NOT NULL DEFAULT gen_random_uuid(),
 status text NOT NULL DEFAULT 'ACTIVE' CHECK(status IN ('ACTIVE','DISABLED')),
 mfa_cipher bytea, last_totp bigint, created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(org_id,realm,handle_norm), UNIQUE(org_id,principal_id), UNIQUE(principal_id,realm)
);
CREATE TABLE role_grants(
 principal_id uuid NOT NULL, org_id uuid NOT NULL, role text NOT NULL
 CHECK(role IN ('user','case_reviewer','editor','reviewer','publisher','operator')),
 valid_from timestamptz NOT NULL DEFAULT now(), revoked_at timestamptz,
 PRIMARY KEY(principal_id,role,valid_from), FOREIGN KEY(org_id,principal_id) REFERENCES principals(org_id,principal_id)
);
CREATE UNIQUE INDEX grant_live ON role_grants(principal_id,role) WHERE revoked_at IS NULL;
CREATE TABLE auth_sessions(
 auth_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), principal_id uuid NOT NULL, realm text NOT NULL,
 token_digest bytea NOT NULL UNIQUE, csrf_digest bytea NOT NULL, expires_at timestamptz NOT NULL,
 revoked_at timestamptz, mfa_at timestamptz, created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(principal_id,realm) REFERENCES principals(principal_id,realm),
 CHECK(realm='USER' OR mfa_at IS NOT NULL)
);
CREATE INDEX session_owner ON auth_sessions(principal_id,expires_at);
CREATE TABLE auth_limits(bucket bytea PRIMARY KEY, attempts int NOT NULL, until_at timestamptz NOT NULL);
CREATE TABLE retention_policies(
 retention_policy_id text PRIMARY KEY, case_ttl interval NOT NULL CHECK(case_ttl>interval '0'),
 session_ttl interval NOT NULL CHECK(session_ttl>interval '0' AND session_ttl<=case_ttl),
 media_ttl interval NOT NULL CHECK(media_ttl>interval '0' AND media_ttl<=case_ttl),
 synthetic_only boolean NOT NULL DEFAULT true
);
INSERT INTO retention_policies VALUES ('fixture-v1','7 days','24 hours','1 hour',true);
CREATE TABLE model_bundles(
 bundle_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), manifest_hash bytea NOT NULL UNIQUE CHECK(octet_length(manifest_hash)=32),
 pipeline_id text NOT NULL, model_version text NOT NULL, transform_version text NOT NULL,
 calibration_version text, components jsonb NOT NULL, approval_ref text NOT NULL,
 synthetic boolean NOT NULL, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE model_pointers(
 environment text PRIMARY KEY, bundle_id uuid NOT NULL REFERENCES model_bundles,
 version bigint NOT NULL DEFAULT 0 CHECK(version>=0)
);
CREATE TABLE ku_releases(
 release_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),parent_id uuid REFERENCES ku_releases,
 manifest_hash bytea UNIQUE NOT NULL, kb_hash bytea NOT NULL,questions_hash bytea NOT NULL,index_hash bytea NOT NULL,
 question_bank_version text NOT NULL,index_version text NOT NULL,published_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(release_id,question_bank_version,index_version)
);
CREATE TABLE ku_current_release(
 environment text NOT NULL,locale text NOT NULL, release_id uuid NOT NULL REFERENCES ku_releases,
 version bigint NOT NULL DEFAULT 0 CHECK(version>=0), PRIMARY KEY(environment,locale)
);
CREATE TABLE analysis_requests(
 request_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), org_id uuid NOT NULL,owner_id uuid NOT NULL,
 trace_id uuid UNIQUE NOT NULL DEFAULT gen_random_uuid(),case_ref uuid UNIQUE NOT NULL DEFAULT gen_random_uuid(),
 client_case_ref text,idempotency_key bytea NOT NULL,digest bytea NOT NULL,source_sha256 bytea NOT NULL CHECK(octet_length(source_sha256)=32),
 state text NOT NULL DEFAULT 'QUEUED' CHECK(state IN ('QUEUED','RUNNING','COMPLETED','FAILED','CANCELLED')),
 deadline timestamptz NOT NULL,created_at timestamptz NOT NULL DEFAULT now(),expires_at timestamptz NOT NULL,
 deleted_at timestamptz, version bigint NOT NULL DEFAULT 0 CHECK(version>=0), synthetic boolean NOT NULL,
 retention_policy_id text NOT NULL REFERENCES retention_policies, reason_code text,
 FOREIGN KEY(org_id,owner_id) REFERENCES principals(org_id,principal_id),
 UNIQUE(org_id,owner_id,idempotency_key), UNIQUE(request_id,source_sha256),
 CHECK(expires_at>created_at AND deadline<=expires_at)
);
CREATE INDEX owner_history ON analysis_requests(org_id,owner_id,created_at DESC,request_id DESC) WHERE deleted_at IS NULL;
CREATE INDEX org_history ON analysis_requests(org_id,created_at DESC,request_id DESC) WHERE deleted_at IS NULL;
CREATE INDEX queue_age ON analysis_requests(state,created_at);
CREATE INDEX case_expiry ON analysis_requests(expires_at) WHERE deleted_at IS NULL;
CREATE TABLE ku_pins(
 request_id uuid PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
 bundle_id uuid NOT NULL REFERENCES model_bundles,policy_version text NOT NULL,
 release_id uuid,question_bank_version text NOT NULL,index_version text,locale text NOT NULL,
 environment text NOT NULL,fallback_version text NOT NULL,
 CHECK((release_id IS NULL)=(index_version IS NULL)),
 FOREIGN KEY(release_id,question_bank_version,index_version) REFERENCES ku_releases(release_id,question_bank_version,index_version)
);
CREATE TABLE idempotency_records(
 realm text NOT NULL,actor_id uuid NOT NULL,method text NOT NULL,resource_key text NOT NULL,key_digest bytea NOT NULL,
 payload_mac bytea NOT NULL,response_kind text NOT NULL,result_id uuid NOT NULL,result_version bigint,
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,expires_at timestamptz NOT NULL,
 PRIMARY KEY(realm,actor_id,method,resource_key,key_digest)
);
CREATE INDEX retry_expiry ON idempotency_records(expires_at);
CREATE TABLE outbox_events(
 event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),aggregate_id uuid NOT NULL,type text NOT NULL,schema_version int NOT NULL DEFAULT 1,
 payload_ref uuid,attempts int NOT NULL DEFAULT 0,next_attempt_at timestamptz NOT NULL DEFAULT now(),
 published_at timestamptz,created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX pending_events ON outbox_events(next_attempt_at,event_id) WHERE published_at IS NULL;
CREATE TABLE consumer_receipts(
 consumer text NOT NULL,event_id uuid NOT NULL REFERENCES outbox_events ON DELETE CASCADE,
 created_at timestamptz NOT NULL DEFAULT now(),PRIMARY KEY(consumer,event_id)
);
GRANT SELECT ON organizations,principals,role_grants,retention_policies,model_bundles,model_pointers,ku_releases,ku_current_release TO @db@_app;
GRANT INSERT(org_id,realm,handle_norm,display_name,password_hash),UPDATE(last_totp) ON principals TO @db@_app;
GRANT INSERT,SELECT,UPDATE ON auth_limits,auth_sessions,analysis_requests TO @db@_app;
GRANT INSERT,SELECT ON idempotency_records,ku_pins,outbox_events TO @db@_app;
GRANT SELECT ON ku_pins,model_bundles,retention_policies TO @db@_worker;
GRANT SELECT,UPDATE ON analysis_requests TO @db@_worker;
GRANT SELECT,INSERT,UPDATE ON outbox_events TO @db@_worker;
GRANT SELECT,INSERT ON consumer_receipts TO @db@_worker;
GRANT SELECT,DELETE ON analysis_requests,outbox_events,idempotency_records,auth_sessions,auth_limits TO @db@_purge;
GRANT UPDATE(deleted_at,state) ON analysis_requests TO @db@_purge;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

"""003 US1/US2: scoped source registry, durable scans and reviewed releases."""

from alembic import op
from sqlalchemy import text

revision = "m10"
down_revision = "m09"
branch_labels = None
depends_on = None


def upgrade():
    db = op.get_bind().scalar(text("SELECT current_database()"))
    if db not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = """
ALTER TABLE manual_release_manifests DROP CONSTRAINT manual_release_manifests_format_version_check;
ALTER TABLE manual_release_manifests ADD CONSTRAINT manual_release_manifests_format_version_check CHECK(format_version IN ('manual-v1','workflow-v1'));
CREATE TABLE knowledge_source_registry(
 source_id text PRIMARY KEY REFERENCES ku_sources,org_id uuid NOT NULL REFERENCES organizations,
 public_id text NOT NULL,feed_id text NOT NULL,created_at timestamptz NOT NULL DEFAULT now(),UNIQUE(org_id,public_id),UNIQUE(org_id,source_id)
);
CREATE TABLE knowledge_scan_jobs(
 job_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),org_id uuid NOT NULL REFERENCES organizations,
 source_id text NOT NULL REFERENCES knowledge_source_registry,actor_id uuid NOT NULL REFERENCES principals,
 state text NOT NULL CHECK(state IN ('QUEUED','RUNNING','COMPLETED','FAILED')),cursor text,
 source_version bigint NOT NULL,generation bigint NOT NULL DEFAULT 0,attempt int NOT NULL DEFAULT 0 CHECK(attempt BETWEEN 0 AND 3),
 lease_until timestamptz,received int NOT NULL DEFAULT 0,duplicate int NOT NULL DEFAULT 0,quarantined int NOT NULL DEFAULT 0,
 error_code text,created_at timestamptz NOT NULL DEFAULT now(),expires_at timestamptz NOT NULL DEFAULT now()+interval '7 days',
 FOREIGN KEY(org_id,source_id) REFERENCES knowledge_source_registry(org_id,source_id)
);
CREATE INDEX knowledge_scan_queue ON knowledge_scan_jobs(state,created_at,job_id);
CREATE INDEX knowledge_scan_history ON knowledge_scan_jobs(org_id,created_at DESC,job_id);
CREATE INDEX ku_document_fingerprint_source ON ku_documents(source_id,fingerprint);
CREATE TABLE knowledge_workflow_cards(
 card_id uuid PRIMARY KEY REFERENCES ku_proposals,org_id uuid NOT NULL REFERENCES organizations,
 source_id text NOT NULL REFERENCES knowledge_source_registry,document_id uuid NOT NULL REFERENCES ku_documents,
 draft jsonb NOT NULL CHECK(jsonb_typeof(draft)='object' AND octet_length(draft::text)<32768),
 privacy_reviewer_id uuid REFERENCES principals,test_ref uuid REFERENCES proposal_tests,tested_version bigint,
 published_version bigint,created_at timestamptz NOT NULL DEFAULT now(),UNIQUE(org_id,document_id),
 FOREIGN KEY(org_id,source_id) REFERENCES knowledge_source_registry(org_id,source_id)
);
CREATE INDEX knowledge_card_history ON knowledge_workflow_cards(org_id,created_at DESC,card_id);
CREATE TABLE knowledge_release_builds(
 build_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),org_id uuid NOT NULL REFERENCES organizations,
 publisher_id uuid NOT NULL REFERENCES principals,expected_current uuid REFERENCES ku_releases,head_version bigint NOT NULL,
 card_refs jsonb NOT NULL,manifest jsonb NOT NULL CHECK(octet_length(manifest::text)<=262144),
 manifest_hash bytea NOT NULL CHECK(octet_length(manifest_hash)=32),question_hash bytea NOT NULL CHECK(octet_length(question_hash)=32),
 index_hash bytea NOT NULL CHECK(octet_length(index_hash)=32),created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL DEFAULT now()+interval '15 minutes'
);
CREATE INDEX knowledge_build_expiry ON knowledge_release_builds(org_id,expires_at);
CREATE TABLE knowledge_workflow_events(
 event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),org_id uuid NOT NULL REFERENCES organizations,
 aggregate_id uuid NOT NULL,actor_id uuid NOT NULL REFERENCES principals,kind text NOT NULL,
 version bigint,result jsonb NOT NULL DEFAULT '{}' CHECK(jsonb_typeof(result)='object' AND octet_length(result::text)<8192),
 expires_at timestamptz NOT NULL DEFAULT now()+interval '8 days',
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX knowledge_event_history ON knowledge_workflow_events(org_id,created_at DESC,event_id);
CREATE INDEX knowledge_event_expiry ON knowledge_workflow_events(expires_at);
CREATE INDEX knowledge_scan_expiry ON knowledge_scan_jobs(expires_at);
GRANT SELECT,DELETE ON knowledge_scan_jobs,knowledge_release_builds,knowledge_workflow_events TO @db@_purge;
GRANT SELECT,INSERT ON knowledge_source_registry,knowledge_workflow_cards,knowledge_scan_jobs,knowledge_release_builds,knowledge_workflow_events TO @db@_app;
GRANT UPDATE ON knowledge_workflow_cards,knowledge_scan_jobs TO @db@_app;
GRANT UPDATE(feed_id) ON knowledge_source_registry TO @db@_app;
GRANT SELECT,INSERT ON ku_sources,ku_cursors,ku_documents,ku_proposals,proposal_tests,ku_releases,knowledge_base,question_bank,release_items,ku_revocations,manual_release_manifests,manual_release_heads TO @db@_app;
GRANT UPDATE(rights_ref,rights_scope,provider_allowed,expires_at,status,version) ON ku_sources TO @db@_app;
GRANT UPDATE(privacy_state) ON ku_documents TO @db@_app;
GRANT UPDATE(version,editor_id,reviewer_id,applicability,contraindications,evidence_refs,review_state) ON ku_proposals TO @db@_app;
GRANT UPDATE(release_id,version) ON manual_release_heads TO @db@_app;
GRANT UPDATE(review_state,version) ON feedback_events TO @db@_app;
GRANT SELECT,INSERT,UPDATE ON knowledge_scan_jobs,knowledge_workflow_cards TO @db@_worker;
GRANT SELECT,INSERT ON knowledge_workflow_events,ku_documents,ku_proposals TO @db@_worker;
GRANT SELECT ON knowledge_source_registry,role_grants,ku_revocations TO @db@_worker;
GRANT SELECT(principal_id,org_id,status,realm) ON principals TO @db@_worker;
GRANT SELECT ON ku_sources,ku_cursors TO @db@_worker;
GRANT UPDATE(checkpoint,lease_token,lease_until) ON ku_cursors TO @db@_worker;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", db), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

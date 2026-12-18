"""Vetra 4 — release_review."""

from alembic import op
from sqlalchemy import text

revision = "m04"
down_revision = "m03"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("select current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
CREATE TABLE ku_sources(
 source_id text PRIMARY KEY,host text NOT NULL,owner uuid NOT NULL REFERENCES principals,rights_ref text NOT NULL,rights_scope text NOT NULL,
 provider_allowed boolean NOT NULL DEFAULT false,expires_at timestamptz NOT NULL,status text NOT NULL,version bigint NOT NULL DEFAULT 0
);
CREATE TABLE ku_cursors(
 source_id text PRIMARY KEY REFERENCES ku_sources,checkpoint text,lease_token uuid,lease_until timestamptz
);
CREATE TABLE ku_documents(
 document_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),source_id text NOT NULL REFERENCES ku_sources,external_id text NOT NULL,
 revision_hash bytea NOT NULL,fingerprint bytea NOT NULL,redacted_body text,privacy_state text NOT NULL,UNIQUE(source_id,external_id,revision_hash)
);
CREATE TABLE ku_proposals(
 proposal_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),document_id uuid NOT NULL REFERENCES ku_documents,version bigint NOT NULL CHECK(version>=0),
 editor_id uuid NOT NULL REFERENCES principals,reviewer_id uuid REFERENCES principals CHECK(reviewer_id<>editor_id),
 applicability jsonb NOT NULL,contraindications jsonb NOT NULL,evidence_refs jsonb NOT NULL,review_state text NOT NULL
);
CREATE TABLE proposal_tests(
 test_ref uuid PRIMARY KEY DEFAULT gen_random_uuid(),proposal_id uuid NOT NULL REFERENCES ku_proposals,version bigint NOT NULL,
 input_hash bytea NOT NULL,positive boolean NOT NULL,negative boolean NOT NULL,passed boolean NOT NULL,
 CHECK(NOT passed OR (positive AND negative))
);
CREATE TABLE knowledge_base(
 card_id text,version bigint,reason_code text NOT NULL,locale text NOT NULL,approved_text text NOT NULL,
 source_revision uuid NOT NULL REFERENCES ku_documents,expires_at timestamptz NOT NULL,required_codes text[] NOT NULL,excluded_codes text[] NOT NULL,
 aliases text[] NOT NULL DEFAULT '{}',PRIMARY KEY(card_id,version)
);
CREATE TABLE question_bank(
 question_id text,version text,rule_id text NOT NULL,prerequisites jsonb NOT NULL,prompt text NOT NULL,answer_map jsonb NOT NULL,
 PRIMARY KEY(question_id,version)
);
CREATE TABLE release_items(
 release_id uuid REFERENCES ku_releases,card_id text,version bigint NOT NULL,PRIMARY KEY(release_id,card_id),
 FOREIGN KEY(card_id,version) REFERENCES knowledge_base
);
CREATE TABLE ku_revocations(
 event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),target_kind text NOT NULL CHECK(target_kind IN ('RELEASE','SOURCE','CARD')),
 target_id text NOT NULL,reason text NOT NULL,effective_at timestamptz NOT NULL,actor_id uuid NOT NULL REFERENCES principals
);
CREATE INDEX revocation_lookup ON ku_revocations(target_kind,target_id,effective_at);
CREATE TABLE case_reviews(
 review_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),request_id uuid NOT NULL,revision bigint NOT NULL,reviewer_id uuid REFERENCES principals,
 state text NOT NULL CHECK(state IN ('PENDING','ASSIGNED','CLOSED','CANCELLED')),version bigint NOT NULL DEFAULT 0 CHECK(version>=0),
 created_at timestamptz NOT NULL DEFAULT now(),closed_at timestamptz,cancel_reason text,
 FOREIGN KEY(request_id,revision) REFERENCES finalizations ON DELETE CASCADE,
 CHECK(state NOT IN ('ASSIGNED','CLOSED') OR reviewer_id IS NOT NULL),
 CHECK((state IN ('CLOSED','CANCELLED'))=(closed_at IS NOT NULL))
);
CREATE UNIQUE INDEX one_review ON case_reviews(request_id,revision) WHERE state<>'CANCELLED';
CREATE INDEX my_reviews ON case_reviews(reviewer_id,state,created_at);
CREATE TABLE review_outcomes(
 review_id uuid PRIMARY KEY REFERENCES case_reviews ON DELETE CASCADE,outcome text NOT NULL CHECK(outcome IN ('AGREE','FLAG_ERROR','INSUFFICIENT')),
 reason text NOT NULL CHECK(reason IN ('VERIFY_SOURCE','MISSING_SIGNAL','WRONG_CONTEXT','SECRET_REQUEST','PAYMENT_REQUEST')),
 resolved_at timestamptz NOT NULL DEFAULT now()
);
-- Reserved schema only. No provider credentials, prompts or execution privileges.
CREATE TABLE explanation_calls(
 request_id uuid,purpose text CHECK(purpose='EXPLAIN'),revision bigint NOT NULL,reserved_at timestamptz NOT NULL,
 status text NOT NULL,grounded boolean,elapsed_ms int CHECK(elapsed_ms>=0),PRIMARY KEY(request_id,purpose),
 FOREIGN KEY(request_id,revision) REFERENCES decision_snapshots ON DELETE CASCADE
);
GRANT SELECT ON ku_revocations,release_items,knowledge_base,ku_documents,ku_sources,question_bank TO @db@_app;
GRANT SELECT,INSERT,UPDATE ON case_reviews TO @db@_app;
GRANT SELECT,INSERT ON review_outcomes TO @db@_app;
REVOKE UPDATE ON analysis_requests FROM @db@_worker,@db@_app;
GRANT UPDATE(state,version,reason_code) ON analysis_requests TO @db@_worker;
GRANT UPDATE(state,version,deleted_at) ON analysis_requests TO @db@_app;
REVOKE UPDATE ON auth_sessions FROM @db@_app;
GRANT UPDATE(revoked_at) ON auth_sessions TO @db@_app;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

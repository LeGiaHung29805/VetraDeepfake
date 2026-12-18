"""Vetra 3 — context."""

from alembic import op
from sqlalchemy import text

revision = "m03"
down_revision = "m02"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("select current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
CREATE TABLE content_events(
 request_id uuid REFERENCES analysis_requests ON DELETE CASCADE,event_id uuid DEFAULT gen_random_uuid(),source text NOT NULL CHECK(source IN ('ASR','OCR','MANUAL')),
 actor_code text,target_code text,label text NOT NULL,polarity text NOT NULL CHECK(polarity IN ('DIRECT','NEGATED','QUOTED','UNCERTAIN')),
 confidence double precision CHECK(confidence BETWEEN 0 AND 1),start_ms int,end_ms int,extractor_version text NOT NULL,conflict_group uuid,alias_card_version text,
 PRIMARY KEY(request_id,event_id),CHECK((source='MANUAL' AND start_ms IS NULL AND end_ms IS NULL) OR
 (start_ms IS NOT NULL AND end_ms IS NOT NULL AND 0<=start_ms AND start_ms<end_ms AND end_ms<=30000))
);
CREATE INDEX event_time ON content_events(request_id,start_ms,event_id);
CREATE TABLE event_evidence(
 request_id uuid,event_id uuid,evidence_id uuid,PRIMARY KEY(request_id,event_id,evidence_id),
 FOREIGN KEY(request_id,event_id) REFERENCES content_events ON DELETE CASCADE,
 FOREIGN KEY(request_id,evidence_id) REFERENCES evidence_items ON DELETE CASCADE
);
CREATE TABLE verification_sessions(
 session_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),request_id uuid UNIQUE NOT NULL REFERENCES p1_assessments ON DELETE CASCADE,
 state text NOT NULL CHECK(state IN ('ACTIVE','EARLY_STOPPED','COMPLETED','EXPIRED')),
 version bigint NOT NULL DEFAULT 0 CHECK(version>=0),asked_count int NOT NULL DEFAULT 0 CHECK(asked_count BETWEEN 0 AND 3),
 stopped_at timestamptz,current_revision bigint NOT NULL,expires_at timestamptz NOT NULL,created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(request_id,session_id)
);
CREATE TABLE decision_snapshots(
 request_id uuid REFERENCES p1_assessments ON DELETE CASCADE,revision bigint CHECK(revision>=1),
 parent_revision bigint,session_id uuid,session_version bigint CHECK(session_version>=0),
 action text NOT NULL CHECK(action IN ('PAUSE','VERIFY','NO_MATCH','INSUFFICIENT')),
 reason_codes text[] NOT NULL DEFAULT '{}',policy_version text NOT NULL,hit text,card_id text,card_version bigint,
 trigger text NOT NULL,created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(request_id,revision),
 CHECK((revision=1 AND parent_revision IS NULL) OR (revision>1 AND parent_revision IS NOT NULL AND parent_revision=revision-1)),
 FOREIGN KEY(request_id,parent_revision) REFERENCES decision_snapshots DEFERRABLE INITIALLY DEFERRED,
 FOREIGN KEY(request_id,session_id) REFERENCES verification_sessions(request_id,session_id) DEFERRABLE INITIALLY DEFERRED
);
ALTER TABLE verification_sessions ADD FOREIGN KEY(request_id,current_revision) REFERENCES decision_snapshots DEFERRABLE INITIALLY DEFERRED;
CREATE TABLE verification_turns(
 request_id uuid,session_id uuid,turn_id uuid DEFAULT gen_random_uuid(),client_event_id text NOT NULL,op text NOT NULL
 CHECK(op IN ('propose','confirm','reject','quick','retract','skip','stop','finalize','reopen')),
 payload_mac bytea NOT NULL,question_id text,status text NOT NULL,supersedes_id uuid,version_after bigint NOT NULL CHECK(version_after>0),
 result_revision bigint NOT NULL,receipt_id uuid UNIQUE NOT NULL DEFAULT gen_random_uuid(),result_id uuid,
 created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(request_id,session_id,turn_id),
 UNIQUE(session_id,client_event_id),UNIQUE(session_id,version_after),
 FOREIGN KEY(request_id,session_id) REFERENCES verification_sessions(request_id,session_id) ON DELETE CASCADE,
 FOREIGN KEY(request_id,session_id,supersedes_id) REFERENCES verification_turns,
 FOREIGN KEY(request_id,result_revision) REFERENCES decision_snapshots DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE asked_questions(
 request_id uuid,session_id uuid,question_id text,ordinal int NOT NULL CHECK(ordinal BETWEEN 1 AND 3),
 question_bank_version text NOT NULL,intent_code text NOT NULL,reason_code text NOT NULL,issued_version bigint NOT NULL,
 answered_turn_id uuid,closed_version bigint,close_reason text,
 PRIMARY KEY(request_id,session_id,question_id),UNIQUE(session_id,ordinal),UNIQUE(session_id,intent_code),
 FOREIGN KEY(request_id,session_id) REFERENCES verification_sessions(request_id,session_id) ON DELETE CASCADE,
 FOREIGN KEY(request_id,session_id,answered_turn_id) REFERENCES verification_turns
);
CREATE UNIQUE INDEX pending_question ON asked_questions(session_id) WHERE closed_version IS NULL;
ALTER TABLE verification_turns ADD FOREIGN KEY(request_id,session_id,question_id) REFERENCES asked_questions DEFERRABLE INITIALLY DEFERRED;
CREATE TABLE fact_proposals(
 request_id uuid,session_id uuid,proposal_id uuid,source_turn_id uuid NOT NULL,codes jsonb NOT NULL CHECK(jsonb_typeof(codes)='object'),
 state text NOT NULL CHECK(state IN ('PENDING','CONFIRMED','REJECTED','EXPIRED')),resolved_turn_id uuid,
 PRIMARY KEY(request_id,session_id,proposal_id),
 FOREIGN KEY(request_id,session_id,source_turn_id) REFERENCES verification_turns ON DELETE CASCADE,
 FOREIGN KEY(request_id,session_id,resolved_turn_id) REFERENCES verification_turns
);
CREATE UNIQUE INDEX pending_proposal ON fact_proposals(session_id) WHERE state='PENDING';
CREATE TABLE fact_versions(
 request_id uuid,fact_id uuid DEFAULT gen_random_uuid(),session_id uuid NOT NULL,turn_id uuid NOT NULL,fact_code text NOT NULL,
 value text NOT NULL CHECK(value IN ('YES','NO','UNKNOWN')),source text NOT NULL DEFAULT 'SELF_REPORT' CHECK(source='SELF_REPORT'),
 proposal_id uuid,previous_fact_id uuid,effective_from bigint NOT NULL CHECK(effective_from>0),effective_until bigint CHECK(effective_until>effective_from),
 PRIMARY KEY(request_id,fact_id),FOREIGN KEY(request_id,session_id,turn_id) REFERENCES verification_turns ON DELETE CASCADE,
 FOREIGN KEY(request_id,session_id,proposal_id) REFERENCES fact_proposals,
 FOREIGN KEY(request_id,previous_fact_id) REFERENCES fact_versions
);
CREATE UNIQUE INDEX live_fact ON fact_versions(request_id,fact_code) WHERE effective_until IS NULL;
CREATE TABLE fact_dependencies(
 request_id uuid,parent_fact_id uuid,child_fact_id uuid,CHECK(parent_fact_id<>child_fact_id),
 PRIMARY KEY(request_id,parent_fact_id,child_fact_id),
 FOREIGN KEY(request_id,parent_fact_id) REFERENCES fact_versions ON DELETE CASCADE,
 FOREIGN KEY(request_id,child_fact_id) REFERENCES fact_versions ON DELETE CASCADE
);
CREATE TABLE decision_facts(
 request_id uuid,revision bigint,fact_id uuid, PRIMARY KEY(request_id,revision,fact_id),
 FOREIGN KEY(request_id,revision) REFERENCES decision_snapshots ON DELETE CASCADE,
 FOREIGN KEY(request_id,fact_id) REFERENCES fact_versions ON DELETE CASCADE
);
CREATE TABLE decision_events(
 request_id uuid,revision bigint,event_id uuid, PRIMARY KEY(request_id,revision,event_id),
 FOREIGN KEY(request_id,revision) REFERENCES decision_snapshots ON DELETE CASCADE,
 FOREIGN KEY(request_id,event_id) REFERENCES content_events ON DELETE CASCADE
);
CREATE TABLE decision_evidence(
 request_id uuid,revision bigint,evidence_id uuid, PRIMARY KEY(request_id,revision,evidence_id),
 FOREIGN KEY(request_id,revision) REFERENCES decision_snapshots ON DELETE CASCADE,
 FOREIGN KEY(request_id,evidence_id) REFERENCES evidence_items ON DELETE CASCADE
);
CREATE TABLE finalizations(
 request_id uuid,revision bigint,session_id uuid NOT NULL,turn_id uuid NOT NULL,finalized_at timestamptz NOT NULL DEFAULT now(),
 include_explanation boolean NOT NULL,share_codes boolean NOT NULL,method text NOT NULL,receipt_id uuid UNIQUE NOT NULL,
 PRIMARY KEY(request_id,revision), FOREIGN KEY(request_id,revision) REFERENCES decision_snapshots ON DELETE CASCADE,
 FOREIGN KEY(request_id,session_id,turn_id) REFERENCES verification_turns ON DELETE CASCADE
);
CREATE TABLE consent_heads(
 request_id uuid PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,version bigint NOT NULL DEFAULT 0 CHECK(version>=0)
);
CREATE TABLE consent_receipts(
 receipt_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), request_id uuid NOT NULL REFERENCES consent_heads ON DELETE CASCADE,
 version bigint NOT NULL,scope text NOT NULL CHECK(scope IN ('media','chat','training','share_codes')),enabled boolean NOT NULL,
 notice_version text NOT NULL,changed_at timestamptz NOT NULL DEFAULT now(),actor_id uuid NOT NULL REFERENCES principals,
 operation_id uuid NOT NULL,UNIQUE(request_id,version,scope),UNIQUE(request_id,receipt_id),UNIQUE(request_id,scope,receipt_id,enabled)
);
CREATE TABLE consent_scopes(
 request_id uuid REFERENCES consent_heads ON DELETE CASCADE,scope text,enabled boolean NOT NULL,last_receipt_id uuid NOT NULL,
 PRIMARY KEY(request_id,scope),FOREIGN KEY(request_id,scope,last_receipt_id,enabled)
 REFERENCES consent_receipts(request_id,scope,receipt_id,enabled)
);
CREATE TABLE feedback_events(
 event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),request_id uuid NOT NULL,revision bigint NOT NULL,target text NOT NULL,
 reason text NOT NULL,evidence_id uuid,consent_ref uuid,review_state text NOT NULL,version bigint NOT NULL DEFAULT 0,
 expires_at timestamptz NOT NULL,FOREIGN KEY(request_id,revision) REFERENCES decision_snapshots ON DELETE CASCADE,
 FOREIGN KEY(request_id,evidence_id) REFERENCES evidence_items,FOREIGN KEY(request_id,consent_ref) REFERENCES consent_receipts(request_id,receipt_id)
);
CREATE TABLE topic_contributions(
 request_id uuid PRIMARY KEY,revision bigint NOT NULL,receipt_id uuid NOT NULL,topic_code text NOT NULL,evidence_group text NOT NULL,
 release_id uuid REFERENCES ku_releases,eligibility_version bigint NOT NULL,dictionary_version text NOT NULL,
 FOREIGN KEY(request_id,revision) REFERENCES finalizations ON DELETE CASCADE,
 FOREIGN KEY(request_id,receipt_id) REFERENCES consent_receipts(request_id,receipt_id)
);
CREATE TABLE kb_candidates(
 candidate_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),topic_code text NOT NULL,evidence_group text NOT NULL,
 dictionary_version text NOT NULL,count int NOT NULL CHECK(count>=0),intake_state text NOT NULL DEFAULT 'NEW',
 screened_by uuid REFERENCES principals,UNIQUE(topic_code,evidence_group,dictionary_version)
);
GRANT SELECT,INSERT ON content_events,event_evidence,verification_turns,decision_snapshots,decision_facts,decision_events,decision_evidence,
 finalizations,consent_receipts,feedback_events,fact_dependencies TO @db@_app;
GRANT SELECT,INSERT,UPDATE ON verification_sessions,asked_questions,fact_proposals,consent_heads,consent_scopes TO @db@_app;
GRANT SELECT,INSERT,UPDATE(effective_until) ON fact_versions TO @db@_app;
GRANT SELECT,INSERT,UPDATE,DELETE ON topic_contributions,kb_candidates TO @db@_app;
GRANT SELECT,DELETE ON topic_contributions TO @db@_purge;
GRANT SELECT,UPDATE,DELETE ON kb_candidates TO @db@_purge;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

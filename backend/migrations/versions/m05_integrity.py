"""Vetra 5 — integrity."""

from alembic import op
from sqlalchemy import text

revision = "m05"
down_revision = "m04"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("select current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
-- No role escalation via registration. Personnel are provisioned by the database owner.
ALTER TABLE principals ALTER COLUMN realm SET DEFAULT 'USER';
REVOKE INSERT(realm) ON principals FROM @db@_app;
ALTER TABLE analysis_requests ADD COLUMN owner_realm text GENERATED ALWAYS AS ('USER'::text) STORED;
ALTER TABLE analysis_requests ADD FOREIGN KEY(owner_id,owner_realm) REFERENCES principals(principal_id,realm);
ALTER TABLE consent_receipts ADD CONSTRAINT positive_version CHECK(version>0);
ALTER TABLE analysis_requests ADD UNIQUE(request_id,owner_id);
ALTER TABLE consent_receipts ADD FOREIGN KEY(request_id,actor_id) REFERENCES analysis_requests(request_id,owner_id) ON DELETE CASCADE;
CREATE TABLE erased_intents(
 actor_key_mac bytea NOT NULL,key_digest bytea NOT NULL,expires_at timestamptz NOT NULL,
 PRIMARY KEY(actor_key_mac,key_digest)
);
GRANT SELECT,INSERT ON erased_intents TO @db@_app;
GRANT SELECT,DELETE ON erased_intents TO @db@_purge;
GRANT SELECT ON media_assets TO @db@_purge;
GRANT SELECT ON audit_and_orchestration_logs TO @db@_app;
GRANT SELECT ON model_predictions TO @db@_app;
GRANT SELECT ON verification_sessions,consent_scopes,ku_pins TO @db@_purge;
GRANT UPDATE(state) ON verification_sessions TO @db@_purge;
GRANT UPDATE(state) ON fact_proposals TO @db@_purge;
GRANT SELECT ON fact_proposals TO @db@_purge;
GRANT SELECT,UPDATE ON case_reviews TO @db@_purge;
CREATE INDEX asset_object ON media_assets(request_id,expires_at) WHERE purge_state='LIVE';
CREATE INDEX session_expiry ON verification_sessions(expires_at);
CREATE INDEX outbox_aggregate ON outbox_events(aggregate_id);
CREATE INDEX audit_request ON audit_and_orchestration_logs(request_ref);
CREATE INDEX contributions_group ON topic_contributions(topic_code,evidence_group,dictionary_version);

CREATE FUNCTION enforce_fact_history() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='UPDATE' AND (OLD.effective_until IS NOT NULL OR NEW.effective_until IS NULL) THEN
    RAISE EXCEPTION 'Closed fact' USING ERRCODE='23514';
 END IF;
 PERFORM 1 FROM verification_sessions WHERE session_id=NEW.session_id FOR UPDATE;
 IF NOT EXISTS(SELECT 1 FROM verification_turns WHERE request_id=NEW.request_id AND turn_id=NEW.turn_id
   AND session_id=NEW.session_id AND op IN ('quick','confirm') AND version_after=NEW.effective_from) OR EXISTS(
   SELECT 1 FROM fact_versions WHERE request_id=NEW.request_id AND fact_code=NEW.fact_code AND fact_id<>NEW.fact_id
   AND int8range(effective_from,effective_until) && int8range(NEW.effective_from,NEW.effective_until)) THEN
    RAISE EXCEPTION 'Invalid fact history' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER validate_fact BEFORE INSERT OR UPDATE ON fact_versions FOR EACH ROW EXECUTE FUNCTION enforce_fact_history();
CREATE FUNCTION enforce_dependency() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM fact_versions a JOIN fact_versions b USING(request_id)
 WHERE a.request_id=NEW.request_id AND a.fact_id=NEW.parent_fact_id AND b.fact_id=NEW.child_fact_id
 AND a.effective_from<b.effective_from AND a.effective_until IS NULL) THEN
   RAISE EXCEPTION 'Parent must precede child' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER dependency_order BEFORE INSERT ON fact_dependencies FOR EACH ROW EXECUTE FUNCTION enforce_dependency();
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

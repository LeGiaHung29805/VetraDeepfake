"""Vetra 6 — lifecycle."""

from alembic import op
from sqlalchemy import text

revision = "m06"
down_revision = "m05"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("select current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
-- Reject late writes even when an old worker bypasses the service's lease check.
CREATE FUNCTION require_live_request() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE current_case analysis_requests;
BEGIN
 SELECT * INTO current_case FROM analysis_requests WHERE request_id=NEW.request_id
   AND deleted_at IS NULL AND expires_at>clock_timestamp() FOR SHARE;
 IF NOT FOUND THEN
    RAISE EXCEPTION 'Case unavailable' USING ERRCODE='23514';
 END IF;
 IF TG_TABLE_NAME='media_assets' THEN
    IF NEW.expires_at>current_case.created_at+(SELECT media_ttl FROM retention_policies
       WHERE retention_policy_id=current_case.retention_policy_id) OR NEW.expires_at>current_case.expires_at THEN
       RAISE EXCEPTION 'Asset lifetime exceeds policy' USING ERRCODE='23514';
    END IF;
 ELSIF TG_TABLE_NAME='verification_sessions' THEN
    IF NEW.expires_at>current_case.expires_at OR current_case.state<>'COMPLETED' THEN
       RAISE EXCEPTION 'Session unavailable' USING ERRCODE='23514';
    END IF;
 ELSIF TG_TABLE_NAME='p1_assessments' THEN
    IF current_case.state<>'RUNNING' OR current_case.deadline<=clock_timestamp() THEN
       RAISE EXCEPTION 'Job is not running' USING ERRCODE='23514';
    END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER guard_assets BEFORE INSERT ON media_assets FOR EACH ROW EXECUTE FUNCTION require_live_request();
CREATE TRIGGER guard_p1 BEFORE INSERT ON p1_assessments FOR EACH ROW EXECUTE FUNCTION require_live_request();
CREATE TRIGGER guard_sessions BEFORE INSERT ON verification_sessions FOR EACH ROW EXECUTE FUNCTION require_live_request();
CREATE TRIGGER guard_consent BEFORE INSERT ON consent_receipts FOR EACH ROW EXECUTE FUNCTION require_live_request();
CREATE TRIGGER guard_reviews BEFORE INSERT ON case_reviews FOR EACH ROW EXECUTE FUNCTION require_live_request();
CREATE TRIGGER guard_evidence BEFORE INSERT ON evidence_items FOR EACH ROW EXECUTE FUNCTION require_live_request();

CREATE FUNCTION require_shared_finalization() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NOT EXISTS(
 SELECT 1 FROM consent_scopes s JOIN finalizations f USING(request_id)
 WHERE s.request_id=NEW.request_id AND f.revision=NEW.revision AND f.share_codes
 AND s.scope='share_codes' AND s.enabled AND s.last_receipt_id=NEW.receipt_id
 ) THEN
    RAISE EXCEPTION 'No current grant' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER guard_contribution BEFORE INSERT OR UPDATE ON topic_contributions
 FOR EACH ROW EXECUTE FUNCTION require_shared_finalization();
CREATE INDEX pending_cleanup ON deletion_inventory(request_id,deletion_id);
CREATE INDEX stored_grants ON consent_receipts(request_id,version DESC);
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

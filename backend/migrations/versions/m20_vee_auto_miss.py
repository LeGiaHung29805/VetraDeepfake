"""Extend the existing one-use budget without converting pilot or V2 sessions."""

from alembic import op

revision = "m20"
down_revision = "m19"
branch_labels = None
depends_on = None


def upgrade():
    c = op.get_bind()
    db = c.exec_driver_sql("SELECT current_database()").scalar_one()
    if db not in {"vetra_test", "vetra"}:
        raise RuntimeError("Unexpected database")
    c.exec_driver_sql(
        """
        ALTER TABLE vee_explain_attempts
            DROP CONSTRAINT vee_explain_attempts_fixture_check,
            ADD CONSTRAINT vee_explain_attempts_fixture_check
                CHECK (fixture IN ('EXPLAIN_PAY_V1', 'AUTO_MISS')),
            ADD COLUMN received_at timestamptz,
            ADD CHECK (received_at IS NULL OR dispatched_at IS NOT NULL);
        GRANT UPDATE(received_at) ON vee_explain_attempts TO @db@_app;
        CREATE TABLE vee_explain_withdrawals (
            request_id uuid PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
            withdrawn_at timestamptz NOT NULL DEFAULT clock_timestamp()
        );
        CREATE TRIGGER guard_vee_withdrawal BEFORE INSERT ON vee_explain_withdrawals
            FOR EACH ROW EXECUTE FUNCTION require_live_request();
        GRANT SELECT,INSERT ON vee_explain_withdrawals TO @db@_app;
        """.replace("@db@", db),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration. Use a compatible reader.")

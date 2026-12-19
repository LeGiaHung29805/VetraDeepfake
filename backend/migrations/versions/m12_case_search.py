"""006 US2: expiring, bounded investigation membership snapshots."""

from alembic import op
from sqlalchemy import text

revision = "m12"
down_revision = "m11"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = r"""
CREATE TABLE investigation_snapshots(
 snapshot_id uuid PRIMARY KEY,org_id uuid NOT NULL,principal_id uuid NOT NULL,
 purpose text NOT NULL CHECK(purpose='operator-cases-v1'),filter_mac bytea NOT NULL CHECK(octet_length(filter_mac)=32),
 role_mac bytea NOT NULL CHECK(octet_length(role_mac)=32),page_size int NOT NULL CHECK(page_size BETWEEN 1 AND 100),
 created_at timestamptz NOT NULL,expires_at timestamptz NOT NULL
 CHECK(expires_at>=created_at AND expires_at<=created_at+interval '10 minutes'),
 FOREIGN KEY(org_id,principal_id) REFERENCES principals(org_id,principal_id) ON DELETE CASCADE
);
CREATE INDEX investigation_snapshot_expiry ON investigation_snapshots(expires_at,snapshot_id);
CREATE INDEX investigation_snapshot_actor ON investigation_snapshots(principal_id,expires_at);
CREATE TABLE investigation_snapshot_items(
 snapshot_id uuid NOT NULL REFERENCES investigation_snapshots ON DELETE CASCADE,
 request_id uuid NOT NULL REFERENCES analysis_requests ON DELETE CASCADE,
 owner_id uuid NOT NULL REFERENCES principals ON DELETE CASCADE,opened_at timestamptz NOT NULL,
 PRIMARY KEY(snapshot_id,opened_at,request_id),UNIQUE(snapshot_id,request_id)
);
CREATE INDEX investigation_snapshot_request ON investigation_snapshot_items(request_id);
CREATE INDEX investigation_snapshot_owner ON investigation_snapshot_items(owner_id);
GRANT SELECT,INSERT,DELETE ON investigation_snapshots TO @db@_app;
GRANT SELECT,INSERT ON investigation_snapshot_items TO @db@_app;
GRANT SELECT,DELETE ON investigation_snapshots,investigation_snapshot_items TO @db@_purge;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError(
        "Forward-only migration. Restore a verified backup or use a compatible reader."
    )

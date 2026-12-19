"""003 US3: immutable, organization-scoped manual release manifests and heads."""

from alembic import op
from sqlalchemy import text

revision = "m09"
down_revision = "m08"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in ("vetra", "vetra_test"):
        raise RuntimeError("Unexpected database")
    ddl = """
CREATE TABLE manual_release_manifests(
 release_id uuid PRIMARY KEY REFERENCES ku_releases,org_id uuid NOT NULL REFERENCES organizations,
 format_version text NOT NULL CHECK(format_version='manual-v1'),payload jsonb NOT NULL,
 publisher_id uuid NOT NULL REFERENCES principals,created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,UNIQUE(org_id,release_id),
 CHECK(jsonb_typeof(payload)='object' AND octet_length(payload::text)<=262144),CHECK(expires_at>created_at)
);
CREATE INDEX manual_release_history ON manual_release_manifests(org_id,created_at DESC,release_id);
CREATE TABLE manual_release_heads(
 org_id uuid REFERENCES organizations,environment text CHECK(environment='fixture'),locale text CHECK(locale='vi'),
 release_id uuid NOT NULL,version bigint NOT NULL DEFAULT 0 CHECK(version>=0),
 PRIMARY KEY(org_id,environment,locale),FOREIGN KEY(org_id,release_id) REFERENCES manual_release_manifests(org_id,release_id)
);
GRANT SELECT ON manual_release_manifests,manual_release_heads TO @db@_app;
"""
    op.get_bind().exec_driver_sql(
        ddl.replace("@db@", database), execution_options={"no_parameters": True}
    )


def downgrade():
    raise RuntimeError("Forward-only. Restore a verified backup or use a compatible reader.")

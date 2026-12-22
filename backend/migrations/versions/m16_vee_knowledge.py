"""Agent 005 authorized releases, independent review and an audited active head."""

from alembic import op
from sqlalchemy import text

revision = "m16"
down_revision = "m15"
branch_labels = None
depends_on = None


def upgrade():
    database = op.get_bind().scalar(text("SELECT current_database()"))
    if database not in {"vetra", "vetra_test"}:
        raise RuntimeError("Unexpected database")
    op.get_bind().exec_driver_sql(
        """
CREATE TABLE vee_kb_releases (
 release_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 org_id uuid NOT NULL REFERENCES organizations,
 editor_id uuid NOT NULL,
 environment text NOT NULL CHECK(environment IN ('fixture','research')),
 digest bytea NOT NULL CHECK(octet_length(digest)=32),
 payload jsonb NOT NULL CHECK(jsonb_typeof(payload)='object' AND octet_length(payload::text)<=65536),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 FOREIGN KEY(org_id,editor_id) REFERENCES principals(org_id,principal_id),
 UNIQUE(org_id,release_id),
 UNIQUE(org_id,environment,release_id),
 UNIQUE(org_id,digest)
);
CREATE TABLE vee_kb_reviews (
 org_id uuid NOT NULL,
 release_id uuid PRIMARY KEY,
 reviewer_id uuid NOT NULL,
 review_ref text NOT NULL CHECK(length(review_ref) BETWEEN 1 AND 160),
 reviewed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 FOREIGN KEY(org_id,release_id) REFERENCES vee_kb_releases(org_id,release_id),
 FOREIGN KEY(org_id,reviewer_id) REFERENCES principals(org_id,principal_id)
);
CREATE TABLE vee_kb_heads (
 org_id uuid NOT NULL,
 environment text NOT NULL,
 release_id uuid NOT NULL,
 version bigint NOT NULL CHECK(version>=1),
 PRIMARY KEY(org_id,environment),
 FOREIGN KEY(org_id,environment,release_id)
  REFERENCES vee_kb_releases(org_id,environment,release_id)
);
CREATE TABLE vee_kb_activations (
 org_id uuid NOT NULL,
 environment text NOT NULL,
 version bigint NOT NULL CHECK(version>=1),
 release_id uuid NOT NULL,
 publisher_id uuid NOT NULL,
 activated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(org_id,environment,version),
 FOREIGN KEY(org_id,environment,release_id)
  REFERENCES vee_kb_releases(org_id,environment,release_id),
 FOREIGN KEY(org_id,publisher_id) REFERENCES principals(org_id,principal_id)
);
CREATE INDEX vee_kb_release_activations ON vee_kb_activations(org_id,release_id);
GRANT SELECT,INSERT ON vee_kb_releases,vee_kb_reviews,vee_kb_activations,vee_kb_heads TO @db@_app;
GRANT UPDATE(release_id,version) ON vee_kb_heads TO @db@_app;
""".replace("@db@", database),
        execution_options={"no_parameters": True},
    )


def downgrade():
    raise RuntimeError("Forward-only migration; restore a verified backup")

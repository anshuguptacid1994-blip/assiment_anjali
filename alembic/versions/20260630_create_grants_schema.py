from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20260630_create_grants_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS grants_svc")
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        schema="grants_svc",
    )
    op.create_table(
        "documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        schema="grants_svc",
    )
    op.create_table(
        "grants",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_by_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("grantee_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("permission", sa.String(length=20), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_revoked", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["created_by_id"], ["grants_svc.users.id"]),
        sa.ForeignKeyConstraint(["grantee_id"], ["grants_svc.users.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["grants_svc.documents.id"]),
        sa.UniqueConstraint("grantee_id", "document_id", "is_revoked", name="uq_active_grant_per_pair"),
        schema="grants_svc",
    )


def downgrade() -> None:
    op.drop_table("grants", schema="grants_svc")
    op.drop_table("documents", schema="grants_svc")
    op.drop_table("users", schema="grants_svc")
    op.execute("DROP SCHEMA IF EXISTS grants_svc")

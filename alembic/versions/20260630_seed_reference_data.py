from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20260630_seed_reference_data"
down_revision = "20260630_create_grants_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    INSERT INTO grants_svc.users (id, name) VALUES
        ('11111111-1111-1111-1111-111111111111', 'Alice'),
        ('22222222-2222-2222-2222-222222222222', 'Bob'),
        ('33333333-3333-3333-3333-333333333333', 'Carol')
    ON CONFLICT (id) DO NOTHING;
    """)
    op.execute("""
    INSERT INTO grants_svc.documents (id, title) VALUES
        ('44444444-4444-4444-4444-444444444444', 'Q1 Report'),
        ('55555555-5555-5555-5555-555555555555', 'Product Roadmap'),
        ('66666666-6666-6666-6666-666666666666', 'Budget 2026')
    ON CONFLICT (id) DO NOTHING;
    """)


def downgrade() -> None:
    op.execute("DELETE FROM grants_svc.documents WHERE id IN ('44444444-4444-4444-4444-444444444444', '55555555-5555-5555-5555-555555555555', '66666666-6666-6666-6666-666666666666')")
    op.execute("DELETE FROM grants_svc.users WHERE id IN ('11111111-1111-1111-1111-111111111111', '22222222-2222-2222-2222-222222222222', '33333333-3333-3333-3333-333333333333')")

"""The document that a saved conversation started with, and whose answer a summary is."""

import sqlalchemy as sa
from alembic import op

revision = "f42b8d19a7c6"
down_revision = "d3f81b6c4e27"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "document_texts",
        sa.Column("item_id", sa.String(), sa.ForeignKey("content_items.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("digest", sa.String(), primary_key=True),
        sa.Column("text", sa.Text(), nullable=False),
    )
    op.add_column("document_summaries", sa.Column("request_id", sa.String()))
    op.add_column("document_summaries", sa.Column("recipient", sa.String()))


def downgrade() -> None:
    op.drop_column("document_summaries", "recipient")
    op.drop_column("document_summaries", "request_id")
    op.drop_table("document_texts")

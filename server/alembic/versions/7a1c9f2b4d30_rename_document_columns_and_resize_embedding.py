"""rename document columns and resize chunk embeddings

Revision ID: 7a1c9f2b4d30
Revises: 6e804052ca21
Create Date: 2026-12-27 15:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7a1c9f2b4d30"
down_revision: Union[str, Sequence[str], None] = "6e804052ca21"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "documents",
        "original_filename",
        new_column_name="original_name",
        existing_type=sa.String(),
        existing_nullable=False,
    )
    op.alter_column(
        "documents",
        "stored_filename",
        new_column_name="stored_name",
        existing_type=sa.String(),
        existing_nullable=False,
    )
    # Embeddings were resized from 1536 to 768 dimensions (bge-base-en-v1.5).
    # Existing chunks cannot be reinterpreted at the new size, so clear them.
    op.execute("DELETE FROM chunks")
    op.execute("ALTER TABLE chunks ALTER COLUMN embedding TYPE vector(768)")


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "documents",
        "original_name",
        new_column_name="original_filename",
        existing_type=sa.String(),
        existing_nullable=False,
    )
    op.alter_column(
        "documents",
        "stored_name",
        new_column_name="stored_filename",
        existing_type=sa.String(),
        existing_nullable=False,
    )
    op.execute("ALTER TABLE chunks ALTER COLUMN embedding TYPE vector(1536)")

"""init_schema

Revision ID: abcc04d8969b
Revises: f733c6cef118
Create Date: 2025-12-31 14:12:53.401221

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "abcc04d8969b"
down_revision: Union[str, Sequence[str], None] = "f733c6cef118"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "resumes",
        sa.Column("id", sa.UUID, primary_key=True, nullable=False),
        sa.Column(
            "user_id",
            sa.UUID,
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime, server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at",
            sa.DateTime,
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        ),
    )

    op.create_table(
        "personal_details",
        sa.Column("id", sa.UUID, primary_key=True, nullable=False),
        sa.Column(
            "resume_id",
            sa.UUID,
            sa.ForeignKey("resumes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("job_title", sa.String(length=100), nullable=True),
        sa.Column("full_name", sa.String(length=100), nullable=True),
        sa.Column("email", sa.String(length=120), nullable=True),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("address", sa.String(length=200), nullable=True),
        sa.Column("date_of_birth", sa.Date, nullable=True),
        sa.Column("nationality", sa.String(length=50), nullable=True),
    )

    op.create_table(
        'employments',
        sa.Column('id', sa.UUID, primary_key=True, nullable=False),
        sa.Column(
            'resume_id',
            sa.UUID,
            sa.ForeignKey('resumes.id', ondelete='CASCADE'),
            nullable=False,
        ),
        sa.Column('order', sa.Integer, nullable=False),
        sa.Column('job_title', sa.String(length=100), nullable=True),
        sa.Column('employer', sa.String(length=100), nullable=True),
        sa.Column('start_date', sa.Date, nullable=True),
        sa.Column('end_date', sa.Date, nullable=True),
        sa.Column('location', sa.String(length=100), nullable=True),
        sa.Column('description', sa.Text, nullable=True),
    )
    
    op.create_table(
        'educations',
        sa.Column('id', sa.UUID, primary_key=True, nullable=False),
        sa.Column(
            'resume_id',
            sa.UUID,
            sa.ForeignKey('resumes.id', ondelete='CASCADE'),
            nullable=False,
        ),
        sa.Column('order', sa.Integer, nullable=False),
        sa.Column('degree', sa.String(length=100), nullable=True),
        sa.Column('institution', sa.String(length=100), nullable=True),
        sa.Column('start_date', sa.Date, nullable=True),
        sa.Column('end_date', sa.Date, nullable=True),
        sa.Column('location', sa.String(length=100), nullable=True),
        sa.Column('description', sa.Text, nullable=True),
    )
    
    op.create_table(
        'skills',
        sa.Column('id', sa.UUID, primary_key=True, nullable=False),
        sa.Column(
            'resume_id',
            sa.UUID,
            sa.ForeignKey('resumes.id', ondelete='CASCADE'),
            nullable=False,
        ),
        sa.Column('order', sa.Integer, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=True),
        sa.Column('proficiency', sa.String(length=50), nullable=True),
    )
    
    op.create_table(
        'summaries',
        sa.Column('id', sa.UUID, primary_key=True, nullable=False),
        sa.Column(
            'resume_id',
            sa.UUID,
            sa.ForeignKey('resumes.id', ondelete='CASCADE'),
            nullable=False,
        ),
        sa.Column('content', sa.Text, nullable=True),
    )

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("resumes")
    op.drop_table("personal_details")
    op.drop_table('employments')
    op.drop_table('educations')
    op.drop_table('skills')
    op.drop_table('summaries')

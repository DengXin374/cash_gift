"""Initial database schema

Revision ID: 001
Revises: 
Create Date: 2025-11-29 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create initial database schema."""
    
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('openid', sa.String(64), nullable=False),
        sa.Column('unionid', sa.String(64), nullable=True),
        sa.Column('nickname', sa.String(64), nullable=True),
        sa.Column('avatar_url', sa.String(512), nullable=True),
        sa.Column('mobile', sa.String(20), nullable=True),
        sa.Column('status', sa.SmallInteger(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('openid')
    )
    op.create_index('ix_users_openid', 'users', ['openid'], unique=True)
    
    # Create contacts table
    op.create_table(
        'contacts',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('name', sa.String(64), nullable=False),
        sa.Column('relation_type', sa.String(32), nullable=True),
        sa.Column('phone', sa.String(20), nullable=True),
        sa.Column('note', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'name', name='uq_contacts_user_name')
    )
    op.create_index('idx_contacts_user_id', 'contacts', ['user_id'])

    # Create ledger_records table
    op.create_table(
        'ledger_records',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('contact_id', sa.BigInteger(), nullable=True),
        sa.Column('direction', sa.SmallInteger(), nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('event_type', sa.String(32), nullable=False),
        sa.Column('event_date', sa.Date(), nullable=False),
        sa.Column('channel', sa.String(32), nullable=False, server_default='manual'),
        sa.Column('remark', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['contact_id'], ['contacts.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_ledger_user_date', 'ledger_records', ['user_id', 'event_date'])
    op.create_index('idx_ledger_user_contact', 'ledger_records', ['user_id', 'contact_id'])
    
    # Create share_relations table
    op.create_table(
        'share_relations',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('sharer_id', sa.BigInteger(), nullable=False),
        sa.Column('viewer_id', sa.BigInteger(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['sharer_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['viewer_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sharer_id', 'viewer_id', name='uq_share_relations')
    )
    op.create_index('idx_share_relations_sharer', 'share_relations', ['sharer_id'])
    op.create_index('idx_share_relations_viewer', 'share_relations', ['viewer_id'])
    
    # Create share_invites table
    op.create_table(
        'share_invites',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('sharer_id', sa.BigInteger(), nullable=False),
        sa.Column('invite_code', sa.String(32), nullable=False),
        sa.Column('expires_at', sa.DateTime(), nullable=False),
        sa.Column('used_at', sa.DateTime(), nullable=True),
        sa.Column('used_by', sa.BigInteger(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['sharer_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['used_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('invite_code')
    )
    op.create_index('idx_share_invites_code', 'share_invites', ['invite_code'])
    op.create_index('idx_share_invites_sharer', 'share_invites', ['sharer_id'])
    
    # Create import_batches table
    op.create_table(
        'import_batches',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('type', sa.String(32), nullable=False),
        sa.Column('status', sa.String(32), nullable=False, server_default='pending'),
        sa.Column('file_url', sa.String(512), nullable=True),
        sa.Column('total_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('success_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('failed_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_import_batches_user', 'import_batches', ['user_id'])
    op.create_index('idx_import_batches_status', 'import_batches', ['status'])
    
    # Create roles table
    op.create_table(
        'roles',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(64), nullable=False),
        sa.Column('description', sa.String(255), nullable=True),
        sa.Column('permissions', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    
    # Create admin_users table
    op.create_table(
        'admin_users',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('username', sa.String(64), nullable=False),
        sa.Column('password_hash', sa.String(128), nullable=False),
        sa.Column('nickname', sa.String(64), nullable=True),
        sa.Column('role_id', sa.BigInteger(), nullable=True),
        sa.Column('status', sa.SmallInteger(), nullable=False, server_default='1'),
        sa.Column('last_login_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username')
    )
    op.create_index('idx_admin_users_username', 'admin_users', ['username'])
    
    # Create system_configs table
    op.create_table(
        'system_configs',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('config_key', sa.String(64), nullable=False),
        sa.Column('config_value', sa.Text(), nullable=True),
        sa.Column('description', sa.String(255), nullable=True),
        sa.Column('updated_by', sa.BigInteger(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('config_key')
    )
    
    # Create ai_request_logs table
    op.create_table(
        'ai_request_logs',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=True),
        sa.Column('request_type', sa.String(32), nullable=True),
        sa.Column('input_summary', sa.Text(), nullable=True),
        sa.Column('output_summary', sa.Text(), nullable=True),
        sa.Column('latency_ms', sa.BigInteger(), nullable=True),
        sa.Column('success', sa.Boolean(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_ai_logs_user', 'ai_request_logs', ['user_id'])
    op.create_index('idx_ai_logs_type', 'ai_request_logs', ['request_type'])
    op.create_index('idx_ai_logs_created', 'ai_request_logs', ['created_at'])


def downgrade() -> None:
    """Drop all tables in reverse order."""
    op.drop_index('idx_ai_logs_created', table_name='ai_request_logs')
    op.drop_index('idx_ai_logs_type', table_name='ai_request_logs')
    op.drop_index('idx_ai_logs_user', table_name='ai_request_logs')
    op.drop_table('ai_request_logs')
    
    op.drop_table('system_configs')
    
    op.drop_index('idx_admin_users_username', table_name='admin_users')
    op.drop_table('admin_users')
    
    op.drop_table('roles')
    
    op.drop_index('idx_import_batches_status', table_name='import_batches')
    op.drop_index('idx_import_batches_user', table_name='import_batches')
    op.drop_table('import_batches')
    
    op.drop_index('idx_share_invites_sharer', table_name='share_invites')
    op.drop_index('idx_share_invites_code', table_name='share_invites')
    op.drop_table('share_invites')
    
    op.drop_index('idx_share_relations_viewer', table_name='share_relations')
    op.drop_index('idx_share_relations_sharer', table_name='share_relations')
    op.drop_table('share_relations')
    
    op.drop_index('idx_ledger_user_contact', table_name='ledger_records')
    op.drop_index('idx_ledger_user_date', table_name='ledger_records')
    op.drop_table('ledger_records')
    
    op.drop_index('idx_contacts_user_id', table_name='contacts')
    op.drop_table('contacts')
    
    op.drop_index('ix_users_openid', table_name='users')
    op.drop_table('users')

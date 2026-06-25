"""add other category to products

Revision ID: 31e9d3eee7ea
Revises: f9141da9f4f8
Create Date: 2026-06-18 23:24:11.767042

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '31e9d3eee7ea'
down_revision: Union[str, None] = 'f9141da9f4f8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # MySQL 修改枚举类型，添加 OTHER 选项
    op.execute("ALTER TABLE products MODIFY COLUMN category ENUM('DIGITAL','TEXTBOOK','CLOTHING','DORM','SPORTS','BEAUTY','OTHER') NOT NULL")


def downgrade() -> None:
    # 回滚时移除 OTHER 选项
    op.execute("ALTER TABLE products MODIFY COLUMN category ENUM('DIGITAL','TEXTBOOK','CLOTHING','DORM','SPORTS','BEAUTY') NOT NULL")

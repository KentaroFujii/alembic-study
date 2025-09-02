# Alembic学習ガイド

このプロジェクトは、SQLAlchemyとPostgreSQLを使用したAlembicのマイグレーション機能を学ぶためのサンプルです。

## 環境構築

### 1. 前提条件

```bash
# 必要なツールのインストール
brew install postgresql uv

# PostgreSQLの起動
brew services start postgresql
```

### 2. データベースセットアップ

```sql
-- 新しいユーザーを作成
CREATE USER username WITH ENCRYPTED PASSWORD 'password';

-- データベースを作成
CREATE DATABASE mydatabase OWNER username;

-- 権限を付与
GRANT ALL PRIVILEGES ON DATABASE mydatabase TO username;
```

**接続テスト**
```bash
# マスタでログイン
psql mydatabase

# 特定ユーザーでログイン
psql -U username mydatabase
```

### 3. プロジェクト環境構築

```bash
# 新しいプロジェクト作成
uv init my-postgres-app
cd my-postgres-app

# 必要なパッケージの依存関係を追加
uv add alembic sqlalchemy psycopg2-binary python-dotenv
```

### 4. 環境変数設定

`.env`ファイルを作成：
```env
DATABASE_URL=postgresql://username:password@localhost:5432/mydatabase
POSTGRES_USER=username
POSTGRES_PASSWORD=password
POSTGRES_DB=mydatabase
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

### 5. Alembic初期化

```bash
# Alembic環境の構築
uv run alembic init alembic
```

### 6. 設定ファイル編集

`alembic.ini`の修正（他はデフォルトのまま）：
```ini
sqlalchemy.url = postgresql://username:password@localhost:5432/mydatabase
```

### 7. プロジェクト構造作成

```bash
mkdir src
touch src/__init__.py
touch src/model.py
```

## 設定ファイル

### env.pyの設定
`alembic/env.py`を以下の内容に編集：

```python
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os

# dotenvを読み込み
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

config = context.config

# 環境変数からデータベースURLを設定
database_url = os.getenv('DATABASE_URL', 'postgresql:///mydatabase')
config.set_main_option('sqlalchemy.url', database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# モデルのメタデータをインポート
try:
    from src.model import Base
    target_metadata = Base.metadata
except ImportError:
    target_metadata = None
    print("Warning: Could not import models.")

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```
### model.pyの作成

`src/model.py`を以下の内容で作成：

```python
# src/model.py
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False, unique=True)
    email = Column(String(255), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # リレーション
    posts = relationship("Post", back_populates="author")

class Post(Base):
    __tablename__ = 'posts'

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), nullable=False, unique=True)
    content = Column(Text, nullable=False)
    is_published = Column(Boolean, default=False)

    # 外部キー
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)

    # タイムスタンプ
    published_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # リレーション
    author = relationship("User", back_populates="posts")
```
## 初回マイグレーション

### 1. マイグレーション作成

```bash
# マイグレーション作成
uv run alembic revision --autogenerate -m "Initial PostgreSQL schema"
```
上記コマンドによりversions配下に履歴ファイルが作成されます。

### 2. マイグレーション実行

```bash
# マイグレーション実行（PostgreSQLに適用）
uv run alembic upgrade head

# 確認
uv run alembic current
```

実行例：
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
5c78709c60fa (head)
```

### 3. 履歴確認

```bash
# 履歴を確認
uv run alembic history --verbose
```

実行例：
```
Rev: 5c78709c60fa (head)
Parent: <base>
Path: /Users/kentarofujii/development/alembic-test/alembic/versions/5c78709c60fa_initial_postgresql_schema.py

    Initial PostgreSQL schema

    Revision ID: 5c78709c60fa
    Revises:
    Create Date: 2025-09-02 20:51:00.199264
```

### 4. データベース確認

#### テーブル一覧
```bash
source .env && psql $DATABASE_URL -c "\dt"
```

実行結果：
```
                  List of relations
 Schema |      Name       | Type  |  Owner
--------+-----------------+-------+----------
 public | alembic_version | table | username
 public | posts           | table | username
 public | users           | table | username
(3 rows)
```

#### usersテーブル構造
```bash
source .env && psql $DATABASE_URL -c "\d users"
```

実行結果：
```
                                              Table "public.users"
    Column     |            Type             | Collation | Nullable |              Default
---------------+-----------------------------+-----------+----------+-----------------------------------
 id            | integer                     |           | not null | nextval('users_id_seq'::regclass)
 username      | character varying(50)       |           | not null |
 email         | character varying(255)      |           | not null |
 password_hash | character varying(255)      |           | not null |
 is_active     | boolean                     |           |          |
 created_at    | timestamp without time zone |           |          | now()
 updated_at    | timestamp without time zone |           |          | now()
Indexes:
    "users_pkey" PRIMARY KEY, btree (id)
    "users_email_key" UNIQUE CONSTRAINT, btree (email)
    "users_username_key" UNIQUE CONSTRAINT, btree (username)
Referenced by:
    TABLE "posts" CONSTRAINT "posts_author_id_fkey" FOREIGN KEY (author_id) REFERENCES users(id)
```

#### postsテーブル構造
```bash
source .env && psql $DATABASE_URL -c "\d posts"
```

実行結果：
```
                                             Table "public.posts"
    Column    |            Type             | Collation | Nullable |              Default
--------------+-----------------------------+-----------+----------+-----------------------------------
 id           | integer                     |           | not null | nextval('posts_id_seq'::regclass)
 title        | character varying(200)      |           | not null |
 slug         | character varying(200)      |           | not null |
 content      | text                        |           | not null |
 is_published | boolean                     |           |          |
 author_id    | integer                     |           | not null |
 published_at | timestamp without time zone |           |          |
 created_at   | timestamp without time zone |           |          | now()
 updated_at   | timestamp without time zone |           |          | now()
Indexes:
    "posts_pkey" PRIMARY KEY, btree (id)
    "posts_slug_key" UNIQUE CONSTRAINT, btree (slug)
Foreign-key constraints:
    "posts_author_id_fkey" FOREIGN KEY (author_id) REFERENCES users(id)
```
### 5. 生成されたマイグレーションファイル

初回マイグレーションで生成されるファイル例：

```python
"""Initial PostgreSQL schema

Revision ID: 5c78709c60fa
Revises:
Create Date: 2025-09-02 20:51:00.199264

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '5c78709c60fa'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    # ### commands auto generated by Alembic - please adjust! ###
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('username', sa.String(length=50), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('is_active', sa.Boolean(), nullable=True),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email'),
    sa.UniqueConstraint('username')
    )
    op.create_table('posts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=200), nullable=False),
    sa.Column('slug', sa.String(length=200), nullable=False),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('is_published', sa.Boolean(), nullable=True),
    sa.Column('author_id', sa.Integer(), nullable=False),
    sa.Column('published_at', sa.DateTime(), nullable=True),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
    sa.ForeignKeyConstraint(['author_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('slug')
    )
    # ### end Alembic commands ###

def downgrade() -> None:
    """Downgrade schema."""
    # ### commands auto generated by Alembic - please adjust! ###
    op.drop_table('posts')
    op.drop_table('users')
    # ### end Alembic commands ###
```
## スキーマ変更の実例（address フィールド追加）

### 1. モデルの変更

`src/model.py`のUserクラスにaddressフィールドを追加：

```python
class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False, unique=True)
    email = Column(String(255), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    address = Column(String(500), nullable=True)  # 追加
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # リレーション
    posts = relationship("Post", back_populates="author")
```

### 2. マイグレーション作成と適用

```bash
# マイグレーション作成（git commitのような感覚）
uv run alembic revision --autogenerate -m "Add address column to users table"

# データベースに適用
uv run alembic upgrade head
```

### 3. 変更後のテーブル確認

```bash
source .env && psql $DATABASE_URL -c "\d users"
```

実行結果：
```
                                              Table "public.users"
    Column     |            Type             | Collation | Nullable |              Default
---------------+-----------------------------+-----------+----------+-----------------------------------
 id            | integer                     |           | not null | nextval('users_id_seq'::regclass)
 username      | character varying(50)       |           | not null |
 email         | character varying(255)      |           | not null |
 password_hash | character varying(255)      |           | not null |
 is_active     | boolean                     |           |          |
 created_at    | timestamp without time zone |           |          | now()
 updated_at    | timestamp without time zone |           |          | now()
 address       | character varying(500)      |           |          |   # 追加されたフィールド
Indexes:
    "users_pkey" PRIMARY KEY, btree (id)
    "users_email_key" UNIQUE CONSTRAINT, btree (email)
    "users_username_key" UNIQUE CONSTRAINT, btree (username)
Referenced by:
    TABLE "posts" CONSTRAINT "posts_author_id_fkey" FOREIGN KEY (author_id) REFERENCES users(id)
```
### 4. 生成されたマイグレーションファイル

変更用マイグレーションファイルの構造：

- 先頭のコメントが`-m`オプションで指定したメッセージ
- `Revision`が今回のバージョンID
- `Revises`が前のバージョンID（継承関係）

```python
"""Add address column to users table

Revision ID: 593200c8edac
Revises: e02a40e32040
Create Date: 2025-09-02 21:11:08.551388

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '593200c8edac'
down_revision: Union[str, Sequence[str], None] = 'e02a40e32040'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    # ### commands auto generated by Alembic - please adjust! ###
    op.add_column('users', sa.Column('address', sa.String(length=500), nullable=True))
    # ### end Alembic commands ###

def downgrade() -> None:
    """Downgrade schema."""
    # ### commands auto generated by Alembic - please adjust! ###
    op.drop_column('users', 'address')
    # ### end Alembic commands ###
```
## よく使うAlembicコマンド

### 基本コマンド

```bash
# マイグレーション作成
uv run alembic revision --autogenerate -m "コメント"

# マイグレーション実行（最新版に更新）
uv run alembic upgrade head

# 一つ前のバージョンに戻す
uv run alembic downgrade -1

# 特定のバージョンに移動
uv run alembic upgrade <revision_id>
uv run alembic downgrade <revision_id>

# 現在の状態確認
uv run alembic current

# マイグレーション履歴確認
uv run alembic history
uv run alembic history --verbose  # 詳細表示

# ベースリビジョンまで戻す（完全リセット）
uv run alembic downgrade base
```

### ショートカットコマンド（オプション）

`pyproject.toml`にスクリプトを追加することで、短縮コマンドが使用可能：

```toml
[tool.uv]
dev-dependencies = ["alembic", "sqlalchemy", "psycopg2-binary", "python-dotenv"]

[project.scripts]
db-upgrade = "alembic upgrade head"
db-downgrade = "alembic downgrade -1"
db-reset = "alembic downgrade base"
db-current = "alembic current"
db-history = "alembic history --verbose"
```

ショートカット使用例：
```bash
# マイグレーション実行
uv run db-upgrade

# 一つ前に戻す
uv run db-downgrade

# 完全リセット
uv run db-reset

# 現在の状態確認
uv run db-current

# 履歴確認
uv run db-history
```
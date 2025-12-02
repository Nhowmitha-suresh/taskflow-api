from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys

# -----------------------------------------
# Add project root to sys.path
# -----------------------------------------
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# -----------------------------------------
# Import your SQLAlchemy Base models
# -----------------------------------------
from app.database import Base  # <-- IMPORTANT
import app.models  # import models so Alembic sees them

# -----------------------------------------
# Alembic Config
# -----------------------------------------
config = context.config

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata for 'autogenerate'
target_metadata = Base.metadata

# -----------------------------------------
# Retrieve DATABASE_URL from environment
# -----------------------------------------
def get_url():
    return os.getenv("DATABASE_URL")

# -----------------------------------------
# Run migrations offline
# -----------------------------------------
def run_migrations_offline():
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

# -----------------------------------------
# Run migrations online
# -----------------------------------------
def run_migrations_online():
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = get_url()

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,     # detect type changes
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()

# -----------------------------------------
# Entry point
# -----------------------------------------
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

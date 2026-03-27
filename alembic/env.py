from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.db.base import Base


# Alembic Config object.
# It provides access to values from alembic.ini.
config = context.config


if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Inject the database URL from application settings so Alembic
# uses the same database configuration as the app itself.
config.set_main_option("sqlalchemy.url", settings.database_url)


# Metadata object used by Alembic autogenerate.
# All SQLAlchemy models must be imported into Base before this works correctly.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Run migrations in offline mode.

    In offline mode, Alembic does not create a live database connection.
    Instead, it generates SQL statements directly from the configured URL
    and metadata.
    """
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations in online mode.

    In online mode, Alembic creates a real database connection and applies
    migration operations directly to the target database.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


def main() -> None:
    """
    Select the appropriate migration mode and execute Alembic migrations.
    """
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()


main()
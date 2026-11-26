"""Add the custom `ab_user` columns that `CustomUser` in superset_config.py declares.

`CustomUser` extends Flask-AppBuilder's User model with `organization_name` and
`user_type`, but no Alembic migration creates them: Superset's own migrations only
know about core columns. A metadata database restored from a backup taken before
these columns existed will therefore load, migrate and pass `superset init`, and
then return 500 on every login, because the user model selects columns that the
table does not have.

Run after `superset db upgrade`. Safe to run more than once.
"""
import os

from sqlalchemy import create_engine, inspect, text

COLUMNS = {
    "organization_name": "VARCHAR(256)",
    "user_type": "VARCHAR(256)",
}


def database_uri() -> str:
    if uri := os.environ.get("SQLALCHEMY_DATABASE_URI"):
        return uri
    return "{dialect}://{user}:{password}@{host}:{port}/{db}".format(
        dialect=os.environ.get("DATABASE_DIALECT", "postgresql"),
        user=os.environ["DATABASE_USER"],
        password=os.environ["DATABASE_PASSWORD"],
        host=os.environ["DATABASE_HOST"],
        port=os.environ.get("DATABASE_PORT", "5432"),
        db=os.environ["DATABASE_DB"],
    )


engine = create_engine(database_uri())
existing = {column["name"] for column in inspect(engine).get_columns("ab_user")}

with engine.begin() as connection:
    added = []
    for name, column_type in COLUMNS.items():
        if name in existing:
            continue
        # Identifiers here are module constants, not input.
        connection.execute(text(f"ALTER TABLE ab_user ADD COLUMN {name} {column_type}"))
        added.append(name)

print(f"ab_user custom columns added: {added or 'none (already present)'}")

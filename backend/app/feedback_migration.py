from sqlalchemy import inspect, text


def migrate_feedback_columns(engine):
    """Make existing PostgreSQL feedback fields nullable."""

    if engine.dialect.name != "postgresql":
        return

    with engine.begin() as connection:
        connection.execute(
            text("SELECT pg_advisory_xact_lock(731946205)")
        )

        inspector = inspect(connection)

        if not inspector.has_table("user_feedback"):
            return

        columns = {
            column["name"]: column
            for column in inspector.get_columns("user_feedback")
        }

        for name in ("rating", "category", "message"):
            if name in columns and not columns[name]["nullable"]:
                connection.execute(
                    text(
                        f'ALTER TABLE user_feedback '
                        f'ALTER COLUMN "{name}" DROP NOT NULL'
                    )
                )

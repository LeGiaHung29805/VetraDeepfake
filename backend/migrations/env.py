from alembic import context
from backend.app.storage.db import engine

cfg = context.config
test = context.get_x_argument(as_dictionary=True).get("target", "dev")
if test not in ("test", "dev"):
    raise RuntimeError("Expected -x target=test or dev")


def migrate(conn):
    context.configure(connection=conn, transaction_per_migration=True)
    with context.begin_transaction():
        context.run_migrations()


if "connection" in cfg.attributes:
    migrate(cfg.attributes["connection"])
else:
    with engine("migrate", test == "test").connect() as conn:
        migrate(conn)

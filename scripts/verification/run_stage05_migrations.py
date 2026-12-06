"""Run committed migrations on a separately provisioned *local test* PostgreSQL only."""
from __future__ import annotations

import argparse
from pathlib import Path

from alembic import command
from alembic.config import Config

from src.infrastructure.context.sql_db.psql_dbcontext import get_test_database_url, get_staging_database_url

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("current", "upgrade", "check"))
    parser.add_argument("--staging", action="store_true", help="Explicit isolated synthetic staging only")
    args = parser.parse_args()
    # Fail before running Alembic, even when action=current.
    if args.staging:
        get_staging_database_url()
    else:
        get_test_database_url()
    config = Config()
    config.attributes["tes_staging"] = args.staging
    config.set_main_option("script_location", str(ROOT / "src/infrastructure/alembic"))
    if args.action == "current":
        command.current(config, verbose=True)
    elif args.action == "upgrade":
        command.upgrade(config, "head")
    else:
        command.check(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

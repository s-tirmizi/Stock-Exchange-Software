"""
Creates all tables from app.models.entities against DATABASE_URL.

For a real deployment, replace this with Alembic migrations (a starter
alembic.ini/env.py belongs here once the schema stabilizes) -- this script
is the fastest path to a working dev database for the scaffold.

Usage:
    cd backend && python ../database/init_db.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.models.db import Base, engine  # noqa: E402
from app.models import entities  # noqa: F401,E402  (import registers models on Base.metadata)


def main():
    print(f"Creating tables against {engine.url}")
    Base.metadata.create_all(engine)
    print("Done.")


if __name__ == "__main__":
    main()

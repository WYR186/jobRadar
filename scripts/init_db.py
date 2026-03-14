#!/usr/bin/env python3
"""Initialize the database by running all migrations."""
import subprocess
import sys

if __name__ == "__main__":
    print("Running Alembic migrations...")
    result = subprocess.run(["alembic", "upgrade", "head"], capture_output=False)
    sys.exit(result.returncode)

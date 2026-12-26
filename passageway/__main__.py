import sqlite3

from .cli import run

try:
    run()
except (ValueError, OSError, RecursionError, sqlite3.Error) as error:
    raise SystemExit(
        f"Request failed ({type(error).__name__}). Check inputs and index integrity."
    ) from None

"""Check the local runtime needed by CIVICSHIELD on Windows."""
import platform
import sqlite3
import sys


def main() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")
    print(f"SQLite: {sqlite3.sqlite_version}")

    if sys.version_info[:2] != (3, 15):
        print("ERROR: CIVICSHIELD is configured for Python 3.15.x.")
        return 1

    try:
        import tkinter
        from tkinter import ttk  # noqa: F401
    except Exception as exc:
        print(f"ERROR: Tkinter is unavailable: {exc}")
        return 1

    print("OK: Python 3.15.x, Tkinter and SQLite are available.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Package entrypoint enabling python3 -m aop_guard."""

from __future__ import annotations

from aop_guard.cli import main

if __name__ == "__main__":
    raise SystemExit(main())

"""Allow ``python -m antenna_pattern_lab`` to run the CLI."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())

"""Allow ``python -m semantic_standardization``."""

from .s09_pipeline import main

if __name__ == "__main__":
    raise SystemExit(main())

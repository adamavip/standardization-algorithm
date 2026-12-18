"""Turn an Excel list of variables into a standardized Output1_Dictionary.

Usage::

    python main.py <input.xlsx> <output folder>

    python main.py my_variables.xlsx results/
    # -> results/my_variables_Output1.xlsx

The input's first sheet must have exactly these headers in row 1:
``variable | label | description | unit`` (see templates/input_template.xlsx).
The OpenAI key is read from ``OPENAI_API_KEY`` or the project's ``.env`` file.
Run ``python main.py --help`` for options.
"""

import sys
from pathlib import Path

# Make the package importable without installing it.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from semantic_standardization.s09_pipeline import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())

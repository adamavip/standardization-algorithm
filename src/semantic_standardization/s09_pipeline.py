"""Run the standardization workflow from input variables to Output 1.

Modules, in pipeline order:
    s01_source        read the input (variable | label | description | unit)
    s02_naming        parse form prefixes, repeat numbers and country codes
    s03_vocabularies  load the pinned terminag and ICASA vocabularies
    s04_openai_client call the OpenAI Responses API
    s05_annotation    translate, describe and classify with the language model
    s06_mapping       apply the reference cascade, verify IDs, set the status
    s07_concepts      group variables into concepts
    s08_output1       write the Output1_Dictionary workbook
    s09_pipeline      this module: orchestration and command line

Command line::

    semantic-standardize my_variables.xlsx results/
    python main.py my_variables.xlsx results/
"""

import argparse
import logging
from collections.abc import Sequence
from pathlib import Path

from .s01_source import EXPECTED, SourceRow, read_source
from .s02_naming import parse_name
from .s03_vocabularies import DEFAULT_DIRECTORY, load_vocabularies
from .s04_openai_client import DEFAULT_MODEL, LLMError, OpenAIClient
from .s05_annotation import Annotator, Client, Item, build_instructions
from .s06_mapping import resolve_reference
from .s07_concepts import ConceptInput, assign_concepts
from .s08_output1 import build_row, write_workbook

log = logging.getLogger(__name__)


def make_items(rows: Sequence[SourceRow]) -> list[Item]:
    """Return one model item per row; identical rows give equal items (sent once)."""
    return [Item(row.variable, row.label, row.description, row.unit) for row in rows]


def output_path(source: str | Path, output_dir: str | Path) -> Path:
    """``<output_dir>/<input file name>_Output1.xlsx``."""
    return Path(output_dir) / f"{Path(source).stem}_Output1.xlsx"


def run(source: str | Path, output_dir: str | Path, client: Client, *,
        sheet: str | None = None, ontologies: str | Path = DEFAULT_DIRECTORY,
        batch_size: int = 25, workers: int = 4, overwrite: bool = False) -> Path:
    """Build Output1_Dictionary for ``source`` and save it in ``output_dir``.

    Args:
        source: Excel file in the four-column input format (see :mod:`.s01_source`).
        output_dir: Folder for the results; created if missing. It receives
            ``<input name>_Output1.xlsx`` and ``<input name>_Output1.cache.json``
            (saved model answers, so a rerun makes no new calls).
        client: Language model client, e.g. :class:`~.s04_openai_client.OpenAIClient`.
        sheet: Worksheet name; the first worksheet when ``None``.
        ontologies: Directory holding the pinned terminag and ICASA copies.
        batch_size: Variables per model call.
        workers: Concurrent model calls.
        overwrite: Replace an existing result file.

    Returns:
        The path of the written workbook.
    """
    output = output_path(source, output_dir)
    if output.exists() and not overwrite:
        raise FileExistsError(f"{output} already exists; use --overwrite to replace it")
    rows = read_source(source, sheet)
    log.info("Read %d variables from %s", len(rows), source)
    vocabularies = load_vocabularies(ontologies)

    items = make_items(rows)
    annotator = Annotator(client, build_instructions(vocabularies),
                          output.with_suffix(".cache.json"),
                          batch_size=batch_size, workers=workers)
    annotations = annotator.annotate(items)

    parts = [parse_name(row.variable) for row in rows]
    answers = [annotations[item] for item in items]
    references = [resolve_reference(annotation, vocabularies) for annotation in answers]
    concepts = assign_concepts([
        ConceptInput(row.variable, row.label, part.stem, annotation.concept_name_en)
        for row, part, annotation in zip(rows, parts, answers)
    ])
    records = map(build_row, rows, parts, answers, references, concepts)
    path = write_workbook(records, output, overwrite=overwrite)
    log.info("Saved %d rows and %d concepts", len(rows), len({c.concept_id for c in concepts}))
    return path


def main(argv: Sequence[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        prog="semantic-standardize",
        description="Turn an Excel list of variables into a standardized Output1_Dictionary.",
        epilog=f"The input's first row must be exactly: {EXPECTED}",
    )
    parser.add_argument("input", type=Path, help=f"Excel file with the columns {EXPECTED}")
    parser.add_argument("output_dir", type=Path, help="folder where the result is saved")
    parser.add_argument("--sheet", help="sheet to read (default: the first sheet)")
    parser.add_argument("--overwrite", action="store_true", help="replace an existing result")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=argparse.SUPPRESS)
    parser.add_argument("--workers", type=int, default=4, help=argparse.SUPPRESS)
    parser.add_argument("--batch-size", type=int, default=25, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    try:
        read_source(args.input, args.sheet)  # Report format problems before anything else.
        path = run(args.input, args.output_dir, OpenAIClient(args.model), sheet=args.sheet,
                   batch_size=args.batch_size, workers=args.workers, overwrite=args.overwrite)
    except (OSError, ValueError, LLMError) as error:
        parser.exit(1, f"\nError: {error}\n")
    print(f"\nDone. Your standardized dictionary is in: {path}")
    return 0

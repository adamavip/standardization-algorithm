# Development Log

This log records project setup and coding steps as they are completed.

## 2026-12-17: Package setup

Created `src/semantic_standardization/__init__.py` for the Python package.
Created `pyproject.toml` with setuptools, project metadata, Python >=3.10,
and package discovery under `src/`.
Created an English `README.md` describing the initial project structure.
The input workbook is in `data/`; its `Feuil1` sheet has the columns
`Variable (field name)`, `FIELD TYPE`, and `LABEL`.

An experimental `models.py` was discarded during setup; no model code remained at that point.

## 2026-12-17: Dependency declaration

Declared `openpyxl>=3.1,<4` for Excel and `rapidfuzz>=3,<4` for
candidate string scoring as core dependencies.
Added optional extras: `rdf` (rdflib), `services` (httpx), and
`dev` (pytest and ruff). Version ranges are recorded in `pyproject.toml`.
These are preliminary choices; no dependencies were installed or tested.
Translation provider and ontology sources remain to be decided.

## Current status and next step

The Excel input reader is implemented in `src/semantic_standardization/excel_input.py`.
It opens `data/original_eagrology_data.xlsx` when passed as input, uses `Feuil1`
by default, and requires each of the three headers exactly once. It preserves
worksheet row numbers and original cell values (including formulas), and closes
the workbook after reading. Missing sheets or invalid headers raise errors.

Apple Command Line Tools were installed from Apple's official download after
the update server reported them unavailable. Its Python is 3.9.6, below the
project's >=3.10 requirement. The reader passed a Python 3.9 syntax parse,
and a later happy-path smoke test succeeded with Anaconda Python 3.13.5 and bundled openpyxl 3.1.5. Project dependencies have not been synced with uv.
Automated reader tests pass. A per-row result model retains the source, optional English text, review status and provenance; its defaults passed a smoke check. Translation, matching, a review workflow and output are not yet implemented.
Wait for authorization before the next implementation stage.

## Log
Initialized this log on request. Update it after each coding stage with
the changes, purpose, results, and any remaining limitations.

## 2026-12-17: Runtime and package management

The user selected Anaconda for Python and uv for project package management. The official Intel Anaconda Distribution 2025.06-1 installer was running at that point; conda shell initialization was deselected.

uv 0.9.28 is already available on PATH. No uv environment or dependency sync has been created yet. At that point, runtime verification of the Excel reader was pending.

## 2026-12-17: Runtime verification

Anaconda Distribution 2025.06-1 installed successfully with shell initialization disabled. VS Code selected /opt/anaconda3/bin/python (Python 3.13.5) for this workspace. This is the Anaconda base environment, not a uv-managed project environment. uv 0.9.28 is available; no uv environment or project dependency sync has been created.

With bundled openpyxl 3.1.5, read_excel_input read Feuil1 from data/original_eagrology_data.xlsx and returned 5,246 rows. The first record preserved Excel row 2 and the values Pays, select1, and País. This was a happy-path smoke test, not a complete automated test suite.

At that point, no further algorithm stage had been started.

## 2026-12-17: Excel reader tests

Added `tests/test_excel_input.py` using `unittest` and temporary workbooks created with openpyxl. The tests check original values, formulas, row numbers, reordered and extra columns, each missing or duplicated required header, and a missing worksheet.

Ran `PYTHONPATH=src /opt/anaconda3/bin/python -m unittest discover -s tests -v` with Anaconda Python 3.13.5 and bundled openpyxl 3.1.5: all four tests passed. These synthetic cases do not cover every possible workbook or error. No uv sync or new installation was performed.

## 2026-12-17: Per-row result model

Added `src/semantic_standardization/models.py`. `ReviewStatus` provides unresolved, approved and rejected human-review states; unresolved is the default, including rows not yet reviewed. `Provenance` records a stage, source and optional detail. `RowResult` retains the original `SourceRow`, optional English variable and label, review status and an immutable tuple of provenance records. The data classes are frozen and use slots.

Re-ran `PYTHONPATH=src /opt/anaconda3/bin/python -m unittest discover -s tests -v`: the four existing Excel-reader tests passed. A separate smoke check loaded the first row of the project workbook and confirmed the source reference, empty translation fields, unresolved status, empty provenance and the optional provenance detail default. It printed `Model defaults OK`.

This is a data model only: no translation, matching, review workflow or external source is implemented. The smoke check is not a dedicated automated test suite for the model. No uv sync or new package installation was performed.

## 2026-12-17: Per-row model unit tests

Added tests/test_models.py with four tests covering source preservation, initial and explicit values, provenance, frozen instances, and review-status values.

Ran PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src /opt/anaconda3/bin/python -m unittest discover -s tests -v: all eight tests passed (four reader and four model tests).

## 2026-12-17: Language detection and translation preparation

Added translation.py with injectable detector and translator interfaces and prepare_row. It preserves the source, processes variable and label independently, keeps detected English unchanged and records provenance. Unknown language, missing providers, invalid values and empty translations remain unresolved.

Added the optional LinguaDetector wrapper and declared lingua-language-detector as the detection extra. The library is not installed; its wrapper was tested with a mock, not for real-world detection quality. No translator or external service is connected.

Added five translation and detection tests. Ran PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src /opt/anaconda3/bin/python -m unittest discover -s tests -v: all 13 tests passed (four reader, four model and five translation/detection).

## 2026-12-17: Numbered scripts

Renamed the modules to s01_excel_input.py, s02_models.py, s03_language_detection.py and s04_translation.py. Updated internal and test imports; __init__.py retains its required name.

Renamed the test files to test_01_excel_input.py, test_02_models.py and test_04_translation.py, preserving unittest discovery. The translation tests also cover detection.

Ran PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src /opt/anaconda3/bin/python -m unittest discover -s tests -v: all 13 tests passed.

## 2026-12-17: Original workbook check

Created a local Python 3.13.5 virtual environment with system site packages and installed lingua-language-detector 2.2.0 from PyPI. The detector uses the project defaults: six minimum letters and 0.2 minimum relative distance.

Ran scripts/s03_workbook_detection_check.py from the project root with PYTHONPATH=src. It reads data/original_eagrology_data.xlsx and calls prepare_row with the real detector and no translator. It produced 5,246 rows, including the blank final source row, in output/workbook_checks/language_detection_20261217_215644_221721.xlsx. The source workbook was not modified.

Variables: 3,936 unknown, 349 skipped and 907 predicted Spanish. Labels: 2,494 unknown, 349 skipped and 2,354 predicted Spanish. Remaining predictions are listed in the Summary sheet. Skipped means empty, non-text or formula; unknown means no language prediction. Predictions are not validated ground truth, especially for short fields.

Reopened the output and checked all source row numbers and values, 5,246 rows, absence of executable formulas, and English-only preparation without a translator. The existing test suite also passed: 13 tests with PYTHONPATH=src .venv/bin/python -m pytest -q. No translation service was configured or tested.

## 2026-12-17: Local translation check

Created an isolated Python 3.12 environment for Argos Translate 1.11.0 and Lingua; the project .venv was not changed. The check appends the existing Anaconda 3.13 openpyxl 3.1.5 path at runtime.

The current es-en 1.9 model repeated "mainstream" on synthetic input (also reported in Argos issue #522). An official historical es-en 1.0 model was tested in a temporary HOME. MINISBD avoided a Stanza segmentation fault on this machine.

The pt-en 1.9 model changed hectares to acres on a synthetic test; translations, language predictions, units and identifiers require human review. No model was configured for other non-English predictions.

scripts/s04_workbook_translation_check.py creates a separate review workbook. A 20-row smoke test preserved the source values and had no executable formulas; it does not establish translation quality.

The full check wrote output/workbook_checks/translation_check_20261217_230027_539114.xlsx with 5,246 rows. Re-reading it matched every source row number and field and found no executable formulas on either sheet. English fields were populated for 927 variables and 2,395 labels, including unchanged predicted English; blank fields include skipped and unresolved items.

A spot check retained "postcosecha" in an English proposal. These outputs are not validated translations. The existing unittest suite passed 13 tests; it does not validate Argos quality. The models used here were in a temporary HOME, so this was an experimental check rather than a durable production setup.
## 2026-12-18: OpenAI translation adapter

Added an injectable batch adapter for gpt-6-luna. It builds a structured response request and checks completion, output shape, IDs, duplicates and nonempty translations before returning a complete batch. No network transport or workbook export is connected yet.

Tests use fake responses only. The adapter tests passed 13 cases and the full suite passed 26 tests. No API request was made; model access and translation quality remain unverified.

Installed lotus-ai 1.2.4 from PyPI into a separate temporary Python 3.12 environment under /tmp. Two import checks were interrupted while dependencies loaded, so sem_map availability was not confirmed. The project environment and source workbook were not changed by this experiment.

### OpenAI transport and sample

`src/semantic_standardization/s06_openai_transport.py` uses the fixed Responses endpoint, refuses redirects, reads the API key from `.env` without printing it, and sanitizes transport errors. `scripts/s06_openai_sample_check.py` selects eight source rows and writes a separate review workbook without language columns. Tests use mocked responses and check no-overwrite behavior.

The full test suite passed: 35 tests. In the isolated Python 3.12 environment, LOTUS and pandas imported and `sem_map` was present. No LOTUS model call or compatibility test for `gpt-6-luna` was made.

With explicit approval, one sample request using `gpt-6-luna` returned and produced `output/openai_sample_gpt-6-luna_20261218_115740.xlsx`. Visual review suggests that the negation in row 911, the percentage in row 4049, and grams in row 4267 were retained. This is not comprehensive human validation.

All eight `variable_en` values remain identical to their source identifiers, including Spanish terms, so they are not readable English translations. No full-workbook OpenAI export was created. Review how to represent translated variables before proceeding.
### Readable variable names

Made the OpenAI instructions injectable. The sample now requests readable English variable names while preserving ambiguous abbreviations and retaining source identifiers separately.

Added fake-response tests for custom instructions and separate source fields. The full test suite passed: 37 tests.

The second eight-row sample was saved to `output/openai_sample_gpt-6-luna_20261218_120214.xlsx`. Variable names are now readable English phrases, with code fragments retained. A visual spot-check found the no-harvest negation, percentage and grams retained; domain review is still needed. No full-workbook export was created.

### Restartable batch preparation

Added s07_batch_translation.py: deterministic batches through an injected translator, validation of exact keys and nonempty outputs, and a local checkpoint after each validated batch. The checkpoint fingerprint binds the inputs, model, instructions, batch size and run tag; incompatible or malformed checkpoints are rejected. It is written through a temporary file and replaced after flushing.

Mock tests cover interruption and resume, invalid responses, mismatched runs, corrupt or non-prefix checkpoints, invalid batch sizes and unchanged state after a bad resume. Targeted tests: 13 passed; full suite: 50 passed. No API call or full workbook export was made in this block.

The checkpoint contains translations in plaintext and is for a single process. A crash after a response but before checkpoint replacement can cause that batch to be requested and billed again. The fingerprint identifies the run, not the authenticity or semantic quality of translations. Workbook and export integration still needs separate paths, source preservation and omission of language columns.

### Workbook batch integration

Added `s08_workbook_batch.py` to turn eligible variable and label values into row-keyed items, call the restartable batches with an injected translator, and write a separate review workbook. The review retains source row, variable, field type and label alongside the English fields; it omits the two language columns. Blank and formula-like values are not sent for translation.

Source, checkpoint and output paths must be distinct. Publication of the review refuses to overwrite an existing output, including one created during the run. The source workbook is not modified. Tests use a fake translator; the full suite passed: 54 tests. No OpenAI request or full translation was run in this block.

The output is a review workbook, not a preservation of every sheet or formatting in the original. Translation quality still requires domain review; the checkpoint remains plaintext and single-process as noted above.

### Local inventory and pricing

The source contains 5,246 parsed rows and 9,794 eligible fields (4,897 variables and 4,897 labels), totaling 262,595 characters. At 50 fields per batch this is 196 sequential batches. This count was local; no API request was made.

OpenAI's GPT-6 Luna model page lists standard short-context text rates of $0.10 per million uncached input tokens and $0.50 per million output tokens. An illustrative 200,000 input plus 300,000 output tokens would cost $0.17, not a forecast or cap: actual tokenization, reasoning, output length and retries are unknown. Source: https://developers.openai.com/api/docs/models/gpt-6-luna

The intended run uses the sample's instructions, a separate checkpoint and review workbook, with 50 fields per batch. It has not been launched. Source preservation, plaintext checkpoint and domain-review limitations above remain applicable.
### Full run and parallel preparation

The full sequential run was launched with explicit approval. An incomplete batch stopped it after 250 saved fields; the approved resume was still running at the last check, with 1,800 fields in the checkpoint. No complete review workbook was yet produced.

Added `s09_parallel_batch.py` with bounded independent batch workers, ordered prefix commits, and a single checkpoint writer. It reuses the sequential fingerprint and checkpoint format. No parallel live run was launched.

Fake tests cover concurrency, failed or incomplete batches, prefix recovery, context mismatch, worker limits, and resuming a sequential checkpoint. The full suite passed: 62 tests. No network calls were made by these tests.

The checkpoint is plaintext and not locked across processes. Never run two writers against it. On failure, already submitted batches may finish without being committed and may be repeated and billed on a later resume. Translation quality still needs domain review.

### Parallel workbook export integration

Added `translate_workbook_parallel` to use the bounded parallel batch engine with the same path checks and separate review export. It requires a translator factory and one checkpoint writer; it does not switch a running process.

A fake-translator test compares sequential and parallel review rows, resumes a completed sequential checkpoint without invoking the factory, and checks source bytes. `PYTHONPATH=src .venv/bin/python -m pytest -q`: 63 passed. No real parallel API call was made. Never run two writers against the same checkpoint; translations still require domain review.

### 2026-12-18 — Translation checks and domain routing

Added s10_routing. Clean English working copies preserve original cells. Unapproved
or incomplete translations block automatic mapping. Keyword suggestions can span
domains. Missing or differing signals require confirmation. Two offline tests
passed with uv run --no-cache --offline --no-sync --no-env-file and PYTHONPATH=src.

### 2026-12-18 — Source search and decisions

Added s11_matching with ordered routes, an indexed name/synonym catalog and an
injected semantic retriever. Scores are normalized to [0, 1]. The default 0.90
threshold and 0.08 margin are provisional. Strong context conflicts and ambiguous
ranks stop the search. Weak results fall through. Six targeted offline tests
passed. No ontology data or semantic model was bundled or queried.

### 2026-12-18 — Review and mapping

Added s12_mapping. All automatic domain decisions must agree on source and term.
Explicit review can select a retrieved compatible term, provide a corrected
term, or leave the row unresolved. Only verified name fields populate the
standardized columns. Missing fields are enumerated separately. Three targeted
offline tests passed, including correction and conflict cases.

### 2026-12-18 — Output 1 workbook

Added s13_output and shared the existing no-overwrite publication helper with
the translation exporter. The reader checks IDs and original cells. Review
and Search log carry the row linkage, decisions, candidate checks and missing
fields outside the eleven Output 1 columns. Five new workbook tests passed,
79 tests total. An offline temporary export without translations preserved all
5,246 source rows, including the blank final row, emitted no executable formulas
or invented mappings, and left the input bytes unchanged. No live checkpoint
was opened. This verifies workbook handling only.

### 2026-12-18 — Final offline checks and usage

Added opt-in clean_inputs for new sequential and parallel translations. The
default preserves existing batch inputs for resume. Reviewed English text
is cleaned independently. Rejected translations stay blank. Common unit
expressions in source and English fields now constrain searches. Lost or
contradictory units require review. Method and scale rely on supplied context.
Validation checks all six mapped fields against the selected record.

README.md documents the uv command, review columns, adapters, provisional
scoring and review actions. The final offline suite passed 87 tests. Repeated
the temporary 5,246-row round trip successfully. No production workbook was
generated. Only sample OpenAI exports were available at the time of inspection.
No external calls or installs were performed. Translation quality, routing
accuracy, semantic scores and real ontology coverage remain unvalidated.
### 2026-12-18 — Full OpenAI translation review export

The sequential gpt-6-luna run completed after checkpointed resumptions. The checkpoint contains 9,794 structurally validated field results. The separate review workbook is `output/openai_full_review_20261218_1213.xlsx`; the source workbook was not used as the output path.

The review sheet contains source_row, variable, field_type, label, variable_en and label_en, without variable_language or label_language. Empty and formula-like fields were excluded from translation. This is a review export, not a full formatted copy of all source sheets.

Spot checks in the full export: row 911 retains the no-harvest negation; row 4049 retains the percentage; row 4267 retains grams. These checks are not exhaustive validation. Translation quality, ambiguous abbreviations and domain meaning still require human review.

### 2026-12-18 — Runnable pipeline and retained sample

Added pipeline.main, run_pipeline, the Python module launcher and the
semantic-standardize console entry point. The command supports original
workbooks, complete translation reviews and standalone Sample review files.
Injected translators use clean inputs and an isolated temporary checkpoint.
Provider modules can supply ordered source adapters, policy and decisions.
Existing destinations and review sidecars are protected.

Added a local evidence join on source ID, variable and label. Historical
references are recorded separately from new search decisions. The workbook
uses wrapped, banded rows, filters, frozen headers and highlighted review flags.
The retained output/sample_output1.xlsx uses the 120214 eight-row sample
and the grouped workbook's Output1_Dictionary. Reopening verified all IDs,
raw fields, English names and labels, blank standardized fields, review flags,
formatting and absence of executable formulas. Six references have pending
IDs, one Carob ID has a narrow relation, and one has no match. No ontology
release or semantic provider was available to validate the historical evidence.
No sample translation was approved automatically.

Five new offline integration cases passed. The complete suite passed 92
tests with uv. Only the small sample and synthetic fixtures ran through the
pipeline. No external services, installs or existing checkpoints were used.

### 2026-12-18 — Pinned Carob vocabulary sample

Fetched only four public raw CSV tables from the Carob-designated terminag
vocabulary after identifying commit 4e32b852d4a097b39b91b6a234edec8565aab2c1.
Source https://github.com/controvoc/terminag/tree/4e32b852d4a097b39b91b6a234edec8565aab2c1/variables
and https://carob-data.org/standard.html. Stored 461 unique variables and
SHA256SUMS locally. No repository archive, software install, terms acceptance,
workbook transmission or checkpoint access occurred.

Added one review-only terminag adapter and an optional export hook. The
existing CLI produced output/sample_output1_terminag.xlsx. Candidate review
contains 18 lexical suggestions for six rows, one separately verified prior
identifier (narrow relation, no score), and one socioeconomic row outside
the route. No exact full-name matches or accepted mappings. The source
subset lacks complete method/scale and bilingual evidence. No semantic model
or other vocabulary was used. All translations remain unapproved.

95 offline tests passed including three new adapter cases. Reopened the saved
workbook and compared all three existing sheets against sample_output1.xlsx.
All values agreed. Checked filters and frozen panes on all four sheets. SHA-256
checks before and after agreed for the original source, eight-row input and
previous sample output. See README for the repeat command and scoring details.

### 2026-12-18 — Grouped Output 1 export

Added the dictionary layout to the Python API and CLI while preserving the
compact default. output_dictionary.py defines the ordered 34-column schema
and projects each pipeline decision into it. Matched reference rows provide
identity, grouping and historical evidence. The export rejects duplicate row
IDs and inconsistent field types. Search log retains prior standardized
names and descriptive metadata. Empty worksheet rows stay in Review.

Generated output/Output1_Dictionary.xlsx offline using the existing full
translation review and the pinned terminag provider. Reopened the file and
verified the exact headers and first 15 columns against the grouped reference
for all 4,897 variables across 1,221 concepts. Checked English proposals,
all 5,246 source links including 349 empty rows, and absence of executable
formulas. SHA-256 checks confirmed both input workbooks and the translation
review were unchanged. No checkpoint access or new translation calls.

Candidate review contains 13 exact name hits, 4,498 lexical suggestions,
512 historical ID lookups and 3,143 no-candidate or out-of-scope entries.
These are evidence rows and can overlap by variable. All 4,897 translations
remain unapproved. No prior approvals were promoted. All 100 offline tests
passed, including five grouped-layout cases. README includes the command.

### 2026-12-18 — Rewrite: Output1_Dictionary generated from variable names and labels

At the user's request, the previous s01–s13 modules, their tests and scripts
were deleted and replaced by a smaller package that generates the 34-column
Output1_Dictionary itself instead of copying it from the grouped reference:
`source.py` (read), `naming.py` (form prefix, repeat index, country code),
`annotation.py` + `openai_client.py` (translation, standardized names,
description, unit, method, scale, domain, reference proposal via gpt-6-luna
with a strict JSON schema and a resumable answer cache), `vocabularies.py`
(pinned terminag and ICASA), `mapping.py` (cascade, ID verification, status),
`concepts.py` (concept grouping), `output1.py` (workbook) and `pipeline.py`
(CLI). Only `Variable (field name)`, `FIELD TYPE` and `LABEL` are used;
agrology_instance, module_sp, module_en and catalog are left blank.

With approval, downloaded ICASA `CSV/Management_info.csv` (DSSAT/ICASA-Dictionary
commit 7b0d817) and the 15 missing terminag `variables/*.csv` files (commit
4e32b85). SHA256SUMS were written in each folder and the digests are pinned in code.

29 offline tests pass with a fake model. With approval, the full run wrote
`output/Output1_Dictionary.xlsx` (4,897 rows, 1,215 concepts; 105 batches,
no failures). A first run proposed too few external candidate terms; the
prompt was adjusted and the run repeated. Against the reference sheet: identical
headers and source rows; form_prefix 100%, repeat_index 99.5%, domain 88%,
scale 92% (catalog name excluded), unit 85%, method 81%, status 59% agreement.
Standardized names agree exactly for about 40% of rows; most of the rest are
synonyms or a different word order. Status: 2,208 candidate, 1,034 accepted,
192 proposed (ID verified), 811 no match, 652 form elements. All content is
machine-generated and needs human review. CO/AgrO/AGROVOC/SEONT IDs are unverified.

### 2026-12-18 — Numbered modules, flexible input and main.py

Renamed the package modules in pipeline order (s01_source … s09_pipeline) and
split the tests into matching files (test_01_source … test_09_pipeline).
Added a root `main.py`: `python main.py <file.xlsx> [output.xlsx]` runs the
pipeline from any folder and writes `output/<file>_Output1.xlsx` by default.
Data, `.env` and output paths now resolve from the project root.

The reader now takes the first sheet by default and finds columns by header
alias: a required variable column plus optional label/description, field type
and unit. A unit column is passed to the model, standardized (e.g. kilogramos
por hectárea → kg/ha) and recorded with unit_origin "source unit column". The
unit paragraph of the prompt is added only when a unit column exists, so cached
answers for sources without one stay valid.

53 offline tests pass. Rerunning the original workbook through main.py with the
existing cache made no API calls and produced an identical Output1_Dictionary.
One live call on a made-up 3-row variable/description/unit file standardized
both units and matched yield_dry, plant_height and tillage_practice.

### 2026-12-18 — Strict input format, required output folder, user guide

The input is now strictly one sheet with the headers `variable | label |
description | unit` in this order (case and surrounding spaces ignored). Other
layouts, extra columns, or rows without a variable stop the run with a message
that shows the expected headers; this check happens before OpenAI is contacted.
The description and unit go to the model; field type and heading context were
removed with the old layout, so `field_type` is blank in the output.

The command is now `semantic-standardize <input.xlsx> <output folder>` (or
`python main.py …`). Both arguments are required. The folder receives
`<input>_Output1.xlsx` and `<input>_Output1.cache.json`. Added
`templates/input_template.xlsx` and rewrote README.md as a step-by-step guide:
install, prepare the file, run, read the results, troubleshooting.

56 offline tests pass. An editable install in a fresh environment provided the
`semantic-standardize` command. That command rejected
`data/original_eagrology_data.xlsx`, which uses the old three-column layout, and
processed the template live (4 rows). The earlier
`output/Output1_Dictionary.xlsx` is unchanged.

### 2026-12-18 — Original data converted to the input format

Created `data/original_eagrology_data_input.xlsx` from `Feuil1` of
`data/original_eagrology_data.xlsx` (unchanged, same SHA-256). It has the column
order variable | label | description | unit: variable ← `Variable (field name)`,
label ← `LABEL`, description and unit empty. `FIELD TYPE` is dropped because it
is not part of the format. Empty rows were kept, so Excel row numbers, and
therefore row_id values, match the original and the reference dictionary. The
tool's reader accepts the file: 4,897 variables, with identical row numbers,
variables and labels. No pipeline run was made on it, so `output/` is unchanged.

### 2026-12-18 — Full run on the converted input

With approval, ran `python main.py data/original_eagrology_data_input.xlsx output/`.
It wrote `output/original_eagrology_data_input_Output1.xlsx`: 4,897 rows, 1,189
concepts, 105 batches, no failures. The earlier `output/Output1_Dictionary.xlsx`
(old layout, with field type) is kept for comparison.

Agreement with the reference dictionary: form_prefix 100%, repeat_index 99.5%,
domain 83.5%, scale 82%, unit 85%, method 78%, status 56%. The earlier run that
had field types reached domain 88% and scale 92%. The loss comes from the missing
field type. Only 437 of the reference's 718 form elements were recognized (638
before), mostly HTML headings whose label reads like data, e.g. "Cultivos y
Variedades", plus image and file fields. Scale errors are mainly select1 → free
text, text → nominal, and HTML → nominal or free text. Status distribution:
2,485 candidate, 932 accepted, 153 proposed (ID verified), 879 no match,
446 form elements, 2 breeding (deferred).

### 2026-12-18 — Field type restored through the description column

With approval, wrote each row's original `FIELD TYPE` into the description column
of `data/original_eagrology_data_input.xlsx` as "Form field type: <value>". This
filled 4,871 rows; 26 had no field type. The four-column format is unchanged.
Reran with `--overwrite`: 4,897 rows, 1,175 concepts, 105 batches, no failures.
The run without field types was replaced; its figures are in the previous entry.

Agreement with the reference: domain 87.2%, scale 93.0%, unit 85%, method 83%,
status 61.8%, ref_source 60%, with 500 reference IDs identical. Form elements
recognized: 637 of 718 (437 without field type). This is the highest scale and
status agreement of all runs. No English description mentions the field type.
README Step 2 now suggests putting the field type in `description`.

# Variable Standardizer

Turn a plain Excel list of variables into a **standardized, bilingual variable
dictionary** (the *Output 1* dictionary), ready to share and reuse.

For every variable you get: an English translation, standardized names in
Spanish and English, a description, the unit, the scale, the domain
(agronomy, socioeconomic, …) and a link to a reference ontology (terminag,
ICASA, AgrO, AGROVOC, SEONT …) with a clear review status.

**Three steps:** install once → fill in the Excel template → run one command.

---

## Step 1 – Install (once)

You need:

- **Python 3.10 or newer** ([download](https://www.python.org/downloads/)).
  Check with `python3 --version`.
- **An OpenAI API key** ([get one](https://platform.openai.com/api-keys)).

Open a terminal in the project folder and run:

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

**Windows (PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Then put your API key in a file named `.env` in the project folder, with this
single line:

```text
OPENAI_API_KEY=sk-your-key-here
```

Check that everything works:

```bash
semantic-standardize --help
```

> Next time, just activate the environment again (`source .venv/bin/activate`
> or `.venv\Scripts\activate`) before running the tool.

---

## Step 2 – Prepare your Excel file

> **The input must be exactly in this format.** The tool checks it and stops
> with a clear message if anything is different.

The **first sheet** of your `.xlsx` file must have **exactly these four column
headers in the first row, in this order**:

| variable | label | description | unit |
| --- | --- | --- | --- |
| rendimiento_grano | Rendimiento de grano | Peso del grano cosechado por hectárea, al 14 % de humedad | kg/ha |
| altura_planta | Altura de la planta | Altura promedio de 10 plantas en madurez | cm |
| fecha_siembra | Fecha de siembra | | |
| tipo_labranza | Tipo de labranza | Labranza realizada antes de la siembra | |

| Column | What to write | Required? |
| --- | --- | --- |
| **variable** | The variable (field) name, e.g. `rendimiento_grano` | **Yes**, in every row |
| **label** | The question or caption shown on the form | Recommended |
| **description** | Any extra explanation of the variable | Optional – leave empty if none |
| **unit** | Unit of measurement: `kg/ha`, `cm`, `%`, `días` … | Optional – leave empty if none |

Rules:

- Keep the four headers **exactly** as above and **in this order**
  (upper/lower case does not matter).
- One variable per row. Empty rows are skipped.
- No other columns, and the data must be on the **first sheet**.
- Spanish, English or mixed text is fine.

> **Tip for better results:** if you know the form field type (single choice,
> decimal, date, HTML heading, photo …), write it in `description`, for
> example `Form field type: select1`. The tool then recognizes headings and
> photo fields much more reliably and picks the right scale.

**Easiest way:** copy the template and replace the example rows with yours.

```bash
cp templates/input_template.xlsx my_variables.xlsx
```

---

## Step 3 – Run

Give the tool **two things**: your Excel file and the **output folder** where
the result should be stored. Both are required.

```bash
semantic-standardize my_variables.xlsx results/
```

The output folder is created if it does not exist, and the result is saved
there:

```text
results/
├── my_variables_Output1.xlsx         ← your standardized dictionary
└── my_variables_Output1.cache.json   ← saved answers (makes reruns free and fast)
```

You can choose any folder, for example `D:\projects\maize\results` or
`~/Desktop/dictionary`.

Without installing, the same works with `python main.py my_variables.xlsx results/`.

To try it on real data, use the e-Agrology questionnaire (4,897 variables),
already converted to the input format:

```bash
semantic-standardize data/original_eagrology_data_input.xlsx results/
```

Options:

| Option | Meaning |
| --- | --- |
| `--sheet NAME` | Read another sheet instead of the first one |
| `--overwrite` | Replace a result that already exists in the output folder |

---

## What you get

`<input name>_Output1.xlsx` has two sheets:

- **Output1_Dictionary** – one row per input variable, 34 columns, same layout
  as the reference *Output1_Dictionary*. The most useful columns:

  | Column | Meaning |
  | --- | --- |
  | `var_sp`, `label_sp` | Your variable and label, unchanged |
  | `var_en`, `label_en` | English translation |
  | `st_var_sp`, `st_var_en` | Standardized names (`snake_case`, no accents) |
  | `description` | One-sentence English description |
  | `unit`, `unit_origin` | Unit and where it came from (your unit column, the label, or the reference) |
  | `scale` | continuous, discrete count, binary, nominal, date … |
  | `domain` | agronomy, socioeconomic, cross-cutting, breeding, form element |
  | `concept_id`, `concept_name_en` | Variables that measure the same thing share a concept |
  | `ref_source`, `ref_term`, `ref_id` | Matching term in a reference ontology |
  | `status` | How far the match can be trusted (below) |
  | `review_notes` | Points a reviewer should check |

- **README** – a short explanation of how each column was produced.

What the `status` values mean:

| Status | Meaning |
| --- | --- |
| accepted – ID verified in source | The term and its ID exist in the reference list and match well |
| proposed – ID verified, semantics to review | The ID exists, but the match is broader/narrower – check it |
| proposed – ID to verify / candidate – ID pending | A suggested term that still needs its ID checked |
| no suitable match – retain for review | No reference term found |
| not mappable (form element) | Headings or instructions, not data |

> Results are produced with the help of an AI model. Review them before
> publishing, starting with `review_notes` and the non-accepted statuses.

---

## Questions and problems

| You see… | What to do |
| --- | --- |
| `The first row of the sheet must be exactly: variable \| label \| description \| unit` | Fix the headers of your file, or start again from the template |
| `Row N has no variable name` | Fill in the `variable` cell of that row (or delete the row) |
| `OPENAI_API_KEY is not set` | Create the `.env` file described in Step 1 |
| `... already exists; use --overwrite` | Choose another output folder, or add `--overwrite` |
| The run was interrupted | Run the same command again: it continues where it stopped |

- **Cost and privacy:** the tool sends your variable names, labels,
  descriptions and units to OpenAI. A list of about 3,000 different variables
  costs well under 1 US dollar. Running the same file again into the same
  folder costs nothing.
- **Time:** about 7 minutes for 3,000 different variables; a few seconds for
  a short list.

---

## For developers

### How each column is produced

| Columns | Source |
| --- | --- |
| `row_id`, `source_row`, `var_sp`, `label_sp` | Copied from the input row (`s01_source.py`). `row_id` is `VQ-<Excel row>` |
| `form_prefix`, `repeat_index`, `country` | Parsed from the variable name (`s02_naming.py`): `h18_implemento_5_HND_c` → `h18`, `5`, Honduras |
| `var_en`, `label_en`, `st_var_*`, `description`, `unit`, `method`, `scale`, `domain`, `domain_confidence` | Language model (`s05_annotation.py`, default `gpt-6-luna`), constrained by a strict JSON schema with fixed value lists |
| `ref_*`, `mapping_relation`, `status` | Model proposal checked by `s06_mapping.py` against the reference cascade and the pinned vocabularies |
| `concept_id`, `concept_name_en`, `group_check` | `s07_concepts.py`: same concept name, or same name stem and label pattern (`implemento_1…6`) |
| `field_type`, `agrology_instance`, `module_*`, `catalog` | Not part of the input format; left blank |

Reference cascade: agronomy → Crop Ontology, AgrO, CAROB/terminag, AGROVOC
(ICASA for management variables); socioeconomic → SEONT; cross-cutting → ICASA
(terminag only as cross-reference); breeding → deferred. terminag and ICASA
IDs are verified against local copies pinned by commit and SHA-256 in
`data/ontologies/` (terminag `4e32b85`, ICASA `7b0d817`); the ID always comes
from the vocabulary, never from the model.

### Code layout

Modules are numbered in pipeline order; each test file has the same number.

```text
main.py                 python main.py <input.xlsx> <output folder>
templates/
  input_template.xlsx   ready-to-fill input file
src/semantic_standardization/
  s01_source.py         read and check the input (variable | label | description | unit)
  s02_naming.py         prefixes, repeat numbers, country codes, snake_case
  s03_vocabularies.py   pinned terminag and ICASA vocabularies
  s04_openai_client.py  OpenAI Responses API client
  s05_annotation.py     prompt, schema, batching, answer cache
  s06_mapping.py        reference cascade, ID verification, status
  s07_concepts.py       concept grouping
  s08_output1.py        Output1_Dictionary workbook
  s09_pipeline.py       orchestration and command line
tests/
  conftest.py           fake model and sample workbooks
  test_01_source.py … test_09_pipeline.py
```

### Tests

The tests run offline with a fake model (no API key needed):

```bash
pip install -e ".[dev]"
python -m pytest -q
```

### Python use

```python
from semantic_standardization.s04_openai_client import OpenAIClient
from semantic_standardization.s09_pipeline import run

path = run("my_variables.xlsx", "results/", OpenAIClient())
```

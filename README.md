# Data Engineering Project

A Python data pipeline that reads raw CSV sales data, cleans it, transforms it, and writes summary outputs.

## Project Structure

```
data-engineering-project/
├── data/
│   └── sample_data.csv        # Sample input with duplicates and missing values
├── output/                    # Generated output files (git-ignored)
├── src/
│   ├── cleaning.py            # Deduplication and missing-value handling
│   ├── transformation.py      # Column additions and aggregations
│   └── pipeline.py            # End-to-end pipeline orchestration
├── tests/
│   ├── test_cleaning.py
│   ├── test_transformation.py
│   └── test_pipeline.py
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the Pipeline

```bash
python -m src.pipeline                              # uses data/sample_data.csv → output/
python -m src.pipeline data/my_file.csv output/    # custom paths
```

**Outputs written to `output/`:**

| File | Contents |
|---|---|
| `cleaned_data.csv` | Deduplicated, imputed rows with `revenue`, `year`, `month`, `day_of_week` added |
| `summary_by_category.csv` | Revenue, quantity, and transaction count grouped by category |
| `summary_by_region.csv` | Revenue, quantity, and transaction count grouped by region |

## Run Tests

```bash
pytest                  # all tests
pytest -v               # verbose
pytest tests/test_cleaning.py   # single module
```

## Input CSV Schema

Your input file must contain these columns (extra columns are ignored):

| Column | Type | Notes |
|---|---|---|
| `id` | int | Row identifier |
| `date` | string | ISO format `YYYY-MM-DD` |
| `product` | string | Product name |
| `category` | string | Product category |
| `quantity` | float | Units sold — missing values filled with column median |
| `price` | float | Unit price — missing values filled with column median |
| `customer_id` | string | Customer identifier — missing values filled with `"unknown"` |
| `region` | string | Sales region |

## Pipeline Steps

1. **Extract** — read CSV from disk, validate required columns are present
2. **Clean** — remove duplicate rows (keyed on `date + product + customer_id + region`), impute missing numerics with the column median, impute missing strings with `"unknown"`
3. **Transform** — derive `revenue = quantity × price`, extract `year / month / day_of_week` from the date
4. **Load** — write the cleaned detail table and two aggregate summaries to the output directory

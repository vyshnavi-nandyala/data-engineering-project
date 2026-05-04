import logging
import pandas as pd
from pathlib import Path

from src.cleaning import remove_duplicates, handle_missing_values, validate_schema
from src.transformation import add_revenue_column, add_date_parts, aggregate_by_category, aggregate_by_region

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["id", "date", "product", "category", "quantity", "price", "customer_id", "region"]


def read_csv(filepath: str | Path) -> pd.DataFrame:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    df = pd.read_csv(path)
    logger.info("Read %d rows from %s", len(df), path)
    return df


def run_pipeline(input_path: str | Path, output_dir: str | Path) -> dict[str, Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Extract
    df = read_csv(input_path)

    # Validate
    validate_schema(df, REQUIRED_COLUMNS)

    # Clean
    df = remove_duplicates(df, subset=["date", "product", "customer_id", "region"])
    df = handle_missing_values(df)

    # Transform
    df = add_date_parts(df)
    df = add_revenue_column(df)

    # Aggregate
    by_category = aggregate_by_category(df)
    by_region = aggregate_by_region(df)

    # Load
    detail_path = output_dir / "cleaned_data.csv"
    category_path = output_dir / "summary_by_category.csv"
    region_path = output_dir / "summary_by_region.csv"

    df.to_csv(detail_path, index=False)
    by_category.to_csv(category_path, index=False)
    by_region.to_csv(region_path, index=False)

    logger.info("Pipeline complete. Outputs written to %s", output_dir)
    return {
        "detail": detail_path,
        "by_category": category_path,
        "by_region": region_path,
    }


if __name__ == "__main__":
    import sys

    input_file = sys.argv[1] if len(sys.argv) > 1 else "data/sample_data.csv"
    output_folder = sys.argv[2] if len(sys.argv) > 2 else "output"
    run_pipeline(input_file, output_folder)

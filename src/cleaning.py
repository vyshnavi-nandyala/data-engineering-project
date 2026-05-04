import pandas as pd
import logging

logger = logging.getLogger(__name__)


def remove_duplicates(df: pd.DataFrame, subset: list[str] | None = None) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates(subset=subset)
    removed = before - len(df)
    if removed:
        logger.info("Removed %d duplicate row(s)", removed)
    return df.reset_index(drop=True)


def handle_missing_values(
    df: pd.DataFrame,
    numeric_strategy: str = "median",
    categorical_strategy: str = "unknown",
) -> pd.DataFrame:
    df = df.copy()
    for col in df.columns:
        if df[col].isna().any():
            if pd.api.types.is_numeric_dtype(df[col]):
                fill_value = df[col].median() if numeric_strategy == "median" else df[col].mean()
                df[col] = df[col].fillna(fill_value)
                logger.info("Filled missing numeric values in '%s' with %s (%.4f)", col, numeric_strategy, fill_value)
            else:
                df[col] = df[col].fillna(categorical_strategy)
                logger.info("Filled missing categorical values in '%s' with '%s'", col, categorical_strategy)
    return df


def validate_schema(df: pd.DataFrame, required_columns: list[str]) -> bool:
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return True

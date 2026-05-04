import pandas as pd
import logging

logger = logging.getLogger(__name__)


def add_revenue_column(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["revenue"] = df["quantity"] * df["price"]
    logger.info("Added 'revenue' column")
    return df


def add_date_parts(df: pd.DataFrame, date_col: str = "date") -> pd.DataFrame:
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df["year"] = df[date_col].dt.year
    df["month"] = df[date_col].dt.month
    df["day_of_week"] = df[date_col].dt.day_name()
    logger.info("Added year, month, day_of_week columns from '%s'", date_col)
    return df


def aggregate_by_category(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("category")
        .agg(
            total_revenue=("revenue", "sum"),
            total_quantity=("quantity", "sum"),
            num_transactions=("id", "count"),
            avg_price=("price", "mean"),
        )
        .round(2)
        .reset_index()
    )


def aggregate_by_region(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("region")
        .agg(
            total_revenue=("revenue", "sum"),
            total_quantity=("quantity", "sum"),
            num_transactions=("id", "count"),
        )
        .round(2)
        .reset_index()
    )

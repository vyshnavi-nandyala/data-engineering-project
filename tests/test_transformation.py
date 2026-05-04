import pytest
import pandas as pd
from src.transformation import add_revenue_column, add_date_parts, aggregate_by_category, aggregate_by_region


@pytest.fixture
def sales_df():
    return pd.DataFrame({
        "id": [1, 2, 3, 4],
        "date": ["2024-01-05", "2024-01-06", "2024-02-10", "2024-02-11"],
        "product": ["Widget A", "Gadget B", "Widget A", "Gizmo C"],
        "category": ["Electronics", "Electronics", "Electronics", "Home"],
        "quantity": [2, 3, 1, 4],
        "price": [10.0, 20.0, 10.0, 5.0],
        "customer_id": ["C1", "C2", "C3", "C4"],
        "region": ["North", "South", "North", "East"],
    })


class TestAddRevenueColumn:
    def test_revenue_calculated_correctly(self, sales_df):
        result = add_revenue_column(sales_df)
        assert list(result["revenue"]) == [20.0, 60.0, 10.0, 20.0]

    def test_revenue_column_added(self, sales_df):
        result = add_revenue_column(sales_df)
        assert "revenue" in result.columns

    def test_does_not_mutate_original(self, sales_df):
        add_revenue_column(sales_df)
        assert "revenue" not in sales_df.columns

    def test_zero_quantity_gives_zero_revenue(self):
        df = pd.DataFrame({"quantity": [0], "price": [9.99]})
        result = add_revenue_column(df)
        assert result.loc[0, "revenue"] == 0.0


class TestAddDateParts:
    def test_adds_year_month_day_of_week(self, sales_df):
        result = add_date_parts(sales_df)
        assert "year" in result.columns
        assert "month" in result.columns
        assert "day_of_week" in result.columns

    def test_year_values_correct(self, sales_df):
        result = add_date_parts(sales_df)
        assert list(result["year"]) == [2024, 2024, 2024, 2024]

    def test_month_values_correct(self, sales_df):
        result = add_date_parts(sales_df)
        assert list(result["month"]) == [1, 1, 2, 2]

    def test_day_of_week_is_string(self, sales_df):
        result = add_date_parts(sales_df)
        assert pd.api.types.is_string_dtype(result["day_of_week"])

    def test_does_not_mutate_original(self, sales_df):
        add_date_parts(sales_df)
        assert "year" not in sales_df.columns


class TestAggregateByCategory:
    def test_returns_one_row_per_category(self, sales_df):
        df = add_revenue_column(sales_df)
        result = aggregate_by_category(df)
        assert set(result["category"]) == {"Electronics", "Home"}
        assert len(result) == 2

    def test_total_revenue_correct(self, sales_df):
        df = add_revenue_column(sales_df)
        result = aggregate_by_category(df)
        electronics = result.loc[result["category"] == "Electronics", "total_revenue"].iloc[0]
        assert electronics == pytest.approx(90.0)

    def test_num_transactions_correct(self, sales_df):
        df = add_revenue_column(sales_df)
        result = aggregate_by_category(df)
        home = result.loc[result["category"] == "Home", "num_transactions"].iloc[0]
        assert home == 1


class TestAggregateByRegion:
    def test_returns_one_row_per_region(self, sales_df):
        df = add_revenue_column(sales_df)
        result = aggregate_by_region(df)
        assert set(result["region"]) == {"North", "South", "East"}

    def test_total_revenue_correct(self, sales_df):
        df = add_revenue_column(sales_df)
        result = aggregate_by_region(df)
        north = result.loc[result["region"] == "North", "total_revenue"].iloc[0]
        assert north == pytest.approx(30.0)

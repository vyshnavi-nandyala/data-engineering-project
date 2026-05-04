import pytest
import pandas as pd
from src.cleaning import remove_duplicates, handle_missing_values, validate_schema


@pytest.fixture
def base_df():
    return pd.DataFrame({
        "id": [1, 2, 2, 3],
        "name": ["Alice", "Bob", "Bob", "Carol"],
        "score": [90.0, 85.0, 85.0, None],
        "grade": ["A", "B", "B", None],   # row 1 and row 2 are truly identical; Carol (row 3) has no grade
    })


class TestRemoveDuplicates:
    def test_removes_full_duplicates(self, base_df):
        result = remove_duplicates(base_df)
        assert len(result) == 3

    def test_removes_subset_duplicates(self, base_df):
        result = remove_duplicates(base_df, subset=["name"])
        assert len(result) == 3

    def test_no_duplicates_unchanged(self):
        df = pd.DataFrame({"a": [1, 2, 3]})
        result = remove_duplicates(df)
        assert len(result) == 3

    def test_resets_index(self, base_df):
        result = remove_duplicates(base_df)
        assert list(result.index) == list(range(len(result)))

    def test_empty_dataframe(self):
        df = pd.DataFrame({"a": []})
        result = remove_duplicates(df)
        assert len(result) == 0


class TestHandleMissingValues:
    def test_fills_numeric_with_median(self, base_df):
        result = handle_missing_values(base_df, numeric_strategy="median")
        assert result["score"].isna().sum() == 0
        assert result.loc[3, "score"] == pytest.approx(85.0)  # median of [90, 85, 85] = 85

    def test_fills_numeric_with_mean(self, base_df):
        result = handle_missing_values(base_df, numeric_strategy="mean")
        assert result["score"].isna().sum() == 0

    def test_fills_categorical_with_unknown(self, base_df):
        result = handle_missing_values(base_df)
        assert result["grade"].isna().sum() == 0
        assert result.loc[3, "grade"] == "unknown"

    def test_fills_categorical_with_custom_value(self, base_df):
        result = handle_missing_values(base_df, categorical_strategy="N/A")
        assert result.loc[3, "grade"] == "N/A"

    def test_no_missing_unchanged(self):
        df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        result = handle_missing_values(df)
        pd.testing.assert_frame_equal(result, df)

    def test_does_not_mutate_original(self, base_df):
        original_nulls = base_df["score"].isna().sum()
        handle_missing_values(base_df)
        assert base_df["score"].isna().sum() == original_nulls


class TestValidateSchema:
    def test_valid_schema(self, base_df):
        assert validate_schema(base_df, ["id", "name"]) is True

    def test_missing_column_raises(self, base_df):
        with pytest.raises(ValueError, match="Missing required columns"):
            validate_schema(base_df, ["id", "nonexistent"])

    def test_empty_required_list(self, base_df):
        assert validate_schema(base_df, []) is True

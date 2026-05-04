import pytest
import pandas as pd
from pathlib import Path
from src.pipeline import read_csv, run_pipeline


@pytest.fixture
def sample_csv(tmp_path):
    csv_path = tmp_path / "test_input.csv"
    pd.DataFrame({
        "id": [1, 2, 3, 2],
        "date": ["2024-01-05", "2024-01-06", "2024-01-07", "2024-01-06"],
        "product": ["Widget A", "Gadget B", "Gizmo C", "Gadget B"],
        "category": ["Electronics", "Electronics", "Home", "Electronics"],
        "quantity": [2, 1, 3, 1],
        "price": [10.0, 20.0, 5.0, 20.0],
        "customer_id": ["C1", "C2", "C3", "C2"],
        "region": ["North", "South", "East", "South"],
    }).to_csv(csv_path, index=False)
    return csv_path


class TestReadCsv:
    def test_reads_valid_file(self, sample_csv):
        df = read_csv(sample_csv)
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

    def test_raises_on_missing_file(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            read_csv(tmp_path / "nonexistent.csv")

    def test_returns_correct_row_count(self, sample_csv):
        df = read_csv(sample_csv)
        assert len(df) == 4


class TestRunPipeline:
    def test_creates_output_files(self, sample_csv, tmp_path):
        output_dir = tmp_path / "output"
        paths = run_pipeline(sample_csv, output_dir)
        assert paths["detail"].exists()
        assert paths["by_category"].exists()
        assert paths["by_region"].exists()

    def test_deduplication_applied(self, sample_csv, tmp_path):
        output_dir = tmp_path / "output"
        paths = run_pipeline(sample_csv, output_dir)
        df = pd.read_csv(paths["detail"])
        assert len(df) == 3

    def test_revenue_column_present(self, sample_csv, tmp_path):
        output_dir = tmp_path / "output"
        paths = run_pipeline(sample_csv, output_dir)
        df = pd.read_csv(paths["detail"])
        assert "revenue" in df.columns

    def test_date_part_columns_present(self, sample_csv, tmp_path):
        output_dir = tmp_path / "output"
        paths = run_pipeline(sample_csv, output_dir)
        df = pd.read_csv(paths["detail"])
        assert "year" in df.columns
        assert "month" in df.columns

    def test_creates_output_dir_if_missing(self, sample_csv, tmp_path):
        output_dir = tmp_path / "nested" / "output"
        run_pipeline(sample_csv, output_dir)
        assert output_dir.exists()

    def test_raises_on_missing_input(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            run_pipeline(tmp_path / "missing.csv", tmp_path / "output")

    def test_raises_on_invalid_schema(self, tmp_path):
        bad_csv = tmp_path / "bad.csv"
        pd.DataFrame({"col1": [1, 2], "col2": ["a", "b"]}).to_csv(bad_csv, index=False)
        with pytest.raises(ValueError, match="Missing required columns"):
            run_pipeline(bad_csv, tmp_path / "output")

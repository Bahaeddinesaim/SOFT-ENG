from pathlib import Path

import pandas as pd
import pytest

from src.sales_processing import run_pipeline


@pytest.fixture
def source(tmp_path: Path, sales_data: pd.DataFrame) -> Path:
    """Fixture source."""
    path = tmp_path / "sales.csv"
    sales_data.to_csv(path, index=False)
    return path


def test_source_csv_can_be_created(source: Path) -> None:
    """Vérifier test source csv can be created."""
    assert pd.read_csv(source).shape == (2, 8)


def test_pipeline_exports_expected_summary(source: Path, tmp_path: Path) -> None:
    """Vérifier test pipeline exports expected summary."""
    target = tmp_path / "summary.csv"
    run_pipeline(source, target)
    assert pd.read_csv(target).to_dict("records") == [
        {
            "product_category": "Books",
            "total_revenue": 25.0,
            "order_count": 2,
            "total_quantity": 3,
        }
    ]


def test_two_categories(tmp_path: Path, sales_data: pd.DataFrame) -> None:
    """Vérifier test two categories."""
    sales_data.loc[1, "product_category"] = "Games"
    source, target = (tmp_path / "sales.csv", tmp_path / "summary.csv")
    sales_data.to_csv(source, index=False)
    run_pipeline(source, target)
    result = pd.read_csv(target)
    assert (result.total_revenue >= 0).all()
    assert result.product_category.notna().all()
    assert result.product_category.nunique() == 2
    assert result.total_revenue.sum() == pytest.approx(25.0)
    assert result.set_index("product_category").loc["Books", "total_revenue"] == 20.0


def test_missing_column(tmp_path: Path, sales_data: pd.DataFrame) -> None:
    """Vérifier test missing column."""
    source, target = (tmp_path / "bad.csv", tmp_path / "summary.csv")
    sales_data.drop(columns="quantity").to_csv(source, index=False)
    with pytest.raises(ValueError, match="quantity"):
        run_pipeline(source, target)
    assert not target.exists()


def test_empty_csv(tmp_path: Path) -> None:
    """Vérifier test empty csv."""
    source, target = (tmp_path / "empty.csv", tmp_path / "summary.csv")
    source.write_text("", encoding="utf-8")
    with pytest.raises(pd.errors.EmptyDataError):
        run_pipeline(source, target)
    assert not target.exists()


def test_missing_file(tmp_path: Path) -> None:
    """Vérifier test missing file."""
    with pytest.raises(FileNotFoundError):
        run_pipeline(tmp_path / "absent.csv", tmp_path / "summary.csv")


def test_can_run_twice(source: Path, tmp_path: Path) -> None:
    """Vérifier test can run twice."""
    target = tmp_path / "summary.csv"
    run_pipeline(source, target)
    first = pd.read_csv(target)
    run_pipeline(source, target)
    pd.testing.assert_frame_equal(first, pd.read_csv(target))


def test_cleaning_connected_to_export(
    tmp_path: Path, dirty_sales_data: pd.DataFrame
) -> None:
    """Vérifier test cleaning connected to export."""
    source, target = (tmp_path / "dirty.csv", tmp_path / "summary.csv")
    dirty_sales_data.to_csv(source, index=False)
    run_pipeline(source, target)
    assert pd.read_csv(target).loc[0, "total_revenue"] == 25.0

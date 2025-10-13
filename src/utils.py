"""Utility helpers for the ML lifecycle project.

These routines intentionally abstract common filesystem, data-loading, and
summary tasks so notebooks and scripts stay focused on analysis logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class DatasetSummary:
    """Lightweight container for dataset metadata."""

    n_rows: int
    n_columns: int
    columns: list[str]

    def __str__(self) -> str:  # pragma: no cover - convenience only
        col_list = ", ".join(self.columns)
        return f"Rows: {self.n_rows}, Columns: {self.n_columns}, Fields: [{col_list}]"


def resolve_path(relative_path: str | Path) -> Path:
    """Resolve a path relative to project root unless already absolute."""

    candidate = Path(relative_path)
    return candidate if candidate.is_absolute() else PROJECT_ROOT / candidate


def ensure_directory(path: str | Path) -> Path:
    """Create parent directory (if missing) and return resolved path."""

    resolved = resolve_path(path)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    return resolved


def load_csv(relative_path: str | Path, *, dtype: Optional[dict[str, str]] = None) -> pd.DataFrame:
    """Load a CSV file with optional dtype enforcement."""

    resolved = resolve_path(relative_path)
    if not resolved.exists():
        raise FileNotFoundError(f"Dataset not found: {resolved}")
    return pd.read_csv(resolved, dtype=dtype)


def save_dataframe(df: pd.DataFrame, relative_path: str | Path, *, index: bool = False) -> Path:
    """Persist dataframe to CSV, creating directories as needed."""

    resolved = ensure_directory(relative_path)
    df.to_csv(resolved, index=index)
    return resolved


def dataset_summary(df: pd.DataFrame) -> DatasetSummary:
    """Return basic dataset metadata for quick introspection."""

    return DatasetSummary(n_rows=len(df), n_columns=df.shape[1], columns=df.columns.tolist())


def missing_value_report(df: pd.DataFrame) -> pd.Series:
    """Count missing values per column (sorted descending)."""

    missing = df.isna().sum()
    return missing[missing > 0].sort_values(ascending=False)


def duplicate_rows(df: pd.DataFrame, subset: Optional[Iterable[str]] = None) -> pd.DataFrame:
    """Return duplicate records based on the provided subset (or all columns)."""

    mask = df.duplicated(subset=subset, keep=False)
    return df.loc[mask]


def normalise_service_levels(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    """Standardise service-related categorical levels in-place."""

    replacements = {"No internet service": "No", "No phone service": "No"}
    for column in columns:
        if column in df.columns:
            df[column] = df[column].replace(replacements)
    return df


def coerce_numeric(df: pd.DataFrame, column: str, *, fill_value: Optional[float] = None) -> pd.DataFrame:
    """Convert a column to numeric, optionally filling non-convertible entries."""

    df[column] = pd.to_numeric(df[column], errors="coerce")
    if fill_value is not None:
        df[column] = df[column].fillna(fill_value)
    return df


def print_basic_overview(df: pd.DataFrame) -> None:
    """Print summary information; useful in notebooks to confirm state."""

    summary = dataset_summary(df)
    print(summary)
    missing = missing_value_report(df)
    if not missing.empty:
        print("\nColumns with missing values:")
        for column, count in missing.items():
            print(f"  {column}: {count}")
    else:
        print("\nNo missing values detected.")

def plot_histogram(df: pd.DataFrame, column: str, *, bins: int = 20, ax=None):
    """Plot histogram for a numeric column, returning the axis handle."""

    import matplotlib.pyplot as plt  # local import to avoid hard dependency at import time

    axis = ax or plt.gca()
    axis.hist(df[column].dropna(), bins=bins, color="#4c72b0", edgecolor="white")
    axis.set_title(f"Distribution of {column}")
    axis.set_xlabel(column)
    axis.set_ylabel("Frequency")
    return axis


def plot_categorical_counts(df: pd.DataFrame, column: str, *, normalize: bool = False, ax=None):
    """Bar plot of categorical levels sorted descending."""

    import matplotlib.pyplot as plt

    axis = ax or plt.gca()
    counts = df[column].value_counts(normalize=normalize).sort_values(ascending=False)
    counts.plot(kind="bar", ax=axis, color="#55a868")
    ylabel = "Proportion" if normalize else "Count"
    axis.set_ylabel(ylabel)
    axis.set_title(f"{column} distribution")
    return axis

"""Data cleaning and preprocessing helpers for the churn project.

REFACTORED FOR SKLEARN PIPELINE WORKFLOW
=========================================

This module supports the sklearn Pipeline approach as demonstrated in notebooks/02_preprocessing.ipynb.

Functions are organized into two categories:

1. **ACTIVE FUNCTIONS** (used in pipeline workflow):
   These are called in notebook 02 BEFORE the train/test split for basic data cleaning:
   - load_raw_dataset(): Load CSV with string dtypes
   - strip_whitespace(): Remove leading/trailing whitespace
   - normalise_categories(): Collapse service sentinel values
   - cast_numeric_columns(): Convert to proper numeric types
   - impute_total_charges(): Domain-specific imputation (TotalCharges = MonthlyCharges × tenure)
   - drop_unused_columns(): Remove customerID
   - stratified_split(): Create stratified train/test split

2. **DEPRECATED FUNCTIONS** (kept for reference):
   These were used in the old workflow but are NO LONGER NEEDED:
   - enrich_features(): Feature engineering should be done in sklearn transformers (see NOTE below)
   - basic_cleaning(): Replaced by calling individual functions in notebook 02
   - preprocess_dataset(): Replaced by notebook 02 workflow
   - preprocess(): Old pipeline helper - no longer used

NOTE: If you need feature engineering (e.g., num_add_on_services), create a custom
sklearn transformer in src/feature_engineering.py instead of using enrich_features().

Example custom transformer:
    from sklearn.base import BaseEstimator, TransformerMixin

    class FeatureEngineer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self

        def transform(self, X):
            X = X.copy()
            # Add your feature engineering logic here
            return X

See example_exercises/Lecture_1/Pipelines (solution).ipynb for reference.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

import pandas as pd
from sklearn.model_selection import train_test_split

from . import utils

SERVICE_COLUMNS = [
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]

ADD_ON_SERVICE_COLUMNS = [
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]

TARGET_COLUMN = "Churn"


@dataclass
class SplitResult:
    train: pd.DataFrame
    test: pd.DataFrame


def load_raw_dataset(path: str) -> pd.DataFrame:
    """Read the raw CSV as a dataframe with string dtypes."""

    return utils.load_csv(path, dtype=str)


def strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Trim whitespace across all object columns."""

    frame = df.copy()
    object_cols = frame.select_dtypes(include="object").columns
    for column in object_cols:
        frame[column] = frame[column].str.strip()
    return frame


def normalise_categories(df: pd.DataFrame) -> pd.DataFrame:
    """Collapse service-level sentinel categories to reduce sparsity."""

    frame = utils.normalise_service_levels(df, SERVICE_COLUMNS)
    return frame


def cast_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Coerce known numeric columns to floats/ints, handling missing values."""

    frame = df.copy()
    numeric_columns = {
        "SeniorCitizen": "Int64",
        "tenure": "Int64",
        "MonthlyCharges": "float",
        "TotalCharges": "float",
    }

    for column, dtype in numeric_columns.items():
        if column not in frame.columns:
            continue
        if column == "TotalCharges":
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
        else:
            frame[column] = pd.to_numeric(frame[column], errors="coerce").astype(dtype)

    return frame


def impute_total_charges(df: pd.DataFrame) -> pd.DataFrame:
    """Fill blank `TotalCharges` entries using tenure/monthly charges information."""

    frame = df.copy()
    missing_mask = frame["TotalCharges"].isna()
    if missing_mask.any():
        inferred_values = frame.loc[missing_mask, "MonthlyCharges"].fillna(0) * frame.loc[missing_mask, "tenure"].fillna(0)
        frame.loc[missing_mask, "TotalCharges"] = inferred_values
    return frame


def enrich_features(df: pd.DataFrame) -> pd.DataFrame:
    """DEPRECATED: Create helper features that can support downstream modeling.

    This function is deprecated in favor of sklearn custom transformers.
    If you need feature engineering, create a custom transformer in src/feature_engineering.py.

    See notebooks/02_preprocessing.ipynb for the new pipeline-based workflow.
    """

    frame = df.copy()
    if all(column in frame.columns for column in ADD_ON_SERVICE_COLUMNS):
        frame["num_add_on_services"] = frame[ADD_ON_SERVICE_COLUMNS].apply(lambda row: sum(value == "Yes" for value in row), axis=1)
    if "InternetService" in frame.columns:
        frame["has_internet_service"] = (frame["InternetService"] != "No").astype(int)
    if "Contract" in frame.columns:
        frame["contract_month_to_month"] = (frame["Contract"] == "Month-to-month").astype(int)
    return frame


def drop_unused_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Removes columns not needed for modeling : CustomerID"""
    frame = df.copy()
    if "customerID" in frame.columns:
        frame = frame.drop(columns=["customerID"])
    return frame




def basic_cleaning(df: pd.DataFrame) -> pd.DataFrame:
    """DEPRECATED: Apply all basic cleaning steps in sequence.

    This convenience function is deprecated. In the new pipeline workflow (see notebook 02),
    we call each cleaning function individually for better visibility and control.

    Equivalent code:
        df = strip_whitespace(df)
        df = normalise_categories(df)
        df = cast_numeric_columns(df)
        df = impute_total_charges(df)
        df = drop_unused_columns(df)
    """
    frame = strip_whitespace(df)
    frame = normalise_categories(frame)
    frame = cast_numeric_columns(frame)
    frame = impute_total_charges(frame)
    frame = drop_unused_columns(frame)
    return frame



def stratified_split(
    df: pd.DataFrame,
    *,
    test_size: float = 0.2,
    random_state: int = 42,
    target_column: str = TARGET_COLUMN,
) -> SplitResult:
    """Perform a stratified train/test split on the target label."""

    if target_column not in df.columns:
        raise ValueError(f"Target column {target_column} not present in dataframe.")

    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=random_state,
        stratify=df[target_column],
    )
    return SplitResult(train=train_df.reset_index(drop=True), test=test_df.reset_index(drop=True))


def preprocess_dataset(
    input_path: str,
    *,
    test_size: float = 0.2,
    random_state: int = 42,
    output_train_path: Optional[str] = None,
    output_test_path: Optional[str] = None,
) -> SplitResult:
    """DEPRECATED: Full preprocessing entrypoint for notebooks/scripts.

    This function is deprecated because it creates train/test CSV files, which violates
    the sklearn Pipeline workflow. Use notebooks/02_preprocessing.ipynb instead.

    The new workflow:
    1. Load raw data
    2. Apply basic cleaning (individual functions)
    3. Split into train/test
    4. Save as pickle files (not CSV)
    5. Define sklearn Pipeline structure
    """

    raw_df = load_raw_dataset(input_path)
    cleaned_df = basic_cleaning(raw_df)
    split = stratified_split(cleaned_df, test_size=test_size, random_state=random_state)

    if output_train_path:
        utils.save_dataframe(split.train, output_train_path)
    if output_test_path:
        utils.save_dataframe(split.test, output_test_path)

    return split


def preprocess(df):
    """DEPRECATED: Old pipeline helper function.

    This function is no longer used. Feature engineering should be done
    via sklearn custom transformers in the Pipeline.

    See notebooks/02_preprocessing.ipynb for the new workflow.
    """
    df = basic_cleaning(df)
    df = enrich_features(df)
    return df
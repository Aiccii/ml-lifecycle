"""Data cleaning and preprocessing helpers for the churn project."""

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
    """Create helper features that can support downstream modeling."""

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



def encode_binary_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Convert Yes/No and Male/Female columns to 1/0, for gender and churn"""
    frame = df.copy()

    binary_map = {"Yes": 1, "No": 0, "Male": 1, "Female": 0}
    for col in frame.columns:
        if frame[col].dtype == "object" and set(frame[col].dropna().unique()) <= set(binary_map.keys()):
            frame[col] = frame[col].map(binary_map)
    return frame

def encode_categorical_columns(df: pd.DataFrame) -> pd.DataFrame:
    """One-hot encode remaining categorical variables."""
    frame = df.copy()
    categorical_cols = frame.select_dtypes(include="object").columns.tolist()
    frame = pd.get_dummies(frame, columns=categorical_cols, drop_first=True)
    return frame





def basic_cleaning(df: pd.DataFrame) -> pd.DataFrame:
    """Apply the standard cleaning steps defined for the project."""

    frame = strip_whitespace(df)
    frame = normalise_categories(frame)
    frame = cast_numeric_columns(frame)
    frame = impute_total_charges(frame)
    frame = enrich_features(frame)
    frame = drop_unused_columns(frame)
    frame = encode_binary_columns(frame)
    frame = encode_categorical_columns(frame)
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
    """Full preprocessing entrypoint for notebooks/scripts."""

    raw_df = load_raw_dataset(input_path)
    cleaned_df = basic_cleaning(raw_df)
    split = stratified_split(cleaned_df, test_size=test_size, random_state=random_state)

    if output_train_path:
        utils.save_dataframe(split.train, output_train_path)
    if output_test_path:
        utils.save_dataframe(split.test, output_test_path)

    return split

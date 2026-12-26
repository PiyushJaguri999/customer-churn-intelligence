from __future__ import annotations

import re
from pathlib import Path

import pandas as pd


def load_default_dataset() -> pd.DataFrame:
    path = Path(__file__).resolve().parents[1] / "data" / "customer_churn.csv"
    return pd.read_csv(path)


def guess_target_column(columns) -> str | None:
    names = list(columns)
    for preferred in ("Churned", "churn", "Churn", "Exited", "Attrition"):
        if preferred in names:
            return preferred
    matches = [name for name in names if re.search(r"churn|attrition|exited", str(name), re.I)]
    return matches[0] if matches else None


def guess_positive_label(values) -> object:
    values = list(values)
    preferred = {"yes", "1", "true", "churn", "churned", "left", "exited"}
    for value in values:
        if str(value).strip().lower() in preferred:
            return value
    return sorted(values, key=lambda value: str(value))[-1]


def normalize_binary_target(series: pd.Series, positive_label: object) -> pd.Series:
    if series.isna().any():
        raise ValueError("The target column has blank values. Remove or resolve those rows first.")
    positive = str(positive_label).strip().casefold()
    mapped = series.astype(str).str.strip().str.casefold().eq(positive).astype("int8")
    if mapped.nunique() != 2:
        raise ValueError("The selected positive label must identify one of two target classes.")
    return mapped


def identifier_columns(data: pd.DataFrame, target_column: str | None = None) -> list[str]:
    exact_ids = {
        "id", "customerid", "customer_id", "accountid", "account_id",
        "userid", "user_id", "recordid", "record_id",
    }
    result = []
    for column in data.columns:
        if column == target_column:
            continue
        normalized = re.sub(r"[^a-z0-9]", "", str(column).lower())
        unique_ratio = data[column].nunique(dropna=True) / max(len(data), 1)
        if normalized in exact_ids or (normalized.endswith("id") and unique_ratio >= 0.8):
            result.append(column)
    return result


def quality_summary(data: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Rows": [len(data)],
            "Columns": [len(data.columns)],
            "Duplicate rows": [int(data.duplicated().sum())],
            "Cells missing": [int(data.isna().sum().sum())],
        }
    )


def segment_churn_summary(
    data: pd.DataFrame,
    segment_column: str,
    target_column: str,
    positive_label: object,
) -> pd.DataFrame:
    frame = data[[segment_column, target_column]].dropna().copy()
    frame["_churned"] = normalize_binary_target(frame[target_column], positive_label)
    summary = (
        frame.groupby(segment_column, dropna=False)["_churned"]
        .agg(Customers="size", Churned="sum", Churn_Rate="mean")
        .reset_index()
        .sort_values("Churn_Rate", ascending=False)
    )
    summary["Churn_Rate"] = (summary["Churn_Rate"] * 100).round(1)
    return summary

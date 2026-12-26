from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data_utils import identifier_columns, normalize_binary_target


def evaluate_probabilities(y_true, positive_probability, threshold: float = 0.5) -> dict:
    predicted = (np.asarray(positive_probability) >= threshold).astype("int8")
    actual = np.asarray(y_true).astype("int8")
    metrics = {
        "Accuracy": float(accuracy_score(actual, predicted)),
        "Precision": float(precision_score(actual, predicted, zero_division=0)),
        "Recall": float(recall_score(actual, predicted, zero_division=0)),
        "F1-score": float(f1_score(actual, predicted, zero_division=0)),
        "ROC AUC": (
            float(roc_auc_score(actual, positive_probability))
            if len(np.unique(actual)) == 2
            else None
        ),
    }
    return {
        "metrics": metrics,
        "confusion_matrix": confusion_matrix(actual, predicted, labels=[0, 1]),
        "predicted": predicted,
    }


def _feature_importance(fitted_pipeline: Pipeline, model_type: str) -> pd.DataFrame:
    preprocessor = fitted_pipeline.named_steps["preprocessor"]
    classifier = fitted_pipeline.named_steps["classifier"]
    try:
        names = preprocessor.get_feature_names_out()
    except Exception:
        return pd.DataFrame(columns=["Feature", "Importance", "Direction"])

    if model_type == "Logistic regression":
        values = classifier.coef_[0]
        directions = np.where(values >= 0, "Higher score", "Lower score")
        importances = np.abs(values)
    else:
        values = classifier.feature_importances_
        directions = np.repeat("Association only", len(values))
        importances = values

    frame = pd.DataFrame(
        {"Feature": names, "Importance": importances, "Direction": directions}
    )
    frame["Feature"] = (
        frame["Feature"].str.replace("num__", "", regex=False)
        .str.replace("cat__", "", regex=False)
        .str.replace("_", " ", regex=False)
    )
    return frame.sort_values("Importance", ascending=False).head(15).reset_index(drop=True)


def train_evaluate(
    data: pd.DataFrame,
    target_column: str,
    positive_label: object,
    excluded_columns: list[str] | None = None,
    model_type: str = "Logistic regression",
    test_size: float = 0.2,
    random_state: int = 42,
) -> dict:
    if target_column not in data.columns:
        raise ValueError("Choose a target column that exists in the dataset.")

    frame = data.dropna(subset=[target_column]).copy()
    y = normalize_binary_target(frame[target_column], positive_label)
    automatic_ids = identifier_columns(frame, target_column)
    excluded = sorted(set(excluded_columns or []).union(automatic_ids))
    features = frame.drop(columns=[target_column, *[c for c in excluded if c in frame.columns]])

    if features.empty:
        raise ValueError("No usable predictor columns remain after exclusions.")
    if y.value_counts().min() < 2:
        raise ValueError("Each churn class needs at least two rows for a stratified split.")

    numeric_columns = features.select_dtypes(include=["number"]).columns.tolist()
    categorical_columns = [c for c in features.columns if c not in numeric_columns]
    transformers = []
    if numeric_columns:
        numeric_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )
        transformers.append(("num", numeric_pipeline, numeric_columns))
    if categorical_columns:
        categorical_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore")),
            ]
        )
        transformers.append(("cat", categorical_pipeline, categorical_columns))

    preprocessor = ColumnTransformer(transformers=transformers, remainder="drop")
    if model_type == "Random forest":
        classifier = RandomForestClassifier(
            n_estimators=300,
            max_depth=10,
            min_samples_leaf=4,
            class_weight="balanced_subsample",
            random_state=random_state,
            n_jobs=-1,
        )
    else:
        classifier = LogisticRegression(
            max_iter=1500,
            class_weight="balanced",
            random_state=random_state,
        )

    model = Pipeline(
        steps=[("preprocessor", preprocessor), ("classifier", classifier)]
    )
    x_train, x_test, y_train, y_test = train_test_split(
        features,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )
    model.fit(x_train, y_train)
    positive_index = list(model.classes_).index(1)
    positive_probability = model.predict_proba(x_test)[:, positive_index]

    return {
        "model": model,
        "feature_columns": features.columns.tolist(),
        "excluded_columns": excluded,
        "automatic_identifier_columns": automatic_ids,
        "model_type": model_type,
        "train_rows": len(x_train),
        "test_rows": len(x_test),
        "y_test": y_test.to_numpy(),
        "positive_probability": positive_probability,
        "feature_importance": _feature_importance(model, model_type),
        "default_evaluation": evaluate_probabilities(y_test, positive_probability, 0.5),
    }

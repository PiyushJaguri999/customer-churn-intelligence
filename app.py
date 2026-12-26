from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_utils import (
    guess_positive_label,
    guess_target_column,
    identifier_columns,
    load_default_dataset,
    normalize_binary_target,
    quality_summary,
    segment_churn_summary,
)
from src.modeling import evaluate_probabilities, train_evaluate
from src.recommendations import customer_actions, risk_band

st.set_page_config(
    page_title="Customer Churn Intelligence",
    page_icon="📊",
    layout="wide",
)

st.title("Customer Churn Intelligence")
st.caption("Analyze churn patterns, evaluate a classifier, and review customer-level risk.")

with st.sidebar:
    st.header("Project controls")
    source = st.radio("Data source", ["Provided project dataset", "Upload a dataset"])
    uploaded_file = None
    if source == "Upload a dataset":
        uploaded_file = st.file_uploader(
            "Upload a CSV or Excel workbook",
            type=["csv", "xlsx"],
        )


def read_uploaded_file(uploaded):
    if uploaded is None:
        return None
    suffix = Path(uploaded.name).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(uploaded)
    workbook = pd.ExcelFile(BytesIO(uploaded.getvalue()))
    sheet = st.sidebar.selectbox("Worksheet", workbook.sheet_names)
    return pd.read_excel(BytesIO(uploaded.getvalue()), sheet_name=sheet)


if source == "Upload a dataset" and uploaded_file is None:
    st.info("Upload a CSV or Excel workbook to continue.")
    st.stop()

try:
    data = read_uploaded_file(uploaded_file) if uploaded_file is not None else load_default_dataset()
except Exception as exc:
    st.error(f"Could not read the selected file: {exc}")
    st.stop()

if data is None or data.empty:
    st.info("Upload a dataset or select the provided project dataset.")
    st.stop()

if source == "Provided project dataset":
    st.info("Using the supplied customer dataset. Customer_ID is excluded from the project export.")
else:
    st.info(f"Using uploaded file: {uploaded_file.name}")

with st.sidebar:
    target_guess = guess_target_column(data.columns)
    target_options = list(data.columns)
    target_index = target_options.index(target_guess) if target_guess in target_options else 0
    target_column = st.selectbox("Churn target column", target_options, index=target_index)

    target_values = list(pd.Series(data[target_column].dropna().unique()).tolist())
    if len(target_values) != 2:
        st.error("The selected churn target must have exactly two distinct values.")
        st.stop()
    guessed_positive = guess_positive_label(target_values)
    positive_index = target_values.index(guessed_positive)
    positive_label = st.selectbox(
        "Value meaning churned",
        target_values,
        index=positive_index,
        format_func=lambda value: str(value),
    )

    predictor_options = [c for c in data.columns if c != target_column]
    automatic_ids = identifier_columns(data, target_column)
    excluded_columns = st.multiselect(
        "Ignore columns",
        predictor_options,
        default=[c for c in automatic_ids if c in predictor_options],
        help="Identifiers are excluded automatically. Exclude fields that would reveal the target or are not available at prediction time.",
    )
    model_type = st.selectbox(
        "Classification model",
        ["Logistic regression", "Random forest"],
    )
    test_size_label = st.selectbox("Holdout test data", ["20%", "25%", "30%"], index=0)
    test_size = int(test_size_label[:-1]) / 100
    threshold = st.slider("Churn-risk threshold", 0.10, 0.90, 0.50, 0.05)

try:
    with st.spinner("Training the model and preparing the dashboard..."):
        fitted = train_evaluate(
            data=data,
            target_column=target_column,
            positive_label=positive_label,
            excluded_columns=excluded_columns,
            model_type=model_type,
            test_size=test_size,
        )
        churn_flags = normalize_binary_target(data[target_column].dropna(), positive_label)
except Exception as exc:
    st.error(f"Could not prepare the churn analysis: {exc}")
    st.stop()

tabs = st.tabs(["Overview", "Model evaluation", "Score a customer", "Project notes"])

with tabs[0]:
    st.subheader("Customer and churn overview")
    churn_rate = float(churn_flags.mean())
    churned_count = int(churn_flags.sum())
    top1, top2, top3, top4 = st.columns(4)
    top1.metric("Customers", f"{len(data):,}")
    top2.metric("Churned", f"{churned_count:,}")
    top3.metric("Churn rate", f"{churn_rate:.1%}")
    top4.metric("Fields", f"{len(data.columns)}")

    left, right = st.columns([1, 2])
    with left:
        counts = pd.DataFrame(
            {
                "Status": ["Retained", "Churned"],
                "Customers": [len(data) - churned_count, churned_count],
            }
        )
        fig = px.pie(
            counts,
            names="Status",
            values="Customers",
            hole=0.55,
            color="Status",
            color_discrete_map={"Retained": "#4F8A6B", "Churned": "#D56A5D"},
        )
        fig.update_layout(margin=dict(l=10, r=10, t=15, b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("**Churn by customer segment**")
        analysis_frame = data.loc[data[target_column].notna()].copy()
        analysis_frame["_churned_flag"] = churn_flags.to_numpy()
        segment_columns = [
            c for c in analysis_frame.columns
            if c not in {target_column, "_churned_flag"}
            and (
                analysis_frame[c].dtype == "object"
                or str(analysis_frame[c].dtype) == "category"
            )
            and 1 < analysis_frame[c].nunique(dropna=True) <= 20
        ]
        if segment_columns:
            default_segment = "Region" if "Region" in segment_columns else segment_columns[0]
            segment_column = st.selectbox(
                "Segment field",
                segment_columns,
                index=segment_columns.index(default_segment),
            )
            summary = segment_churn_summary(
                data,
                segment_column,
                target_column,
                positive_label,
            )
            plot_frame = summary.rename(
                columns={segment_column: "Segment", "Churn_Rate": "Churn rate (%)"}
            )
            fig = px.bar(
                plot_frame,
                x="Segment",
                y="Churn rate (%)",
                hover_data=["Customers", "Churned"],
                color="Churn rate (%)",
                color_continuous_scale="OrRd",
            )
            fig.update_layout(margin=dict(l=10, r=10, t=15, b=10), coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(plot_frame, use_container_width=True, hide_index=True)
        else:
            st.warning("No categorical segment field with a manageable number of values was found.")

    st.markdown("**Data quality snapshot**")
    st.dataframe(quality_summary(data), use_container_width=True, hide_index=True)
    missing = data.isna().sum()
    if missing.sum():
        st.caption("Missing values are imputed inside the training pipeline. Review fields with missing values before deployment.")
        st.dataframe(
            missing[missing > 0].rename("Missing values").reset_index(names="Field"),
            use_container_width=True,
            hide_index=True,
        )
    st.caption("Segment differences are descriptive associations. They do not establish that a feature causes churn.")

with tabs[1]:
    st.subheader("Holdout model evaluation")
    evaluation = evaluate_probabilities(
        fitted["y_test"],
        fitted["positive_probability"],
        threshold,
    )
    metrics = evaluation["metrics"]
    metric_cols = st.columns(5)
    for column, name in zip(metric_cols, ["Accuracy", "Precision", "Recall", "F1-score", "ROC AUC"]):
        value = metrics[name]
        column.metric(name, "—" if value is None else f"{value:.3f}")

    baseline = evaluate_probabilities(
        fitted["y_test"],
        [0.0] * len(fitted["y_test"]),
        0.5,
    )["metrics"]
    comparison = pd.DataFrame(
        [
            {"Model": model_type, **metrics},
            {"Model": "Always predict retained", **baseline},
        ]
    )
    st.markdown("**Model compared with an always-retained baseline**")
    st.dataframe(comparison, use_container_width=True, hide_index=True)

    st.caption(
        f"{model_type}; {fitted['train_rows']:,} training rows and "
        f"{fitted['test_rows']:,} holdout rows. Positive class: {positive_label}."
    )
    cm = evaluation["confusion_matrix"]
    matrix_fig = px.imshow(
        cm,
        text_auto=True,
        x=["Predicted retained", "Predicted churned"],
        y=["Actual retained", "Actual churned"],
        color_continuous_scale="Blues",
        aspect="auto",
        labels={"x": "", "y": "", "color": "Customers"},
    )
    matrix_fig.update_layout(title="Confusion matrix", margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(matrix_fig, use_container_width=True)
    st.caption("False negatives are churned customers the model misses. False positives are retained customers flagged for review.")

    st.markdown("**Most influential model features**")
    importance = fitted["feature_importance"]
    if importance.empty:
        st.info("Feature importance is unavailable for this model.")
    else:
        st.dataframe(importance, use_container_width=True, hide_index=True)
    st.caption(
        "Logistic regression values show coefficient magnitude and direction; "
        "random forest values show relative split importance. Neither proves causation."
    )

with tabs[2]:
    st.subheader("Score a customer profile")
    st.write("Enter a profile using the fields available to the model. The score is decision support, not an automatic action.")
    feature_columns = fitted["feature_columns"]
    with st.form("customer_scoring_form"):
        profile = {}
        left_fields, right_fields = st.columns(2)
        for index, column in enumerate(feature_columns):
            container = left_fields if index % 2 == 0 else right_fields
            series = data[column]
            label = str(column).replace("_", " ")
            with container:
                if pd.api.types.is_numeric_dtype(series):
                    numeric = pd.to_numeric(series, errors="coerce")
                    median = numeric.median()
                    default_value = float(median) if pd.notna(median) else 0.0
                    step = 1.0 if pd.api.types.is_integer_dtype(series) else 0.1
                    value = st.number_input(
                        label,
                        value=default_value,
                        step=step,
                        key=f"score_{column}",
                    )
                    if pd.api.types.is_integer_dtype(series):
                        value = int(round(value))
                    profile[column] = value
                else:
                    values = series.dropna().astype(str)
                    choices = values.value_counts().index.tolist()
                    if not choices:
                        profile[column] = st.text_input(label, key=f"score_{column}")
                    elif len(choices) <= 30:
                        profile[column] = st.selectbox(
                            label,
                            choices,
                            index=0,
                            key=f"score_{column}",
                        )
                    else:
                        profile[column] = st.text_input(
                            label,
                            value=str(choices[0]),
                            key=f"score_{column}",
                        )
        submitted = st.form_submit_button("Calculate churn risk")

    if submitted:
        profile_frame = pd.DataFrame([profile], columns=feature_columns)
        positive_index = list(fitted["model"].classes_).index(1)
        probability = float(fitted["model"].predict_proba(profile_frame)[0, positive_index])
        band = risk_band(probability, threshold)
        score_col, band_col = st.columns(2)
        score_col.metric("Estimated churn probability", f"{probability:.1%}")
        band_col.metric("Risk band", band)
        st.markdown("**Suggested review actions**")
        for action in customer_actions(profile, data, probability, threshold):
            st.write(f"- {action}")
        st.caption("Recommendations use relative patterns in the supplied data and require human review.")

with tabs[3]:
    st.subheader("Project scope and use")
    st.markdown(
        """
        - **Purpose:** identify churn patterns and provide a churn-risk estimate for review.
        - **Analytics:** churn KPIs, segment comparisons, model metrics, confusion matrix, and feature importance.
        - **Model:** preprocessing and classification run in a scikit-learn pipeline; the holdout split is stratified.
        - **Privacy:** customer identifiers are excluded automatically; this prototype does not persist uploaded data.
        - **Deployment:** package the Streamlit application in the supplied Docker image.
        - **Limitations:** model quality depends on the supplied dataset, target definition, and time period. Validate before operational use.
        """
    )
    st.markdown("**Suggested retention workflow**")
    st.write("Review high-risk profiles, understand the customer's context, choose a suitable action, and measure the outcome against a comparison group.")
    st.markdown("**Cloud design**")
    st.write("The current prototype is a single container. A production version could add managed storage, access controls, scheduled model monitoring, and an authenticated API.")

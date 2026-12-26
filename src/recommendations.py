from __future__ import annotations

import pandas as pd


def risk_band(probability: float, threshold: float = 0.5) -> str:
    if probability >= threshold:
        return "High"
    if probability >= threshold * 0.6:
        return "Moderate"
    return "Low"


def customer_actions(
    customer: dict,
    dataset: pd.DataFrame,
    probability: float,
    threshold: float = 0.5,
) -> list[str]:
    actions = []
    values = {str(key).lower(): value for key, value in customer.items()}

    def above_percentile(name_part: str, percentile: float = 0.75) -> bool:
        matches = [c for c in dataset.columns if name_part in str(c).lower()]
        if not matches:
            return False
        column = matches[0]
        try:
            value = float(values[str(column).lower()])
            cutoff = float(pd.to_numeric(dataset[column], errors="coerce").quantile(percentile))
            return value >= cutoff
        except (TypeError, ValueError):
            return False

    def below_percentile(name_part: str, percentile: float = 0.25) -> bool:
        matches = [c for c in dataset.columns if name_part in str(c).lower()]
        if not matches:
            return False
        column = matches[0]
        try:
            value = float(values[str(column).lower()])
            cutoff = float(pd.to_numeric(dataset[column], errors="coerce").quantile(percentile))
            return value <= cutoff
        except (TypeError, ValueError):
            return False

    if above_percentile("support_tickets"):
        actions.append("Review recent support cases and offer a follow-up where appropriate.")
    if below_percentile("satisfaction_score"):
        actions.append("Check recent feedback and ask what would improve the customer experience.")
    if above_percentile("days_since_last_purchase"):
        actions.append("Consider a relevant re-engagement message based on the customer's preferences.")
    if above_percentile("payment_failures"):
        actions.append("Check for billing friction and confirm the customer's preferred payment method.")
    if probability >= threshold:
        actions.append("Prioritize a human review before choosing a retention offer.")
    if not actions:
        actions.append("Review the customer context and choose a relevant, low-friction follow-up.")
    actions.append("Track the outcome and compare it with a suitable control group before scaling an offer.")
    return actions

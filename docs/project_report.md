# AI-Powered Customer Intelligence and Retention Platform

## Executive summary

This project provides an academic prototype for understanding customer churn and supporting retention review. It combines customer analytics, a supervised classification model, an interactive dashboard, and a container-based deployment design. It uses the supplied client customer dataset. The interface reports patterns and risk estimates for human review; it does not automate customer treatment.

## Problem statement

The client dataset contains customer attributes and a Churned outcome. The platform should summarize churn patterns, estimate churn risk for a customer profile, and present evidence that can inform retention actions.

## Scope

### Included

- Data profiling and churn-rate analysis
- Segment-level descriptive comparisons
- Binary churn classification
- Holdout evaluation with a confusion matrix and standard metrics
- Interactive customer scoring
- Human-reviewed retention suggestions
- Requirements, architecture, and Docker packaging

### Excluded

- Production customer outreach
- Automated discounts or account changes
- Competitor performance benchmarking
- Persistent customer database, authentication, and live CRM integration

## Dataset and quality

The Client Data Set workbook contains 2,200 customer rows and 15 columns. Customer_ID is a unique identifier and is excluded from the project export and model. The resulting project CSV contains 14 fields: 13 predictors and the Churned target.

The target distribution is 1,557 retained customers (No) and 643 churned customers (Yes), for an overall churn rate of 29.2%. The source has no blank cells, duplicate rows, or duplicate Customer_ID values.

The Alpha Data Dictionary supplies definitions for the fields. The Beta workbook provides blank project templates. Book1 was excluded because it is unrelated to customer churn.

## Feature dictionary

| Field | Meaning |
| --- | --- |
| Age_Group | Customer age band |
| Region | Operating region |
| Customer_Segment | Commercial segment |
| Tenure_Months | Months since acquisition |
| Monthly_Spend_INR | Average monthly spend |
| Transactions_90D | Transactions in the previous 90 days |
| Support_Tickets_90D | Support tickets in the previous 90 days |
| Avg_Response_Hours | Average support response time |
| Satisfaction_Score | Latest satisfaction rating, 1 to 5 |
| App_Logins_30D | Application logins in the previous 30 days |
| Days_Since_Last_Purchase | Recency of last purchase |
| Discount_Usage_Pct | Share of purchases using discounts |
| Payment_Failures_90D | Failed payments in the previous 90 days |
| Churned | Target label: Yes or No |

## Business KPIs

- Churn rate = churned customers / total customers × 100
- Segment churn rate = churned customers in segment / customers in segment × 100
- Retention rate = 100% − churn rate
- Future intervention lift = churn rate in comparison group − churn rate in intervention group

The last KPI should be calculated only after a controlled or otherwise defensible intervention comparison.

## Exploratory findings

In the supplied data, overall churn is 29.2%.

- Region: East has the highest observed churn rate at 32.3% (439 customers); Central has the lowest at 26.8% (418 customers), a 5.6 percentage-point difference.
- Customer segment: Growth is 30.1% (755 customers), Premium is 29.6% (729), and Value is 27.9% (716).
- Age group: 18–24 is 31.4% (439 customers); the 45–54 and 55+ groups are each 28.3%.

These are descriptive comparisons in one dataset. They do not show that region, age, or segment causes churn. Regional and segment differences should be checked against service and product context before choosing an intervention.

## Feature preparation and modelling

The application excludes identifier-like fields, splits the data into stratified training and holdout partitions, then fits preprocessing only on the training partition. Numeric features use median imputation and standardization. Categorical features use most-frequent imputation and one-hot encoding. The default model is logistic regression with balanced class weights; random forest is available for comparison.

## Evaluation

The live application run used an 80/20 stratified split, random_state 42, and a 0.50 threshold. Both models performed below the always-retained accuracy baseline. Their ROC AUC values are close to 0.5, so neither separates churners from retained customers well enough for operational decisions.

| Metric | Result |
| --- | --- |
| Always-retained baseline accuracy | 0.7068 |
| Logistic regression accuracy / precision / recall / F1 / ROC AUC | 0.5568 / 0.3350 / 0.5194 / 0.4073 / 0.5579 |
| Random forest accuracy / precision / recall / F1 / ROC AUC | 0.6727 / 0.3973 / 0.2248 / 0.2871 / 0.5755 |

The logistic regression confusion matrix is [[178, 133], [62, 67]] and the random forest confusion matrix is [[267, 44], [100, 29]], with rows ordered as actual retained/churned and columns as predicted retained/churned.

## Software and data architecture

The prototype is a Streamlit application with an in-memory data source, a scikit-learn preprocessing/model pipeline, and Plotly charts. Docker packages the application. See architecture.md for the component flow and deployment limits.

## Retention recommendations

1. Compare the East and Central customer experience and service conditions to understand the observed regional gap before targeting an intervention.
2. Review high-risk profiles alongside recent support history, customer feedback, purchase recency, and payment friction.
3. Pilot relevant retention actions with a comparison group and measure incremental retention before scaling.

These are hypotheses for a student demonstration. The dataset alone does not show that any action will reduce churn.

## Testing and demonstration evidence

The live review confirmed that the bundled dataset loaded, the target summary displayed 643 churned customers and a 29.2% rate, and the scoring form returned a 52.0% high-risk result for its prefilled profile. Upload handling, threshold recalculation, and container deployment still need separate verification. The supplied Beta workbook's test-case sheet is a blank template; record only checks actually run.

## Limitations and future work

- The data is a single supplied snapshot; it does not provide a time-based validation set.
- Churn labels may reflect a business definition that should be confirmed.
- Segment comparisons and feature importance are associations, not causal explanations.
- No competitor outcome data was supplied.
- Production use would require privacy review, authentication, monitoring, model-drift checks, and a controlled retention experiment.

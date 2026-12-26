# Project workbook answer sheet

This answer sheet follows the 12 activities in the supplied project workbook. It is based on the supplied client dataset and the prototype in this project folder. The student-detail fields and completion declaration remain for the student to complete. Model metrics and three functional checks were observed in the running app; two additional checks, screenshots, and a Docker build remain pending.

## Activity 1: Problem Definition and Scope

### Question 1: Business outcome and KPIs

The platform is intended to help the business identify churn patterns early and review suitable retention actions. The main outcome is a higher customer retention rate. KPIs are overall churn rate, segment churn rate, holdout-set churn recall and precision, and the retention lift from a later controlled intervention. The supplied snapshot has a 29.2% churn rate; this is a descriptive baseline, not a forecast.

### Question 2: Measurable outcome

For a future 90-day pilot, a proposed success target is to reduce churn by at least 2 percentage points in the intervention group relative to a comparable holdout group. Calculate lift as holdout churn rate minus intervention churn rate. This is a proposed target only; the supplied snapshot cannot establish intervention impact.

### Question 3: Out of scope

The prototype does not send offers, contact customers, change accounts, integrate with a CRM, or claim that a feature causes churn. It does not provide competitor performance comparisons because no competitor-level outcomes were supplied.

## Activity 2: Requirements Engineering

### Question 1: Functional requirements

- FR-01: Display customer count, churn count, overall churn rate, data-quality summary, and churn by a selected customer segment.
- FR-02: Accept customer attributes through a scoring form.
- FR-03: Return a churn probability, risk band, and review suggestions for the entered profile.
- FR-04: Accept a CSV or Excel dataset and let the user select its target and positive class.
- FR-05: Show holdout accuracy, precision, recall, F1-score, ROC AUC, and a confusion matrix.
- FR-06: Allow the user to select logistic regression or random forest and adjust the classification threshold.

### Question 2: Observable system behavior

Each requirement is expressed as visible behavior: the dashboard shows counts and rates; the upload control accepts a supported file; the scoring form accepts feature values; submitting the form displays a probability and risk band; the evaluation tab displays metrics and a confusion matrix; and the model/threshold controls change the analysis configuration.

### Question 3: Non-functional requirements

- Privacy: omit the supplied customer identifier from the bundled export, automatically exclude identifier-like uploaded fields from training, and do not persist uploaded data.
- Reliability: support the supplied 2,200-row dataset in a normal single-user academic demonstration.
- Usability: show clear target, positive-class, model, split, and threshold controls, with explanations of false positives and false negatives.
- Deployability: package the app and its dependencies in a Docker image.

## Activity 3: Dataset Understanding and Data Quality

### Question 1: Candidate predictors

Support_Tickets_90D, Satisfaction_Score, Days_Since_Last_Purchase, Payment_Failures_90D, Tenure_Months, Transactions_90D, and App_Logins_30D are plausible churn indicators because they describe service interactions, feedback, purchase recency, billing, relationship duration, and engagement. Region, Age_Group, Customer_Segment, Monthly_Spend_INR, Avg_Response_Hours, and Discount_Usage_Pct may help compare customer groups or behavior. These are hypotheses to evaluate, not causal claims.

### Question 2: Link features to possible behavior

More support tickets could indicate unresolved friction; lower satisfaction could signal a poor experience; longer time since purchase and fewer logins could reflect reduced engagement; payment failures could indicate billing difficulty; and short tenure could mean a newer relationship. These explanations are plausible interpretations only. The analysis must not state that any one feature caused a customer's churn.

### Question 3: Data-quality and balance issues

The source has 2,200 rows, no blank cells, no duplicate rows, and no duplicate Customer_ID values. The target has 643 Yes labels and 1,557 No labels, so churn is the minority class at 29.2%. Use stratified splitting and report precision, recall, F1-score, ROC AUC, and the confusion matrix; accuracy alone can hide missed churners. Confirm the business definition and timing of Churned before operational use. The dataset is a single snapshot and has no time-based validation period.

## Activity 4: Exploratory Business Analytics

### Question 1: Overall and segment churn

Overall churn = 643 / 2,200 × 100 = 29.2%. Region rates range from Central at 26.8% (418 customers) to East at 32.3% (439 customers). Customer_Segment rates are Growth 30.1% (755), Premium 29.6% (729), and Value 27.9% (716).

### Question 2: Churn-rate formula

For each group, churn rate = churned customers in that group / all customers in that group × 100. For East, 142 of 439 customers churned, giving 32.3%. For Central, 112 of 418 churned, giving 26.8%. The difference is approximately 5.6 percentage points.

### Question 3: Visualizations and business messages

The app includes a churn-status doughnut chart and a segment bar chart. The doughnut chart shows that about three in ten records are labeled churned. The region bar chart shows East above Central in this snapshot. The regional pattern is a reason to investigate service and product context; the chart does not show that region causes churn.

## Activity 5: Feature Preparation

### Question 1: Transformations

Remove Customer_ID from predictors. Split the target and predictors using a stratified 80/20 train/test split. Within the training pipeline, impute numeric values with the median and standardize them; impute categorical values with the most frequent category and one-hot encode them. Apply the fitted preprocessing to the holdout and scoring records.

### Question 2: Encoding, missing values, scaling, and leakage

The pipeline handles numeric and categorical fields separately. Numeric imputation and scaling, plus categorical imputation and one-hot encoding, are fitted only on training data to avoid information leakage. Unknown categories at scoring time are ignored by the encoder. The source currently has no missing cells, but the pipeline supports missing predictor values in later uploads.

### Question 3: Variables to exclude

Exclude Customer_ID because it uniquely identifies a record and offers no legitimate generalizable behavior signal. Exclude Churned from the predictors because it is the target. Also exclude any field collected after the churn decision or any direct proxy that reveals the outcome; none should be used unless its availability at prediction time is confirmed.

## Activity 6: Machine Learning Model Development

### Question 1: Selected algorithm

Logistic regression is the default classifier because it supports a binary outcome, works with numeric and one-hot encoded categorical features, and provides interpretable coefficient directions. Balanced class weights help account for the smaller churn class. The app also offers random forest as a comparison option.

### Question 2: Model choice

Logistic regression is a good first model for this tabular dataset and is relatively straightforward to explain. Random forest can capture nonlinear patterns and interactions but is less directly interpretable. Compare both using the same stratified split and metrics before choosing a final model; no comparison result is claimed in this answer sheet.

### Question 3: Train/test split

Use an 80/20 stratified split with random_state 42. For 2,200 records this gives 1,760 training rows and 440 holdout rows, preserving approximately the 29.2% churn share in each partition. The holdout rows are not used to fit preprocessing or the model.

## Activity 7: Model Evaluation and Interpretation

### Question 1: Evaluation metrics

The application reports accuracy, precision, recall, F1-score, ROC AUC, and the confusion matrix. At the 0.50 threshold, logistic regression scored accuracy 0.5568, precision 0.3350, recall 0.5194, F1-score 0.4073, and ROC AUC 0.5579. Random forest scored 0.6727, 0.3973, 0.2248, 0.2871, and 0.5755. An always-retained baseline scored 0.7068 accuracy, 0 churn precision, 0 churn recall, 0 F1, and 0.5000 ROC AUC. Both trained models are weak on this dataset and have lower accuracy than the baseline.

### Question 2: Confusion matrix

The logistic regression confusion matrix is 178 true retained, 133 false churn alerts, 62 missed churners, and 67 correctly identified churners. The random forest matrix is 267 true retained, 44 false churn alerts, 100 missed churners, and 29 correctly identified churners. The app labels actual and predicted classes and recalculates the matrix when the decision threshold changes.

### Question 3: Costly error

A false negative is a churned customer the model misses, which can prevent timely review. A false positive is a retained customer flagged for review, which can waste staff time or lead to unnecessary offers. The relative cost depends on contact cost, discount margin, and customer experience. For an early-warning workflow, recall may be prioritized while monitoring the false-positive rate and intervention cost.

## Activity 8: Software and Data Architecture

### Question 1: Components and data flow

The Streamlit interface loads the bundled CSV or an uploaded CSV/Excel sheet. Data utilities identify target and identifier fields and summarize data quality. The modeling module creates a stratified split, preprocesses predictors, trains the selected classifier, and returns evaluation outputs. The dashboard displays analytics and the scoring form sends a profile to the fitted model. Recommendation logic turns risk and relative feature signals into human-review suggestions. Docker packages the app. See docs/architecture.md.

### Question 2: Separate responsibilities

The interface handles controls, forms, and charts. Data utilities handle loading, target mapping, identifier detection, and segment summaries. The model module handles preprocessing, fitting, scoring, and evaluation. The recommendation module creates suggested review actions. The CSV is the data source; the prototype does not use persistent database storage.

### Question 3: Module boundaries

The prototype separates functionality into app.py, src/data_utils.py, src/modeling.py, and src/recommendations.py. The Streamlit interface calls module functions through Python imports. A production design could expose a versioned prediction API between the interface and model service and a separate storage interface, but those services are not implemented.

## Activity 9: Application Prototype Development

### Question 1: Prototype features

The source code provides a customer overview, churn-rate charts by segment, a data-quality summary, a model-evaluation tab, an interactive customer-scoring form, and suggested review actions. It accepts CSV and Excel uploads and supports logistic regression and random forest. The app should be launched and demonstrated before claiming that runtime behavior has been validated.

### Question 2: Feature-to-requirement mapping

- Dashboard KPIs and segment charts → FR-01
- CSV/Excel upload and target selection → FR-04
- Customer attribute entry → FR-02
- Probability, risk band, and suggested actions → FR-03
- Holdout metrics and confusion matrix → FR-05
- Model and threshold controls → FR-06
- Identifier exclusion and in-memory handling → NFR-02
- Docker packaging → deployability requirement

### Question 3: Customer-to-action flow

The user enters the model's customer attributes and submits the form. The trained pipeline produces a churn probability. The chosen threshold maps that probability to a risk band. The app suggests checks such as reviewing support history or billing friction when those fields are unusually high relative to the dataset. A person reviews the account context and decides whether to act; the app does not contact the customer.

## Activity 10: Cloud-Native Design and Packaging

### Question 1: Containerization and deployment

Build the supplied Dockerfile to install dependencies and copy the application and project dataset into one image. Run the container with port 8501 published. For a cloud demonstration, use a managed container service, restrict access, and configure resource limits. Production scaling requires a separate service design.

### Question 2: Service, model, configuration, and data

The application service is the Streamlit container. It trains the selected model when the app starts or reruns, so no serialized model artifact is required by this prototype. Configuration comes from visible app controls. The bundled CSV supplies default data; uploaded data remains in process memory. Persistent storage is not implemented.

### Question 3: Scale, secrets, and monitoring

The academic prototype is a single container and is intended for a normal demonstration load. A production version should use authenticated access, environment-based configuration, a managed secret store, encrypted transport, monitored resource use, prediction logging with privacy controls, data-quality checks, and model-drift alerts. Do not place credentials in source code or the image.

## Activity 11: Testing and Validation

Three checks were observed in the live application review. Two more checks still need execution before submission.

| Test ID | Scenario | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| TC-01 | Load the bundled customer dataset. | 2,200 customer rows and expected fields appear. | 2,200 rows and 14 fields displayed. | Pass |
| TC-02 | Select Churned with Yes as the positive class. | Dashboard shows 643 churned customers and about 29.2% churn. | 643 churned and 29.2% displayed. | Pass |
| TC-03 | Enter a complete customer profile and submit. | A probability, risk band, and review suggestions appear. | Prefilled profile returned 52.0%, High, and review suggestions. | Pass |
| TC-04 | Upload a dataset with missing predictor values. | App completes training and displays dashboard and evaluation. | Not run. | Pending |
| TC-05 | Change the churn-risk threshold. | Confusion matrix and threshold-dependent metrics recalculate. | Not run. | Pending |

### Question 1: Execute tests

Three of the five listed checks were observed in the live app review and passed. TC-04 and TC-05 remain pending.

### Question 2: Expected versus actual

For each check, compare the expected result with the observed display. TC-01 through TC-03 passed in the live review. TC-04 and TC-05 still need actual results.

### Question 3: Defects and limitations

The observed dataset overview, model evaluation, and scoring flow completed without a visible browser error. The application has not yet been checked with an uploaded file or changed threshold. The model metrics are weak, and the single-snapshot dataset limits time-based validation.

## Activity 12: Final Demonstration and Recommendations

### Question 1: Evidence-based findings

1. Overall observed churn is 29.2%: 643 of 2,200 customers.
2. East has 32.3% churn and Central has 26.8%, a 5.6 percentage-point difference.
3. Growth has 30.1% churn and Value has 27.9%, a 2.2 percentage-point difference.

### Question 2: Evidence references

Findings 1–3 come from the target and segment summaries in the supplied customer dataset. Activity 7 reports the observed holdout metrics and confusion matrices for both trained models and the always-retained baseline. In Activity 11, TC-01 through TC-03 passed in the live review; TC-04 and TC-05 remain pending.

### Question 3: Retention actions and future enhancements

Retention actions:

1. Review the East/Central service and product context to understand the observed difference before setting region-specific actions.
2. For high-risk profiles, review recent support cases, feedback, purchase recency, and billing friction, then choose a relevant human-led follow-up.
3. Pilot each retention action against a comparison group and measure incremental retention before scaling.

Future technical enhancements:

1. Add time-based validation, scheduled data-quality checks, model monitoring, and a controlled retraining process.
2. Add authenticated access and a versioned prediction API backed by governed, access-controlled storage.

## Final project evidence checklist

| Evidence | Current location or status |
| --- | --- |
| Source code / repository | This project folder; app.py and src/ |
| Working prototype / demonstration | Implemented; demonstration still needs to be run |
| Architecture diagram / description | docs/architecture.md |
| Model evaluation output | Metrics and confusion matrices in Activity 7 |
| Requirements and test evidence | docs/requirements.md; 3 observed checks passed, 2 pending |
| Screenshots / deployment evidence | Capture screenshots; Docker container build is not verified |

The student should complete personal details and sign the workbook declaration only after performing and reviewing the work.

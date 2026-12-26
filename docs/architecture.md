# Application architecture

## Components

1. **Streamlit interface**
   - Loads the bundled CSV or an uploaded CSV/Excel worksheet.
   - Collects target, positive class, exclusions, model, split, and threshold settings.
   - Displays the dashboard, evaluation, customer scoring, and project notes.

2. **Analytics and model pipeline**
   - Profiles missingness and duplicates.
   - Separates numeric and categorical features.
   - Imputes missing values and scales numeric data.
   - One-hot encodes categories.
   - Fits logistic regression or random forest using a stratified train/test split.
   - Calculates classification metrics and feature importance.

3. **Data source**
   - Bundled customer CSV for repeatable demonstrations.
   - Optional uploaded CSV or Excel workbook.
   - Data is held in the running application process and is not written to a database.

4. **Container**
   - Docker image contains the Python app and dependency ranges.
   - Streamlit listens on port 8501.

## Data flow

Browser input → Streamlit controls → in-memory dataset → train/test preprocessing pipeline → dashboard and risk score → human review.

## Deployment design

For an academic demonstration, run one Docker container with the project dataset mounted or included. A production deployment should add authentication, encrypted transport, role-based access, managed storage with retention rules, secret management, monitoring, and a model refresh process. Those services are future architecture items; they are not implemented in this prototype.

## Model boundaries

The application predicts the selected positive target class. The score is an association-based estimate from the supplied features. It does not establish why an individual customer churns and must not trigger an automatic intervention.

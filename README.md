# Customer Churn Intelligence

A BCA Semester 6 major-project prototype for exploring customer churn, training a classification model, and reviewing possible retention actions.

## Start the app

1. Install Python 3.11 or newer.
2. Open a terminal in this folder.
3. Install dependencies:

       py -3.11 -m venv .venv
       .\.venv\Scripts\Activate.ps1
       python -m pip install -r requirements.txt

4. Launch the dashboard:

       streamlit run app.py

The app opens in a browser. It loads the supplied customer dataset by default. Use the sidebar to upload a CSV or Excel workbook, choose the churn target and positive label, exclude columns, select a model, and set the holdout split and risk threshold.

## What it includes

- Customer and churn overview with segment comparisons
- Logistic regression and random forest options
- Train/test preprocessing pipeline with missing-value handling and categorical encoding
- Accuracy, precision, recall, F1-score, ROC AUC, and confusion matrix
- Feature importance and an interactive customer scoring form
- Human-reviewed retention suggestions
- Docker packaging and project documentation
- A response sheet mapped to all 12 workbook activities

## Dataset

The bundled CSV is derived from the supplied Client Data Set workbook. It contains 2,200 customer rows and omits Customer_ID because it is an identifier, not a predictive feature. The target is Churned, where Yes is the positive class. See data/README.md and docs/project_report.md for provenance and analysis notes.

The Alpha workbook provides field definitions. The Beta workbook provides a blank requirements, test-case, and model-evaluation template. Neither contains competitor performance observations, so this project makes no competitor benchmark claims. Book1 was excluded because its content does not match the churn project.

The completed workbook is Completed_Project_Workbook.docx, with its editable answer sheet in docs/workbook_answers.md. It records the observed holdout metrics and three passed live application checks. Missing-value upload and threshold recalculation checks remain pending; screenshots still need to be captured, and the Docker build is unverified.

## Docker

Build and run the container from this folder:

       docker build -t customer-churn-intelligence .
       docker run --rm -p 8501:8501 customer-churn-intelligence

Then open http://localhost:8501.

## Important limitations

This is an academic decision-support prototype. A churn score is not a causal explanation or an automatic retention decision. Confirm the target definition, validate the model on future or independently held-out data, review privacy and access controls, and measure retention interventions before operational use.

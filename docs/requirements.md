# Requirements and acceptance criteria

| ID | Type | Requirement | Acceptance criteria | Evidence |
| --- | --- | --- | --- | --- |
| FR-01 | Functional | Dashboard displays core customer KPIs. | Customer count, churn count, churn rate, data-quality summary, and at least one segment comparison appear for a valid dataset. | Overview tab and dataset profile. |
| FR-02 | Functional | System accepts customer attributes for churn prediction. | User can enter values for the model feature fields in the scoring form. | Score a customer tab. |
| FR-03 | Functional | System returns churn-risk output. | Submitting a profile displays a probability, risk band, and suggested review actions. | Score result on the scoring tab. |
| NFR-01 | Non-functional | Application responds reliably under normal academic demonstration load. | The app supports the 2,200-row supplied dataset and a single interactive session on a standard laptop. Measure response time during the demonstration. | Demonstration record to be added after execution. |
| NFR-02 | Non-functional | Solution avoids exposing personally identifiable information. | Customer_ID is excluded from the bundled CSV and model features; uploaded identifiers are excluded from training automatically; no uploaded data is persisted by the prototype. | Data export and source code. |

## User stories

- As a student, I can inspect churn across customer segments so I can describe observed patterns.
- As an analyst, I can evaluate a churn classifier on a holdout set so I can discuss its errors.
- As a retention user, I can enter a customer profile and review a risk estimate with suggested next steps.
- As a reviewer, I can trace requirements to the app screens and model outputs.

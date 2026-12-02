# JanSeva AI - System Architecture

## Architecture Overview

JanSeva AI follows a layered application architecture.

## Presentation Layer

Technologies:
- Streamlit
- CSS
- Plotly

Responsibilities:
- Display application screens.
- Accept user input.
- Display interactive visualizations.
- Present AI recommendations.

## Application Layer

Technology:
- Python

Responsibilities:
- Validate user input.
- Implement business rules.
- Coordinate database operations.
- Coordinate AI predictions.
- Handle application errors.

## AI Layer

Technologies:
- Scikit-learn
- TF-IDF
- Joblib

Responsibilities:
- Transform complaint text.
- Predict the appropriate department.
- Return model probabilities when supported.
- Require human review.

## Data Access Layer

Technologies:
- SQLite
- Python sqlite3
- Pandas

Responsibilities:
- Create grievance records.
- Retrieve grievance information.
- Update complaint status.
- Execute analytical queries.
- Maintain transaction integrity.

## Data Storage Layer

Components:
- SQLite relational database.
- Synthetic CSV datasets.
- Trained Joblib model.
- Model metadata.
- Evaluation reports.

## Future Production Requirements

- Authentication and role-based authorization.
- Audit logging.
- Secure hosting.
- Privacy protection.
- Independent real-world model validation.
- Database backup and recovery.
- Monitoring and incident management.

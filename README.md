
# JanSeva AI

### Intelligent Citizen Grievance Management & Public Services Analytics Platform

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Scikit--learn-orange)
![Status](https://img.shields.io/badge/Status-Educational%20Prototype-blue)

## Executive Summary

JanSeva AI is an independent educational proof of concept
designed to demonstrate how artificial intelligence,
data analytics and digital technologies can support
citizen grievance management and public service monitoring.

The platform integrates natural language processing,
relational database management, interactive business
intelligence dashboards and a citizen-facing application.

It is not affiliated with any government organization
or consulting company.

## Business Problem

Public service grievance management can involve challenges
such as:

- Manual complaint classification.
- Delays in identifying responsible departments.
- Limited operational visibility.
- Long-pending grievance backlogs.
- Fragmented performance reporting.
- Difficulty monitoring citizen satisfaction.

JanSeva AI explores a centralized, analytics-driven
approach to these challenges.

## Project Objectives

- Suggest departments using AI-based complaint classification.
- Enable citizen grievance submission and tracking.
- Support grievance review and status management.
- Monitor operational performance through executive KPIs.
- Analyze SLA compliance and backlog aging.
- Generate analytical reports for decision support.
- Demonstrate responsible AI and software quality practices.

## Key Features

### Citizen Portal

- Grievance submission.
- AI-assisted department recommendation.
- Unique grievance tracking.
- Citizen satisfaction feedback.

### Officer Workspace

- Grievance review.
- Department reassignment.
- Status management.
- Operational monitoring.

### Executive Intelligence

- Dynamic performance indicators.
- Monthly complaint trends.
- Month-over-month analysis.
- Department benchmarking.
- SLA compliance monitoring.
- Backlog aging.
- Geographic drill-down.
- Citizen satisfaction analysis.
- Rule-based business insights.
- Downloadable analytical reports.

## System Architecture

```mermaid
flowchart TD
    A[Citizen] --> B[Streamlit Application]
    C[Officer] --> B
    D[Executive] --> B

    B --> E[Python Business Logic]

    E --> F[NLP Classification Engine]
    E --> G[SQLite Database]

    G --> H[Analytics Engine]
    H --> I[Interactive BI Dashboard]

    F --> J[Department Recommendation]
    J --> B

    I --> K[Executive Reports]
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analytics | Pandas, NumPy |
| Database | SQLite, SQL |
| Machine Learning | Scikit-learn |
| NLP | TF-IDF |
| Visualization | Matplotlib, Seaborn, Plotly |
| Application | Streamlit |
| Development | VS Code, Jupyter |
| Testing | PyTest |
| Version Control | Git, GitHub |
| Consulting | Business Research, PowerPoint |

## Dataset

The project uses synthetic demonstration data.

### Grievance Dataset

- Target records: 1,000
- Departments: 8
- States: 5
- Districts: 25

### NLP Training Dataset

- Target records: 2,400
- Department classes: 8
- Base complaint templates: 120

Synthetic data is used for educational purposes.
It does not represent actual government performance
or real citizen complaints.

## Machine Learning Approach

The classification workflow includes:

1. Synthetic complaint generation.
2. Data validation and preprocessing.
3. Template-group-aware dataset splitting.
4. TF-IDF feature extraction.
5. Classification model training.
6. Cross-validation and model comparison.
7. Held-out model evaluation.
8. Model serialization.
9. AI-assisted department recommendation.

### Evaluation Metrics

- Accuracy.
- Macro Precision.
- Macro Recall.
- Macro F1-score.
- Confusion Matrix.

Refer to the model reports for verified evaluation results.

Synthetic evaluation results should not be interpreted
as evidence of real-world classification performance.

## Business Intelligence KPIs

| KPI | Definition |
|---|---|
| Total Grievances | Number of submitted complaints |
| Resolution Rate | Resolved complaints / total complaints |
| Pending Rate | Pending complaints / total complaints |
| Average Resolution Time | Mean duration of resolved cases |
| Citizen Satisfaction | Mean valid feedback rating |
| SLA Compliance | Eligible resolved cases meeting target |
| Unresolved Backlog | All complaints not yet resolved |
| Critical Unresolved | Unresolved critical-priority cases |

SLA targets are configurable demonstration assumptions,
not official government service standards.

## SQL Analytics

The project demonstrates:

- SELECT and filtering.
- Aggregate functions.
- GROUP BY and HAVING.
- SQL joins.
- Subqueries.
- Common Table Expressions.
- Window functions.
- Ranking functions.
- Date-based analytics.
- Reusable analytical views.
- Database indexing.
- Data integrity validation.

## Installation

Clone the repository:

```bash
git clone https://github.com/niteeshgithub52/JanSeva-AI.git
cd JanSeva-AI
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Rebuild Project Resources

If the required datasets, database or model are missing:

```bash
python src/generate_dataset.py
python src/generate_nlp_dataset.py
```

Run the data cleaning notebook:

```text
notebooks/01_data_cleaning_eda.ipynb
```

Then execute:

```bash
python src/create_database.py
python src/train_model.py
```

Create the analytical SQL views:

```bash
sqlite3 -bail database/janseva.db < database/analytics_queries.sql
```

## Run the Application

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open:

http://localhost:8501

## Testing

Run the automated test suite:

```bash
python -m pytest
```

Generate the coverage report:

```bash
python -m pytest --cov=src --cov=dashboard --cov-report=term-missing
```

Testing documentation is available in the tests directory.

## Project Screenshots

Add verified screenshots of the working application
to the screenshots directory.

Suggested screenshots:

- Executive Overview.
- Citizen Grievance Submission.
- AI Department Recommendation.
- Officer Workspace.
- Executive Intelligence Dashboard.
- SLA and Backlog Analysis.
- Geographic Heatmap.
- Machine Learning Evaluation.

## Business Consulting Deliverables

The project includes documentation covering:

- Problem statement.
- Secondary research.
- Business requirements.
- Stakeholder analysis.
- KPI definitions.
- UI/UX design.
- Quality assurance.
- Consulting presentation.

## Responsible AI

AI recommendations are intended to support human review.

The model is trained on synthetic complaint templates
and may produce incorrect predictions on unfamiliar,
ambiguous or multilingual complaints.

The system should not be used to make autonomous
public service decisions.

## Known Limitations

- Synthetic training and analytical datasets.
- Limited real-world model validation.
- English-focused complaint classification.
- No production-grade authentication.
- No complete role-based authorization.
- Incomplete audit logging.
- SQLite-based local prototype.
- No verified real-world business impact.

## Future Enhancements

- Multilingual NLP.
- Representative real-world datasets.
- Role-based access control.
- Comprehensive audit logging.
- Cloud database integration.
- Secure REST APIs.
- Accessibility testing.
- Stakeholder-led pilot evaluation.

## Author

**Mallela Niteesh Kumar**

B.Tech - Computer Science and Engineering

Microsoft Certified: Fabric Analytics Engineer Associate

Interests: Data Analytics, Business Intelligence,
Artificial Intelligence and Technology Consulting.

- GitHub: https://github.com/niteeshgithub52
- LinkedIn: https://www.linkedin.com/in/niteesh-kumar-mallela-435350247/
- Portfolio: https://niteeshgithub52.github.io/niteesh-portfolio/

## Disclaimer

This project is an independent educational prototype.
It is not an official government grievance platform
and is not affiliated with Deloitte or any government agency.

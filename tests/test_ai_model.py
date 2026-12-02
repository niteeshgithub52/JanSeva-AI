# ============================================================
# JANSEVA AI - AI MODEL TESTING
# ============================================================

from pathlib import Path

import pytest

from src.predict_department import load_metadata, predict_department

PROJECT_ROOT = Path(__file__).resolve().parent.parent


VALID_DEPARTMENTS = [
    "Water Supply",
    "Electricity",
    "Municipal Services",
    "Healthcare",
    "Transport",
    "Education",
    "Revenue Services",
    "Sanitation",
]


# ============================================================
# 1. MODEL FILE VALIDATION
# ============================================================


def test_model_file_exists():

    model_path = PROJECT_ROOT / "models" / "department_classifier.joblib"

    assert model_path.exists()


def test_model_metadata():

    metadata = load_metadata()

    assert metadata

    assert "model_name" in metadata


# ============================================================
# 2. PREDICTION RESPONSE VALIDATION
# ============================================================


def test_prediction_response():

    result = predict_department("There is no drinking water in our area.")

    assert isinstance(result, dict)

    required_keys = [
        "complaint",
        "predicted_department",
        "model_probability",
        "reason",
        "alternatives",
    ]

    for key in required_keys:
        assert key in result


# ============================================================
# 3. DEPARTMENT VALIDATION
# ============================================================


@pytest.mark.parametrize(
    "complaint",
    [
        "There is no water supply in our street.",
        "The power supply has stopped since morning.",
        "The road has several dangerous potholes.",
        "The hospital has insufficient medical staff.",
        "The public bus is not arriving on time.",
        "The school classrooms require repairs.",
        "My land ownership certificate is delayed.",
        "Garbage has not been collected for several days.",
    ],
)
def test_valid_department_prediction(complaint):

    result = predict_department(complaint)

    department = result["predicted_department"]

    assert department is None or department in VALID_DEPARTMENTS


# ============================================================
# 4. PROBABILITY VALIDATION
# ============================================================


def test_probability_range():

    result = predict_department("The electricity supply has been interrupted.")

    probability = result["model_probability"]

    if probability is not None:
        assert 0 <= probability <= 100


# ============================================================
# 5. REPRODUCIBILITY
# ============================================================


def test_prediction_consistency():

    complaint = "Garbage collection has stopped in our area."

    first = predict_department(complaint)

    second = predict_department(complaint)

    assert first["predicted_department"] == second["predicted_department"]

    assert first["model_probability"] == second["model_probability"]


# ============================================================
# 6. MODEL METRICS VALIDATION
# ============================================================


def test_model_metrics_range():

    metadata = load_metadata()

    metrics = metadata.get("test_metrics", {})

    required_metrics = [
        "Test_Accuracy",
        "Test_Precision_Macro",
        "Test_Recall_Macro",
        "Test_F1_Macro",
    ]

    for metric in required_metrics:
        assert metric in metrics

        assert 0 <= metrics[metric] <= 1

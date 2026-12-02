# ============================================================
# JANSEVA AI
# AUTOMATIC CITIZEN COMPLAINT CLASSIFICATION
# ============================================================

import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np

# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = PROJECT_ROOT / "models" / "department_classifier.joblib"

METADATA_PATH = PROJECT_ROOT / "models" / "model_metadata.json"

# Illustrative review threshold.
# This is not a validated government routing standard.

PROBABILITY_THRESHOLD = 0.60


# ============================================================
# 2. LOAD TRAINED MODEL
# ============================================================


@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained model not found. Run python src/train_model.py first."
        )

    model = joblib.load(MODEL_PATH)

    return model


# ============================================================
# 3. LOAD MODEL METADATA
# ============================================================


def load_metadata():

    if not METADATA_PATH.exists():
        return {}

    with open(METADATA_PATH, "r") as file:
        return json.load(file)


# ============================================================
# 4. VALIDATE COMPLAINT
# ============================================================


def validate_complaint(complaint):

    if not isinstance(complaint, str):
        raise TypeError("Complaint must be text.")

    complaint = complaint.strip()

    if not complaint:
        raise ValueError("Complaint cannot be empty.")

    if len(complaint.split()) < 3:
        raise ValueError(
            "Please provide at least three words describing your complaint."
        )

    if len(complaint) > 5000:
        raise ValueError("Complaint is too long.")

    return complaint


# ============================================================
# 5. PREDICT DEPARTMENT
# ============================================================


def predict_department(complaint):

    complaint = validate_complaint(complaint)

    model = load_model()

    vectorizer = model.named_steps["tfidf"]

    vector = vectorizer.transform([complaint])

    # Reject text with no recognized vocabulary.

    if vector.nnz == 0:
        return {
            "complaint": complaint,
            "predicted_department": None,
            "model_probability": None,
            "review_required": True,
            "routing_status": "Manual Review",
            "reason": ("No recognized vocabulary was found in the complaint."),
            "alternatives": [],
        }

    prediction = model.predict([complaint])[0]

    result = {
        "complaint": complaint,
        "predicted_department": str(prediction),
        "model_probability": None,
        "review_required": True,
        "routing_status": "Manual Review",
        "reason": ("Synthetic model recommendation requires human verification."),
        "alternatives": [],
    }

    # Probability-supported models

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba([complaint])[0]

        classes = model.classes_

        predicted_index = np.where(classes == prediction)[0][0]

        probability = float(probabilities[predicted_index])

        result["model_probability"] = round(probability * 100, 2)

        top_indices = np.argsort(probabilities)[::-1][:3]

        result["alternatives"] = [
            {
                "department": str(classes[index]),
                "probability": round(float(probabilities[index]) * 100, 2),
            }
            for index in top_indices
        ]

        if probability < PROBABILITY_THRESHOLD:
            result["reason"] = (
                "Low model probability. Manual classification recommended."
            )

        else:
            result["routing_status"] = "AI Recommendation"

            result["reason"] = (
                "Department suggested by the AI model. "
                "Human approval is still required."
            )

    # Models without probability estimates

    elif hasattr(model, "decision_function"):
        scores = model.decision_function([complaint])[0]

        classes = model.classes_

        top_indices = np.argsort(scores)[::-1][:3]

        result["alternatives"] = [
            {
                "department": str(classes[index]),
                "decision_score": round(float(scores[index]), 4),
            }
            for index in top_indices
        ]

        result["reason"] = (
            "Selected model does not provide "
            "probability estimates. "
            "Manual verification is required."
        )

    return result


# ============================================================
# 6. DISPLAY PREDICTION
# ============================================================


def display_prediction(result):

    print("\n" + "=" * 60)

    print("JANSEVA AI - PREDICTION RESULT")

    print("=" * 60)

    print("Complaint:", result["complaint"])

    print("Predicted Department:", result["predicted_department"])

    if result["model_probability"] is not None:
        print("Model Probability:", f"{result['model_probability']:.2f}%")

    else:
        print("Model Probability: Not available")

    print("Routing Status:", result["routing_status"])

    print("Human Review Required:", result["review_required"])

    print("Reason:", result["reason"])

    if result["alternatives"]:
        print("\nTop Department Suggestions:")

        for index, alternative in enumerate(result["alternatives"], start=1):
            print(f"{index}. {alternative['department']}", end="")

            if "probability" in alternative:
                print(f" - {alternative['probability']:.2f}%")

            else:
                print(f" - Score: {alternative['decision_score']}")

    print("=" * 60)


# ============================================================
# 7. INTERACTIVE TERMINAL APPLICATION
# ============================================================


def main():

    metadata = load_metadata()

    print("=" * 60)

    print("WELCOME TO JANSEVA AI")

    print("Intelligent Citizen Grievance Classification")

    print("=" * 60)

    print("Model:", metadata.get("model_name", "Unknown"))

    print("\nEnter your complaint below.")

    print("Type 'exit' to close the application.")

    while True:
        try:
            complaint = input("\nEnter citizen complaint: ").strip()

            if complaint.lower() in ["exit", "quit"]:
                print("\nThank you for using JanSeva AI.")

                break

            result = predict_department(complaint)

            display_prediction(result)

        except (ValueError, TypeError) as error:
            print("Invalid input:", error)

        except (KeyboardInterrupt, EOFError):
            print("\nApplication closed.")

            break

        except Exception as error:
            print("Prediction failed:", error)

            break


if __name__ == "__main__":
    main()

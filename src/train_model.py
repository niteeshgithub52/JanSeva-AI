# ============================================================
# JANSEVA AI
# PHASE 6 - PART 2: MACHINE LEARNING MODEL TRAINING
# ============================================================

import json
import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import (
    StratifiedGroupKFold,
    cross_validate,
    train_test_split,
)
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

RANDOM_STATE = 42

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "nlp_training_dataset.csv"

MODEL_DIR = PROJECT_ROOT / "models"

REPORT_DIR = MODEL_DIR / "reports"

MODEL_PATH = MODEL_DIR / "department_classifier.joblib"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


# ============================================================
# 2. LOAD AND VALIDATE DATASET
# ============================================================


def load_dataset():

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    required_columns = ["Complaint_ID", "Complaint", "Department", "Template_Group"]

    missing_columns = [
        column for column in required_columns if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    if df[required_columns].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    df["Complaint"] = df["Complaint"].str.strip()

    if df["Complaint"].eq("").any():
        raise ValueError("Dataset contains empty complaints.")

    if df["Complaint"].duplicated().any():
        raise ValueError("Dataset contains duplicate complaints.")

    group_labels = df.groupby("Template_Group")["Department"].nunique()

    if group_labels.gt(1).any():
        raise ValueError("A template group has multiple labels.")

    if df["Department"].nunique() != 8:
        raise ValueError("Expected eight departments.")

    print("\nDataset loaded successfully.")

    print("Dataset shape:", df.shape)

    print("\nDepartment distribution:")

    print(df["Department"].value_counts())

    return df


# ============================================================
# 3. LEAKAGE-AWARE TRAIN-TEST SPLIT
# ============================================================


def split_dataset(df):

    groups = df[["Template_Group", "Department"]].drop_duplicates()

    train_groups, test_groups = train_test_split(
        groups, test_size=0.20, random_state=RANDOM_STATE, stratify=groups["Department"]
    )

    train_df = df[df["Template_Group"].isin(train_groups["Template_Group"])].copy()

    test_df = df[df["Template_Group"].isin(test_groups["Template_Group"])].copy()

    group_overlap = set(train_df["Template_Group"]).intersection(
        set(test_df["Template_Group"])
    )

    text_overlap = set(train_df["Complaint"]).intersection(set(test_df["Complaint"]))

    if group_overlap or text_overlap:
        raise ValueError("Train-test data leakage detected.")

    print("\nTRAIN-TEST SPLIT")

    print("=" * 50)

    print("Training records:", len(train_df))

    print("Testing records:", len(test_df))

    print("Training template groups:", train_df["Template_Group"].nunique())

    print("Testing template groups:", test_df["Template_Group"].nunique())

    print("Template overlap:", len(group_overlap))

    print("Exact text overlap:", len(text_overlap))

    train_df[["Complaint_ID", "Template_Group", "Department"]].to_csv(
        REPORT_DIR / "training_split.csv", index=False
    )

    test_df[["Complaint_ID", "Template_Group", "Department"]].to_csv(
        REPORT_DIR / "testing_split.csv", index=False
    )

    return train_df, test_df


# ============================================================
# 4. DEFINE MACHINE LEARNING MODELS
# ============================================================


def get_models():

    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=2000, random_state=RANDOM_STATE
        ),
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.5),
        "Linear SVM": LinearSVC(max_iter=5000, random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, random_state=RANDOM_STATE, n_jobs=-1
        ),
    }

    return models


# ============================================================
# 5. CREATE MACHINE LEARNING PIPELINE
# ============================================================


def create_pipeline(model):

    pipeline = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    ngram_range=(1, 2),
                    max_features=5000,
                    min_df=2,
                    sublinear_tf=True,
                ),
            ),
            ("classifier", model),
        ]
    )

    return pipeline


# ============================================================
# 6. GROUP-AWARE CROSS-VALIDATION
# ============================================================


def compare_models(train_df):

    X_train = train_df["Complaint"]

    y_train = train_df["Department"]

    groups = train_df["Template_Group"]

    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    scoring = {
        "accuracy": "accuracy",
        "precision": "precision_macro",
        "recall": "recall_macro",
        "f1": "f1_macro",
    }

    models = get_models()

    results = []

    pipelines = {}

    print("\nMODEL CROSS-VALIDATION")

    print("=" * 60)

    for model_name, model in models.items():
        print(f"\nEvaluating: {model_name}")

        pipeline = create_pipeline(model)

        start_time = time.perf_counter()

        scores = cross_validate(
            pipeline,
            X_train,
            y_train,
            groups=groups,
            cv=cv,
            scoring=scoring,
            n_jobs=1,
            error_score="raise",
        )

        elapsed_time = time.perf_counter() - start_time

        result = {
            "Model": model_name,
            "CV_Accuracy": (scores["test_accuracy"].mean()),
            "CV_Precision": (scores["test_precision"].mean()),
            "CV_Recall": (scores["test_recall"].mean()),
            "CV_F1": (scores["test_f1"].mean()),
            "CV_F1_Std": (scores["test_f1"].std()),
            "Evaluation_Time_Seconds": (elapsed_time),
        }

        results.append(result)

        pipelines[model_name] = pipeline

        print("Accuracy:", f"{result['CV_Accuracy']:.4f}")

        print("Macro F1-score:", f"{result['CV_F1']:.4f}")

    comparison = pd.DataFrame(results)

    comparison = comparison.sort_values(by="CV_F1", ascending=False).reset_index(
        drop=True
    )

    comparison.to_csv(REPORT_DIR / "model_comparison.csv", index=False)

    print("\nMODEL COMPARISON REPORT")

    print(comparison.round(4).to_string(index=False))

    return comparison, pipelines


# ============================================================
# 7. SELECT AND TRAIN BEST MODEL
# ============================================================


def train_best_model(comparison, pipelines, train_df):

    best_model_name = comparison.iloc[0]["Model"]

    best_pipeline = pipelines[best_model_name]

    print("\nBEST MODEL:", best_model_name)

    print("Validation F1-score:", round(comparison.iloc[0]["CV_F1"], 4))

    best_pipeline.fit(train_df["Complaint"], train_df["Department"])

    print("Best model training completed.")

    return best_model_name, best_pipeline


# ============================================================
# 8. FINAL TEST DATA EVALUATION
# ============================================================


def evaluate_model(model_name, pipeline, test_df):

    X_test = test_df["Complaint"]

    y_test = test_df["Department"]

    predictions = pipeline.predict(X_test)

    metrics = {
        "Model": model_name,
        "Test_Accuracy": float(accuracy_score(y_test, predictions)),
        "Test_Precision_Macro": float(
            precision_score(y_test, predictions, average="macro", zero_division=0)
        ),
        "Test_Recall_Macro": float(
            recall_score(y_test, predictions, average="macro", zero_division=0)
        ),
        "Test_F1_Macro": float(
            f1_score(y_test, predictions, average="macro", zero_division=0)
        ),
    }

    print("\nFINAL TEST PERFORMANCE")

    print("=" * 50)

    for key, value in metrics.items():
        if isinstance(value, float):
            print(f"{key}: {value:.4f}")

        else:
            print(f"{key}: {value}")

    report = classification_report(
        y_test, predictions, output_dict=True, zero_division=0
    )

    report_df = pd.DataFrame(report).transpose()

    report_df.to_csv(REPORT_DIR / "classification_report.csv")

    print("\nCLASSIFICATION REPORT")

    print(report_df.round(4).to_string())

    results = test_df.copy()

    results["Predicted_Department"] = predictions

    results["Correct_Prediction"] = (
        results["Department"] == results["Predicted_Department"]
    )

    results.to_csv(REPORT_DIR / "test_predictions.csv", index=False)

    errors = results[~results["Correct_Prediction"]]

    errors.to_csv(REPORT_DIR / "misclassified_complaints.csv", index=False)

    print("\nIncorrect predictions:", len(errors))

    with open(REPORT_DIR / "test_metrics.json", "w") as file:
        json.dump(metrics, file, indent=4)

    return metrics, predictions


# ============================================================
# 9. MODEL COMPARISON VISUALIZATION
# ============================================================


def plot_model_comparison(comparison):

    chart_data = comparison.melt(
        id_vars="Model",
        value_vars=["CV_Accuracy", "CV_Precision", "CV_Recall", "CV_F1"],
        var_name="Metric",
        value_name="Score",
    )

    plt.figure(figsize=(13, 7))

    sns.barplot(data=chart_data, x="Score", y="Model", hue="Metric")

    plt.title("Machine Learning Model Comparison")

    plt.xlabel("Cross-Validation Score")

    plt.ylabel("Algorithm")

    plt.xlim(0, 1.05)

    plt.legend(title="Evaluation Metric")

    plt.tight_layout()

    plt.savefig(REPORT_DIR / "model_comparison.png", dpi=300, bbox_inches="tight")

    plt.close()

    print("Model comparison chart saved.")


# ============================================================
# 10. CONFUSION MATRIX
# ============================================================


def plot_confusion_matrix(test_df, predictions):

    labels = sorted(test_df["Department"].unique())

    matrix = confusion_matrix(test_df["Department"], predictions, labels=labels)

    matrix_df = pd.DataFrame(matrix, index=labels, columns=labels)

    matrix_df.to_csv(REPORT_DIR / "confusion_matrix.csv")

    plt.figure(figsize=(12, 9))

    sns.heatmap(matrix_df, annot=True, fmt="d", cmap="Blues", linewidths=0.5)

    plt.title("Department Classification Confusion Matrix")

    plt.xlabel("Predicted Department")

    plt.ylabel("Actual Department")

    plt.xticks(rotation=40, ha="right")

    plt.yticks(rotation=0)

    plt.tight_layout()

    plt.savefig(REPORT_DIR / "confusion_matrix.png", dpi=300, bbox_inches="tight")

    plt.close()

    print("Confusion matrix saved.")


# ============================================================
# 11. SAVE TRAINED MODEL
# ============================================================


def save_model(model_name, pipeline, comparison, metrics, train_df, test_df):

    joblib.dump(pipeline, MODEL_PATH)

    metadata = {
        "project": "JanSeva AI",
        "model_name": model_name,
        "dataset_type": "Synthetic",
        "training_records": len(train_df),
        "testing_records": len(test_df),
        "training_template_groups": int(train_df["Template_Group"].nunique()),
        "testing_template_groups": int(test_df["Template_Group"].nunique()),
        "departments": sorted(train_df["Department"].unique().tolist()),
        "validation_f1": float(comparison.iloc[0]["CV_F1"]),
        "test_metrics": metrics,
        "random_state": RANDOM_STATE,
        "sklearn_version": sklearn.__version__,
        "supports_probability": hasattr(pipeline, "predict_proba"),
        "limitations": (
            "Trained on synthetic complaint templates. "
            "Not validated for real government deployment."
        ),
    }

    with open(MODEL_DIR / "model_metadata.json", "w") as file:
        json.dump(metadata, file, indent=4)

    print("\nModel saved successfully.")

    print("Model path:", MODEL_PATH)


# ============================================================
# 12. SAMPLE PREDICTIONS
# ============================================================


def demonstrate_predictions(pipeline):

    complaints = [
        "The taps in our colony have been dry all week.",
        "Power keeps cutting out during the evening.",
        "The footpath outside our house is broken.",
        "Patients cannot obtain essential medicines.",
        "Our local bus has stopped coming to the village.",
        "My child has not received school textbooks.",
        "My land ownership document contains an error.",
        "Nobody has removed the rubbish from our street.",
    ]

    predictions = pipeline.predict(complaints)

    demo_df = pd.DataFrame(
        {"Complaint": complaints, "Predicted_Department": predictions}
    )

    if hasattr(pipeline, "predict_proba"):
        probabilities = pipeline.predict_proba(complaints)

        demo_df["Model_Probability"] = (probabilities.max(axis=1) * 100).round(2)

    demo_df.to_csv(REPORT_DIR / "sample_predictions.csv", index=False)

    print("\nSAMPLE AI PREDICTIONS")

    print(demo_df.to_string(index=False))


# ============================================================
# 13. MAIN FUNCTION
# ============================================================


def main():

    print("=" * 65)

    print("JANSEVA AI - MACHINE LEARNING MODEL TRAINING")

    print("=" * 65)

    df = load_dataset()

    train_df, test_df = split_dataset(df)

    comparison, pipelines = compare_models(train_df)

    model_name, best_pipeline = train_best_model(comparison, pipelines, train_df)

    metrics, predictions = evaluate_model(model_name, best_pipeline, test_df)

    plot_model_comparison(comparison)

    plot_confusion_matrix(test_df, predictions)

    save_model(model_name, best_pipeline, comparison, metrics, train_df, test_df)

    demonstrate_predictions(best_pipeline)

    print("\n" + "=" * 65)

    print("MACHINE LEARNING TRAINING COMPLETED")

    print("=" * 65)


if __name__ == "__main__":
    main()

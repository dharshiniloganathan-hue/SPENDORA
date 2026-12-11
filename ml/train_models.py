
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# ==========================================
# STEP 1: SET PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "expense_dataset.csv"

MODEL_DIR = BASE_DIR / "models"

REPORT_DIR = BASE_DIR / "reports"

MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


# ==========================================
# STEP 2: LOAD DATASET
# ==========================================

print("Loading dataset...")

data = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully!")
print("Total records:", len(data))


# ==========================================
# STEP 3: SELECT FEATURES AND TARGET
# ==========================================

X = data["description"]

y = data["category"]


# ==========================================
# STEP 4: SPLIT TRAINING AND TESTING DATA
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))


# ==========================================
# STEP 5: CREATE ML PIPELINE
# ==========================================

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2)
        )
    ),

    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )
])


# ==========================================
# STEP 6: TRAIN MODEL
# ==========================================

print("\nTraining Expense Categorization Model...")

model.fit(X_train, y_train)

print("Model training completed!")


# ==========================================
# STEP 7: PREDICT TEST DATA
# ==========================================

print("\nTesting model...")

y_pred = model.predict(X_test)


# ==========================================
# STEP 8: CALCULATE EVALUATION METRICS
# ==========================================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    average="weighted",
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    average="weighted",
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    average="weighted",
    zero_division=0
)


# ==========================================
# STEP 9: DISPLAY RESULTS
# ==========================================

print("\n========== MODEL EVALUATION ==========")

print(f"Accuracy  : {accuracy:.4f}")
print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1 Score  : {f1:.4f}")


print("\nClassification Report:")

report = classification_report(
    y_test,
    y_pred,
    zero_division=0
)

print(report)


# ==========================================
# STEP 10: CONFUSION MATRIX
# ==========================================

labels = sorted(y.unique())

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

print("\nConfusion Matrix:")

print(
    pd.DataFrame(
        cm,
        index=labels,
        columns=labels
    )
)


# ==========================================
# STEP 11: SAVE TRAINED MODEL
# ==========================================

model_path = MODEL_DIR / "expense_category_model.joblib"

joblib.dump(model, model_path)

print("\nTrained model saved successfully!")

print("Model location:", model_path)


# ==========================================
# STEP 12: SAVE CLASSIFICATION REPORT
# ==========================================

report_path = REPORT_DIR / "classification_report.txt"

with open(
    report_path,
    "w",
    encoding="utf-8"
) as file:

    file.write("SPENDORA EXPENSE CATEGORIZATION REPORT\n\n")

    file.write(f"Accuracy: {accuracy:.4f}\n")
    file.write(f"Precision: {precision:.4f}\n")
    file.write(f"Recall: {recall:.4f}\n")
    file.write(f"F1 Score: {f1:.4f}\n\n")

    file.write(report)

print("Classification report saved!")

print("\nALL OPERATIONS COMPLETED SUCCESSFULLY!")

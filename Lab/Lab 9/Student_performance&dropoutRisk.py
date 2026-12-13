"""
BANGLADESH STUDENT PERFORMANCE & DROPOUT RISK PREDICTION
Data cleaning + descriptive analysis + preprocessing experiments
+ Logistic Regression + validation-based selection + final test evaluation.

Input:
    bangladesh_student_performance.csv

Keep this script in the same folder as the CSV.
The existing data_split column is preserved. No random re-splitting is done.

Install dependencies:
    pip install pandas numpy matplotlib scikit-learn joblib

Target:
    dropout_risk_label (Low / Medium / High)
"""

import warnings
warnings.filterwarnings("ignore")

from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, f1_score,
    classification_report, confusion_matrix, ConfusionMatrixDisplay,
    precision_recall_fscore_support, roc_auc_score
)

# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "bangladesh_student_performance.csv"

TARGET = "dropout_risk_label"
SPLIT_COL = "data_split"
CLASSES = ["Low", "Medium", "High"]
RANDOM_STATE = 42

RESULTS_DIR = BASE_DIR / "results"
ANALYSIS_DIR = RESULTS_DIR / "academic_performance_analysis"
PROCESSED_DIR = BASE_DIR / "processed_data"

for folder in (RESULTS_DIR, ANALYSIS_DIR, PROCESSED_DIR):
    folder.mkdir(parents=True, exist_ok=True)

# Exclude identifiers, split metadata and direct academic outcome fields.
# Review these columns against the actual method used to create the target.
DROP_COLUMNS = [
    "student_id", "name", "student_name", SPLIT_COL, TARGET,
    "school_name", "exam_attempt", "is_madrasa", "is_repeater",
    "score_min", "score_spread", "flag_zero_subject",
    "math_score", "english_score", "bangla_score", "science_score",
    "social_science_score", "ict_score", "average_score", "final_gpa",
    "grade_label", "pass_fail_label", "performance_label",
    "attendance_label", "study_habit_label"
]

# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def section(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)

def save_plot(filename):
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / filename, dpi=250, bbox_inches="tight")
    plt.close()

def make_onehot():
    """Support both newer and older scikit-learn versions."""
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=True)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=True)

def make_preprocessor(X_train, imputer_strategy, scaler_name):
    numeric_cols = X_train.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical_cols = [c for c in X_train.columns if c not in numeric_cols]

    transformers = []

    if numeric_cols:
        numeric_steps = [("imputer", SimpleImputer(strategy=imputer_strategy))]
        if scaler_name == "standard":
            numeric_steps.append(("scaler", StandardScaler()))
        elif scaler_name == "robust":
            numeric_steps.append(("scaler", RobustScaler()))
        elif scaler_name == "minmax":
            numeric_steps.append(("scaler", MinMaxScaler()))
        # "none" means no scaling.
        transformers.append((
            "numeric", Pipeline(steps=numeric_steps), numeric_cols
        ))

    if categorical_cols:
        categorical_pipeline = Pipeline(steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", make_onehot())
        ])
        transformers.append(("categorical", categorical_pipeline, categorical_cols))

    if not transformers:
        raise ValueError("No usable input features remain after feature selection.")

    return ColumnTransformer(transformers=transformers, remainder="drop")

def safe_auc(y_true, probabilities, model_classes):
    try:
        return roc_auc_score(
            y_true, probabilities,
            labels=model_classes, multi_class="ovr", average="macro"
        )
    except ValueError:
        return np.nan

# ============================================================
# 3. LOAD DATA
# ============================================================

section("1. DATA LOADING")

if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"\nDataset not found: {CSV_PATH}\n"
        "Place bangladesh_student_performance.csv beside this Python script."
    )

df = pd.read_csv(CSV_PATH)
print("Original dataset shape:", df.shape)
print("Rows:", len(df), "| Columns:", len(df.columns))

required = [TARGET, SPLIT_COL]
missing_required = [c for c in required if c not in df.columns]
if missing_required:
    raise ValueError(f"Required columns missing: {missing_required}")

# Trim spaces in text columns and normalize split/target values.
for col in df.select_dtypes(include=["object", "string"]).columns:
    df[col] = df[col].astype("string").str.strip()

df[SPLIT_COL] = df[SPLIT_COL].str.lower()
df[TARGET] = df[TARGET].astype("string").str.strip().str.title()

# ============================================================
# 4. DATA CLEANING
# ============================================================

section("2. DATA CLEANING")

before = len(df)
df = df.drop_duplicates()

if "student_id" in df.columns:
    before_id = len(df)
    df = df.drop_duplicates(subset=["student_id"], keep="first")
    print("Duplicate student IDs removed:", before_id - len(df))

print("Total duplicate rows removed:", before - len(df))

if df[TARGET].isna().any():
    raise ValueError(f"{TARGET} contains missing values.")

unknown_labels = set(df[TARGET].dropna().unique()) - set(CLASSES)
if unknown_labels:
    raise ValueError(
        f"Unexpected target labels: {unknown_labels}. Expected: {CLASSES}"
    )

allowed_splits = {"train", "validation", "test"}
actual_splits = set(df[SPLIT_COL].dropna().unique())
if not allowed_splits.issubset(actual_splits):
    raise ValueError(
        f"{SPLIT_COL} must contain train, validation and test. "
        f"Found: {actual_splits}"
    )

if df[SPLIT_COL].isna().any():
    raise ValueError(f"{SPLIT_COL} contains missing values.")

# Convert known numeric fields safely.
numeric_candidates = [
    "age", "attendance_percentage", "study_hours_per_day",
    "previous_year_gpa", "final_gpa", "average_score",
    "math_score", "english_score", "bangla_score",
    "science_score", "social_science_score", "ict_score"
]
for col in numeric_candidates:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Set impossible values to missing. Imputation is fitted on train only later.
valid_ranges = {
    "age": (5, 25),
    "attendance_percentage": (0, 100),
    "study_hours_per_day": (0, 24),
    "previous_year_gpa": (0, 5),
    "final_gpa": (0, 5),
    "average_score": (0, 100),
    "math_score": (0, 100), "english_score": (0, 100),
    "bangla_score": (0, 100), "science_score": (0, 100),
    "social_science_score": (0, 100), "ict_score": (0, 100)
}
for col, (low, high) in valid_ranges.items():
    if col in df.columns:
        invalid = df[col].notna() & ~df[col].between(low, high)
        count = int(invalid.sum())
        if count:
            print(f"{col}: {count} invalid values changed to missing")
            df.loc[invalid, col] = np.nan

if "extracurricular_activity" in df.columns:
    df["extracurricular_activity"] = (
        df["extracurricular_activity"].fillna("Unknown")
    )

print("\nMissing values after basic cleaning:")
missing_table = df.isna().sum().sort_values(ascending=False)
print(missing_table[missing_table > 0].to_string())

df.to_csv(BASE_DIR / "students_clean.csv", index=False)
print("\nCleaned dataset saved: students_clean.csv")

# ============================================================
# 5. DATA UNDERSTANDING AND STATISTICS
# ============================================================

section("3. DATA UNDERSTANDING")

understanding = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[c].dtype) for c in df.columns],
    "Missing_Count": [int(df[c].isna().sum()) for c in df.columns],
    "Unique_Values": [int(df[c].nunique(dropna=True)) for c in df.columns]
})
understanding.to_csv(ANALYSIS_DIR / "data_understanding.csv", index=False)

df.describe(include="all").transpose().to_csv(
    ANALYSIS_DIR / "descriptive_statistics_all_columns.csv"
)
df.select_dtypes(include=np.number).describe().transpose().to_csv(
    ANALYSIS_DIR / "numeric_descriptive_statistics.csv"
)

stats_rows = []
for col in df.columns:
    values = df[col].dropna()
    if values.empty:
        continue
    modes = values.mode()
    mode_value = modes.iloc[0] if not modes.empty else np.nan
    row = {
        "Variable": col,
        "Mean": values.mean() if pd.api.types.is_numeric_dtype(values) else np.nan,
        "Median": values.median() if pd.api.types.is_numeric_dtype(values) else np.nan,
        "Mode": mode_value,
        "Mode_Frequency": int((values == mode_value).sum()),
        "Standard_Deviation": values.std() if pd.api.types.is_numeric_dtype(values) else np.nan
    }
    stats_rows.append(row)

pd.DataFrame(stats_rows).to_csv(
    ANALYSIS_DIR / "mean_median_mode_std_summary.csv", index=False
)

print("Split counts:\n", df[SPLIT_COL].value_counts())
print("\nTarget distribution:\n", df[TARGET].value_counts())
print("\nTarget distribution (%):\n",
      (df[TARGET].value_counts(normalize=True) * 100).round(2))

# Target distribution chart
target_counts = df[TARGET].value_counts().reindex(CLASSES, fill_value=0)
plt.figure(figsize=(7, 5))
plt.bar(target_counts.index, target_counts.values)
plt.title("Dropout Risk Class Distribution")
plt.xlabel("Dropout Risk")
plt.ylabel("Number of Students")
save_plot("01_target_distribution.png")

# ============================================================
# 6. PREPARE EXISTING TRAIN / VALIDATION / TEST SPLITS
# ============================================================

section("4. FEATURE SELECTION AND EXISTING DATA SPLIT")

# Remove columns that are completely empty.
drop_existing = [c for c in DROP_COLUMNS if c in df.columns]
X_all = df.drop(columns=drop_existing).copy()
empty_cols = X_all.columns[X_all.isna().all()].tolist()
if empty_cols:
    print("Completely empty columns removed:", empty_cols)
    X_all = X_all.drop(columns=empty_cols)

y_all = df[TARGET].astype(str)
split_values = df[SPLIT_COL].astype(str)

train_mask = split_values.eq("train")
val_mask = split_values.eq("validation")
test_mask = split_values.eq("test")

X_train = X_all.loc[train_mask].copy()
y_train = y_all.loc[train_mask].copy()
X_val = X_all.loc[val_mask].copy()
y_val = y_all.loc[val_mask].copy()
X_test = X_all.loc[test_mask].copy()
y_test = y_all.loc[test_mask].copy()

if min(len(X_train), len(X_val), len(X_test)) == 0:
    raise ValueError("Train, validation and test sets must all contain rows.")

# Align columns exactly, in case any split has a different inferred dtype.
X_val = X_val.reindex(columns=X_train.columns)
X_test = X_test.reindex(columns=X_train.columns)

print("Excluded columns:", drop_existing)
print("Model input features:", X_train.columns.tolist())
print("Train:", X_train.shape, "| Validation:", X_val.shape, "| Test:", X_test.shape)
print("\nTraining class distribution:\n", y_train.value_counts())

# ============================================================
# 7. PREPROCESSING EXPERIMENTS
# ============================================================

section("5. TRIAL-AND-ERROR PREPROCESSING EXPERIMENTS")

# Each experiment changes imputation, scaling and/or class weighting.
# All preprocessors are fitted ONLY on training data.
experiments = [
    {"name": "Median + StandardScaler + Balanced",
     "imputer": "median", "scaler": "standard", "class_weight": "balanced"},
    {"name": "Mean + StandardScaler + Balanced",
     "imputer": "mean", "scaler": "standard", "class_weight": "balanced"},
    {"name": "MostFrequent + StandardScaler + Balanced",
     "imputer": "most_frequent", "scaler": "standard", "class_weight": "balanced"},
    {"name": "Median + RobustScaler + Balanced",
     "imputer": "median", "scaler": "robust", "class_weight": "balanced"},
    {"name": "Median + MinMaxScaler + Balanced",
     "imputer": "median", "scaler": "minmax", "class_weight": "balanced"},
    {"name": "Median + NoScaler + Balanced",
     "imputer": "median", "scaler": "none", "class_weight": "balanced"},
    {"name": "Median + StandardScaler + NoClassWeight",
     "imputer": "median", "scaler": "standard", "class_weight": None},
]

experiment_results = []
fitted_experiments = {}

for exp_number, config in enumerate(experiments, start=1):
    print(f"\nExperiment {exp_number}/{len(experiments)}: {config['name']}")

    preprocessor = make_preprocessor(
        X_train,
        imputer_strategy=config["imputer"],
        scaler_name=config["scaler"]
    )

    Xtr = preprocessor.fit_transform(X_train)
    Xv = preprocessor.transform(X_val)

    classifier = LogisticRegression(
        max_iter=3000,
        class_weight=config["class_weight"],
        C=1.0,
        solver="lbfgs",
        random_state=RANDOM_STATE
    )
    classifier.fit(Xtr, y_train)

    val_pred = classifier.predict(Xv)
    val_prob = classifier.predict_proba(Xv)

    acc = accuracy_score(y_val, val_pred)
    bal_acc = balanced_accuracy_score(y_val, val_pred)
    macro = f1_score(y_val, val_pred, average="macro", zero_division=0)
    weighted = f1_score(y_val, val_pred, average="weighted", zero_division=0)
    auc_score = safe_auc(y_val, val_prob, classifier.classes_)

    high_f1 = f1_score(
        y_val, val_pred, labels=["High"], average="macro", zero_division=0
    )

    result = {
        "Experiment": config["name"],
        "Imputation": config["imputer"],
        "Scaling": config["scaler"],
        "Class_Weight": str(config["class_weight"]),
        "Validation_Accuracy": acc,
        "Validation_Balanced_Accuracy": bal_acc,
        "Validation_Macro_F1": macro,
        "Validation_Weighted_F1": weighted,
        "Validation_High_Risk_F1": high_f1,
        "Validation_ROC_AUC_OvR": auc_score
    }
    experiment_results.append(result)
    fitted_experiments[config["name"]] = {
        "preprocessor": preprocessor,
        "model": classifier,
        "config": config
    }

    print(
        f"Accuracy={acc:.4f} | Balanced Accuracy={bal_acc:.4f} | "
        f"Macro F1={macro:.4f} | High-risk F1={high_f1:.4f}"
    )

# Rank using validation Macro F1 first, then Balanced Accuracy.
comparison = pd.DataFrame(experiment_results).sort_values(
    by=["Validation_Macro_F1", "Validation_Balanced_Accuracy"],
    ascending=False
).reset_index(drop=True)

comparison.to_csv(RESULTS_DIR / "preprocessing_experiment_comparison.csv", index=False)

print("\nPREPROCESSING EXPERIMENT COMPARISON:")
print(comparison.to_string(index=False))

# Comparison graph
plot_data = comparison.sort_values("Validation_Macro_F1")
plt.figure(figsize=(11, 7))
plt.barh(plot_data["Experiment"], plot_data["Validation_Macro_F1"])
plt.xlabel("Validation Macro F1-score")
plt.title("Preprocessing Experiment Comparison")
save_plot("02_preprocessing_macro_f1_comparison.png")

plot_data = comparison.sort_values("Validation_Balanced_Accuracy")
plt.figure(figsize=(11, 7))
plt.barh(plot_data["Experiment"], plot_data["Validation_Balanced_Accuracy"])
plt.xlabel("Validation Balanced Accuracy")
plt.title("Preprocessing Experiment: Balanced Accuracy")
save_plot("03_preprocessing_balanced_accuracy_comparison.png")

# ============================================================
# 8. SELECT BEST CONFIGURATION AND EVALUATE TEST SET ONCE
# ============================================================

section("6. BEST PREPROCESSING CONFIGURATION")

best_name = comparison.iloc[0]["Experiment"]
best = fitted_experiments[best_name]
best_preprocessor = best["preprocessor"]
best_model = best["model"]

print("Selected configuration:", best_name)
print("Selection basis: highest validation Macro F1, then Balanced Accuracy.")
print("Best validation Macro F1:",
      round(float(comparison.iloc[0]["Validation_Macro_F1"]), 4))

# Final test evaluation after selecting configuration with validation data.
X_test_processed = best_preprocessor.transform(X_test)
test_pred = best_model.predict(X_test_processed)
test_prob = best_model.predict_proba(X_test_processed)

test_accuracy = accuracy_score(y_test, test_pred)
test_balanced = balanced_accuracy_score(y_test, test_pred)
test_macro_f1 = f1_score(y_test, test_pred, average="macro", zero_division=0)
test_weighted_f1 = f1_score(y_test, test_pred, average="weighted", zero_division=0)
test_auc = safe_auc(y_test, test_prob, best_model.classes_)

print("\nFINAL TEST RESULTS")
print("Accuracy:", round(test_accuracy, 4))
print("Balanced Accuracy:", round(test_balanced, 4))
print("Macro F1:", round(test_macro_f1, 4))
print("Weighted F1:", round(test_weighted_f1, 4))
print("Macro ROC-AUC (OvR):", round(test_auc, 4) if pd.notna(test_auc) else "N/A")

print("\nTEST CLASSIFICATION REPORT")
print(classification_report(
    y_test, test_pred, labels=CLASSES, digits=4, zero_division=0
))

cm = confusion_matrix(y_test, test_pred, labels=CLASSES)
print("TEST CONFUSION MATRIX")
print(pd.DataFrame(cm, index=CLASSES, columns=CLASSES))

# Save final metrics
final_metrics = pd.DataFrame([{
    "Best_Experiment": best_name,
    "Test_Accuracy": test_accuracy,
    "Test_Balanced_Accuracy": test_balanced,
    "Test_Macro_F1": test_macro_f1,
    "Test_Weighted_F1": test_weighted_f1,
    "Test_ROC_AUC_OvR": test_auc
}])
final_metrics.to_csv(RESULTS_DIR / "final_test_metrics.csv", index=False)

report = classification_report(
    y_test, test_pred, labels=CLASSES, output_dict=True, zero_division=0
)
pd.DataFrame(report).transpose().to_csv(
    RESULTS_DIR / "final_test_classification_report.csv"
)

predictions = pd.DataFrame({
    "Actual": y_test.to_numpy(),
    "Predicted": test_pred
})
for i, class_name in enumerate(best_model.classes_):
    predictions[f"Probability_{class_name}"] = test_prob[:, i]
predictions.to_csv(RESULTS_DIR / "final_test_predictions.csv", index=False)

# Confusion matrix plot
fig, ax = plt.subplots(figsize=(7, 6))
ConfusionMatrixDisplay(
    confusion_matrix=cm, display_labels=CLASSES
).plot(ax=ax, cmap="Blues", values_format="d", colorbar=False)
ax.set_title("Best Preprocessing: Test Confusion Matrix")
save_plot("04_best_model_test_confusion_matrix.png")

# Class-wise precision, recall and F1
precision, recall, class_f1, support = precision_recall_fscore_support(
    y_test, test_pred, labels=CLASSES, zero_division=0
)
class_metrics = pd.DataFrame({
    "Class": CLASSES,
    "Precision": precision,
    "Recall": recall,
    "F1_Score": class_f1,
    "Support": support
})
class_metrics.to_csv(RESULTS_DIR / "final_test_classwise_metrics.csv", index=False)

class_metrics.set_index("Class")[["Precision", "Recall", "F1_Score"]].plot(
    kind="bar", figsize=(9, 6), ylim=(0, 1)
)
plt.title("Best Preprocessing: Test Class-wise Performance")
plt.xlabel("Dropout Risk Class")
plt.ylabel("Score")
plt.xticks(rotation=0)
save_plot("05_best_model_classwise_performance.png")

# ============================================================
# 9. SAVE BEST PIPELINE AND PROJECT SUMMARY
# ============================================================

section("7. SAVE BEST MODEL AND REPORT")

best_pipeline = Pipeline(steps=[
    ("preprocessor", best_preprocessor),
    ("classifier", best_model)
])
joblib.dump(best_pipeline, RESULTS_DIR / "best_dropout_risk_pipeline.joblib")

with open(RESULTS_DIR / "best_preprocessing_configuration.json",
          "w", encoding="utf-8") as f:
    json.dump({
        "selected_experiment": best_name,
        "configuration": best["config"],
        "selection_metric": "Validation Macro F1",
        "secondary_metric": "Validation Balanced Accuracy",
        "test_metrics": {
            "accuracy": float(test_accuracy),
            "balanced_accuracy": float(test_balanced),
            "macro_f1": float(test_macro_f1),
            "weighted_f1": float(test_weighted_f1),
            "macro_roc_auc_ovr": (
                float(test_auc) if pd.notna(test_auc) else None
            )
        }
    }, f, indent=4)

with open(RESULTS_DIR / "experiment_summary.txt", "w", encoding="utf-8") as f:
    f.write("BANGLADESH STUDENT PERFORMANCE AND DROPOUT RISK PREDICTION\n")
    f.write("=" * 68 + "\n\n")
    f.write(f"Dataset: {CSV_PATH.name}\n")
    f.write(f"Target: {TARGET}\n")
    f.write("Existing data_split was preserved.\n")
    f.write(f"Training records: {len(X_train)}\n")
    f.write(f"Validation records: {len(X_val)}\n")
    f.write(f"Test records: {len(X_test)}\n\n")
    f.write("PREPROCESSING EXPERIMENTS\n")
    f.write(comparison.to_string(index=False))
    f.write("\n\nBEST CONFIGURATION\n")
    f.write(best_name + "\n\n")
    f.write("FINAL TEST METRICS\n")
    f.write(final_metrics.to_string(index=False))
    f.write("\n\nTEST CLASSIFICATION REPORT\n")
    f.write(classification_report(
        y_test, test_pred, labels=CLASSES, digits=4, zero_division=0
    ))
    f.write(
        "\n\nIMPORTANT: Check how dropout_risk_label was generated. "
        "If it was calculated directly from any retained input feature, "
        "the model may suffer from target leakage. Use only information "
        "available before the dropout outcome for a genuine prediction task.\n"
    )

print("\nAll experiments completed successfully.")
print("Experiment comparison:", RESULTS_DIR / "preprocessing_experiment_comparison.csv")
print("Best pipeline:", RESULTS_DIR / "best_dropout_risk_pipeline.joblib")
print("Final test metrics:", RESULTS_DIR / "final_test_metrics.csv")
print("All charts and reports are saved in:", RESULTS_DIR)

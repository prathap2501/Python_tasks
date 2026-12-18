
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)


# 1. Load dataset
df = pd.read_csv("customer_churn.csv")

print("Original dataset:")
print(df.head())


# 2. Check missing values
print("\nMissing values:")
print(df.isnull().sum())


# 3. Remove duplicate records
df = df.drop_duplicates()


# 4. Separate features and target
X = df.drop(columns=["Churn"])
y = df["Churn"]


# 5. Identify column types
numeric_columns = [
    "Age",
    "MonthlyBill",
    "Complaints"
]

categorical_columns = ["Contract"]


# 6. Prepare numerical columns
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])


# 7. Prepare categorical columns
categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])


# 8. Combine preprocessing
preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_columns),
    ("categorical", categorical_pipeline, categorical_columns)
])


# 9. Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)


# 10. Create models
models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )
}


# 11. Train and evaluate
for name, classifier in models.items():

    model = Pipeline([
        ("preprocessing", preprocessor),
        ("classifier", classifier)
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\n==============================")
    print(name)
    print("==============================")

    print(
        "Accuracy:",
        round(accuracy_score(y_test, predictions), 3)
    )

    print(
        "Precision:",
        round(
            precision_score(
                y_test,
                predictions,
                pos_label="Yes",
                zero_division=0
            ),
            3
        )
    )

    print(
        "Recall:",
        round(
            recall_score(
                y_test,
                predictions,
                pos_label="Yes",
                zero_division=0
            ),
            3
        )
    )

    print(
        "F1 Score:",
        round(
            f1_score(
                y_test,
                predictions,
                pos_label="Yes",
                zero_division=0
            ),
            3
        )
    )

    print("\nConfusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=["No", "Yes"]
    ))

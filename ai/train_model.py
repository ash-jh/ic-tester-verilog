import os
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from ai.dataset import generate_dataset


os.makedirs("models", exist_ok=True)
os.makedirs("data", exist_ok=True)

df = generate_dataset(5000)

df.to_csv(
    "data/fault_dataset.csv",
    index=False
)

X = df.drop(columns=["Fault"])
y = df["Fault"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = RandomForestClassifier(
    n_estimators=150,
    max_depth=8,
    random_state=42
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
print(classification_report(y_test, predictions))
print(confusion_matrix(y_test, predictions))

joblib.dump(
    model,
    "models/fault_classifier.pkl"
)

print("Model saved successfully.")
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


FEATURES = [
    "age",
    "condition_score",
    "usage_level",
    "past_incidents",
    "inspection_days"
]


def train_model():

    np.random.seed(42)

    # Generate demonstration training data
    number_of_records = 2000

    age = np.random.randint(1, 51, number_of_records)
    condition = np.random.randint(10, 101, number_of_records)
    usage = np.random.randint(10, 101, number_of_records)
    incidents = np.random.randint(0, 11, number_of_records)
    inspection = np.random.randint(0, 366, number_of_records)

    # Synthetic risk score for academic demonstration
    risk_score = (
        (age / 50) * 0.25
        + ((100 - condition) / 100) * 0.40
        + (usage / 100) * 0.10
        + (incidents / 10) * 0.15
        + (inspection / 365) * 0.10
    )

    # Generate demonstration failure labels
    failure = (risk_score >= 0.55).astype(int)

    X = pd.DataFrame({
        "age": age,
        "condition_score": condition,
        "usage_level": usage,
        "past_incidents": incidents,
        "inspection_days": inspection
    })

    y = failure

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=10,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    return model, accuracy


# Train the model when the application starts
model, model_accuracy = train_model()


def predict_risk(age, condition, usage, incidents, inspection):

    input_data = pd.DataFrame([{
        "age": age,
        "condition_score": condition,
        "usage_level": usage,
        "past_incidents": incidents,
        "inspection_days": inspection
    }], columns=FEATURES)

    probability = model.predict_proba(input_data)[0][1] * 100

    if probability >= 65:
        risk = "High"
        recommendation = "Priority professional inspection required."

    elif probability >= 35:
        risk = "Medium"
        recommendation = "Schedule preventive maintenance."

    else:
        risk = "Low"
        recommendation = "Continue routine monitoring."

    return {
        "risk_probability": round(float(probability), 2),
        "risk_level": risk,
        "recommendation": recommendation
    }

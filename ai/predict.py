
import os
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "fault_classifier.pkl"
)

# Model loading is now optional.
model = None
model_error = None


def load_model():

    global model, model_error

    if model is not None:
        return model

    if model_error is not None:
        return None

    try:

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Model not found: {MODEL_PATH}"
            )

        model = joblib.load(MODEL_PATH)

        print("AI fault classification model loaded.")

        return model

    except Exception as error:

        model_error = str(error)

        print("AI model unavailable:", model_error)

        return None


def predict_fault(y0, y1=None, y2=None, y3=None):
    """
    Accepts either:
        predict_fault([y0, y1, y2, y3])
    or:
        predict_fault(y0, y1, y2, y3)

    Returns:
        prediction, confidence
    """

    # Support list input from app.py
    if y1 is None and y2 is None and y3 is None:

        actual = list(y0)

        if len(actual) != 4:
            raise ValueError(
                "Expected exactly four output values."
            )

        y0, y1, y2, y3 = actual

    actual = [y0, y1, y2, y3]

    expected = [0, 0, 0, 1]

    mismatch = sum(
        a != e for a, e in zip(actual, expected)
    )

    features = pd.DataFrame([{
        "Y0": y0,
        "Y1": y1,
        "Y2": y2,
        "Y3": y3,
        "Mismatch_Count": mismatch
    }])

    loaded_model = load_model()

    if loaded_model is None:
        return "AI model unavailable", None

    try:

        prediction = loaded_model.predict(features)[0]

        confidence = None

        if hasattr(loaded_model, "predict_proba"):

            probabilities = loaded_model.predict_proba(
                features
            )[0]

            confidence = float(max(probabilities))

        return prediction, confidence

    except Exception as error:

        print("AI prediction failed:", error)

        return "AI prediction unavailable", None


def predict_hardware_fault(records):

    results = []

    for record in records:

        prediction, confidence = predict_fault(
            record["Y0"],
            record["Y1"],
            record["Y2"],
            record["Y3"]
        )

        results.append({
            "Y0": record["Y0"],
            "Y1": record["Y1"],
            "Y2": record["Y2"],
            "Y3": record["Y3"],
            "Predicted_Fault": prediction,
            "Confidence": confidence
        })

    return results

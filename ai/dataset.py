import random
import pandas as pd

EXPECTED = [0, 0, 0, 1]


def generate_dataset(samples=1000):

    records = []

    fault_types = [
        "Healthy",
        "Stuck-at-0",
        "Stuck-at-1",
        "Open",
        "Short"
    ]

    for _ in range(samples):

        fault = random.choice(fault_types)

        if fault == "Healthy":
            actual = EXPECTED.copy()

        elif fault == "Stuck-at-0":
            actual = [0, 0, 0, 0]

        elif fault == "Stuck-at-1":
            actual = [1, 1, 1, 1]

        elif fault == "Open":
            actual = [0, -1, -1, 1]

        else:
            actual = [0, 0, 0, 0]

        # Small variation for training examples.
        if fault == "Short":
            actual = random.choice([
                [0, 0, 0, 0],
                [0, 1, 0, 1],
                [0, 0, 1, 1]
            ])

        features = {
            f"Y{i}": value
            for i, value in enumerate(actual)
        }

        features["Mismatch_Count"] = sum(
            a != e for a, e in zip(actual, EXPECTED)
        )

        features["Fault"] = fault

        records.append(features)

    return pd.DataFrame(records)


if __name__ == "__main__":

    df = generate_dataset(5000)

    df.to_csv(
        "data/fault_dataset.csv",
        index=False
    )

    print("Dataset generated successfully.")
    print(df.head())
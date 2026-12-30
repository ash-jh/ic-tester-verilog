
EXPECTED_TABLES = {
    "AND":  [0, 0, 0, 1],
    "OR":   [0, 1, 1, 1],
    "NAND": [1, 1, 1, 0]
}


def classify_outputs(ic_type, outputs):

    expected = EXPECTED_TABLES.get(ic_type)

    if expected is None:
        raise ValueError(f"Unsupported IC type: {ic_type}")

    results = {}

    for gate in range(4):

        actual = [
            (outputs["00"] >> gate) & 1,
            (outputs["01"] >> gate) & 1,
            (outputs["10"] >> gate) & 1,
            (outputs["11"] >> gate) & 1
        ]

        mismatches = sum(
            actual[i] != expected[i]
            for i in range(4)
        )

        if mismatches == 0:
            fault = "Healthy"

        elif all(value == 0 for value in actual):
            fault = "Stuck-at-0"

        elif all(value == 1 for value in actual):
            fault = "Stuck-at-1"

        else:
            fault = "Functional Mismatch"

        results[f"Gate {gate}"] = {
            "expected": expected,
            "actual": actual,
            "mismatch_count": mismatches,
            "fault": fault
        }

    return results

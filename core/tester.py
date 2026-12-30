import pandas as pd

from core.truth_tables import get_truth_table
from core.fault_injection import inject_fault


def run_simulation(gate, fault_type="Healthy"):

    truth_table = get_truth_table(gate)
    results = []

    for row in truth_table:

        expected = row["Expected"]

        actual = inject_fault(
            expected,
            fault_type
        )

        passed = (
            actual is not None
            and actual == expected
        )

        results.append({
            **row,
            "Actual": actual,
            "Status": "PASS" if passed else "FAIL",
            "Fault": fault_type
        })

    df = pd.DataFrame(results)

    overall = (
        "PASS"
        if all(df["Status"] == "PASS")
        else "FAIL"
    )

    return df, overall
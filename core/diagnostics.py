def diagnose(results):

    if results.empty:
        return "No test data available."

    failures = results[results["Status"] == "FAIL"]

    if failures.empty:
        return "IC is functioning correctly."

    if (failures["Fault"] == "Stuck-at-0").any():
        return "Possible Stuck-at-0 fault detected."

    if (failures["Fault"] == "Stuck-at-1").any():
        return "Possible Stuck-at-1 fault detected."

    if (failures["Fault"] == "Open").any():
        return "Possible open-circuit response."

    if (failures["Fault"] == "Short").any():
        return "Possible short-circuit response."

    return "Unexpected output mismatch detected."
def inject_fault(expected, fault_type):
    if fault_type == "Healthy":
        return expected

    elif fault_type == "Stuck-at-0":
        return 0

    elif fault_type == "Stuck-at-1":
        return 1

    elif fault_type == "Open":
        return -1

    elif fault_type == "Short":
        # Illustrative short-circuit model.
        # Actual short behaviour depends on connected pins.
        return None

    return expected

from hardware import FPGAUART, save_sweep_csv
from core.fault_classifier import classify_outputs


def get_fpga_results(port, expected_ic=None):

    device = FPGAUART(
        port=port,
        baudrate=115200,
        timeout=5
    )

    try:

        print(f"\nConnecting to FPGA: {port}")

        sweep = device.read_sweep()

        if sweep is None:
            raise TimeoutError(
                "No valid FPGA UART packet received."
            )

        # Validate IC selection
        if expected_ic is not None:

            if sweep["ic_type"] != expected_ic.upper():
                raise ValueError(
                    f"IC mismatch: Expected {expected_ic}, "
                    f"Received {sweep['ic_type']}"
                )

        # Run the existing fault classifier
        fault_results = classify_outputs(
            sweep["ic_type"],
            sweep["outputs"]
        )

        # Attach classifications to sweep
        sweep["fault_results"] = fault_results

        # Display classified results
        print("\n========== FPGA FAULT CLASSIFICATION ==========")

        for gate, result in fault_results.items():

            print(f"\n{gate}")
            print("Expected:", result["expected"])
            print("Actual:", result["actual"])
            print("Mismatches:", result["mismatch_count"])
            print("Fault:", result["fault"])

        # Save observations
        save_sweep_csv(sweep)

        print("\nFPGA results received successfully.")

        return sweep

    finally:

        device.close()
        print("FPGA connection closed.")

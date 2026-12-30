
import csv
import time
from pathlib import Path

import serial


# =====================================================
# PROJECT PATH
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HISTORY_PATH = PROJECT_ROOT / "data" / "test_history.csv"


# =====================================================
# UART CONFIGURATION
# =====================================================

BAUD_RATE = 115200

IC_TYPES = {
    0: "AND",
    1: "OR",
    2: "NAND",
}

INPUT_PATTERNS = [
    (0, 0),
    (0, 1),
    (1, 0),
    (1, 1),
]


# =====================================================
# EXPECTED LOGIC OUTPUT
# =====================================================

def expected_output(ic_type, a, b):
    """Return the expected output for the selected logic IC."""

    if ic_type == 0:
        return a & b

    if ic_type == 1:
        return a | b

    if ic_type == 2:
        return 1 - (a & b)

    raise ValueError(f"Unsupported IC type: {ic_type}")


# =====================================================
# PACKET DECODING
# =====================================================

def decode_packet(packet):
    """
    Decode one complete 8-byte FPGA packet.

    Format:
    A5 5A TYPE OUT_00 OUT_01 OUT_10 OUT_11 CHECKSUM
    """

    if len(packet) != 8:
        raise ValueError("Invalid packet length")

    if packet[0] != 0xA5 or packet[1] != 0x5A:
        raise ValueError("Invalid packet header")

    ic_code = packet[2]

    if ic_code not in IC_TYPES:
        raise ValueError(f"Unknown IC code: {ic_code}")

    checksum = 0

    for value in packet[2:7]:
        checksum ^= value

    if checksum != packet[7]:
        raise ValueError("Checksum mismatch")

    ic_name = IC_TYPES[ic_code]
    output_bytes = packet[3:7]

    rows = []
    gate_results = []

    for gate in range(4):

        gate_passed = True
        gate_rows = []

        for pattern_index, (a, b) in enumerate(INPUT_PATTERNS):

            expected = expected_output(ic_code, a, b)

            actual = (
                output_bytes[pattern_index] >> gate
            ) & 1

            passed = actual == expected

            if not passed:
                gate_passed = False

            row = {
                "ic_type": ic_name,
                "gate": gate + 1,
                "a": a,
                "b": b,
                "expected": expected,
                "actual": actual,
                "passed": passed,
            }

            rows.append(row)
            gate_rows.append(row)

        gate_results.append({
            "gate": gate + 1,
            "status": "PASS" if gate_passed else "FAIL",
            "passed": gate_passed,
            "observations": gate_rows,
        })

    return {
    "ic_type": ic_name,
    "ic_code": ic_code,

    # Preserve the four FPGA output bytes
    "outputs": {
        "00": output_bytes[0] & 0x0F,
        "01": output_bytes[1] & 0x0F,
        "10": output_bytes[2] & 0x0F,
        "11": output_bytes[3] & 0x0F,
    },

    "gate_results": gate_results,
    "rows": rows,
    "raw_packet": packet.hex(" ").upper(),
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
}


# =====================================================
# FPGA UART COMMUNICATION
# =====================================================

class FPGAUART:

    def __init__(
        self,
        port,
        baudrate=BAUD_RATE,
        timeout=2
    ):

        self.port = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=timeout,
        )

        # Allow the serial connection to settle.
        time.sleep(1)

        # Clear stale bytes from the receive buffer.
        self.port.reset_input_buffer()

    def read_packet(self):
        """Find the A5 5A header and read the remaining six bytes."""

        while True:

            first = self.port.read(1)

            if not first:
                return None

            if first[0] != 0xA5:
                continue

            second = self.port.read(1)

            if not second:
                return None

            if second[0] != 0x5A:
                continue

            remaining = self.port.read(6)

            if len(remaining) != 6:
                continue

            packet = bytes([0xA5, 0x5A]) + remaining

            try:
                return decode_packet(packet)

            except ValueError as error:
                print(f"Invalid FPGA packet: {error}")
                continue

    def read_sweep(self):
        """Wait for and return one complete IC test sweep."""
        return self.read_packet()

    def close(self):
        if self.port and self.port.is_open:
            self.port.close()


# =====================================================
# SAVE HARDWARE RESULTS
# =====================================================

def save_sweep_csv(sweep, filename=None):
    """Append all 16 gate observations to the history CSV."""

    path = (
        Path(filename)
        if filename
        else DEFAULT_HISTORY_PATH
    )

    path.parent.mkdir(parents=True, exist_ok=True)

    columns = [
        "timestamp",
        "ic_type",
        "gate",
        "a",
        "b",
        "expected",
        "actual",
        "passed",
    ]

    file_exists = path.exists()

    with path.open("a", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        if not file_exists:
            writer.writeheader()

        for row in sweep["rows"]:

            writer.writerow({
                "timestamp": sweep["timestamp"],
                **row,
            })


# =====================================================
# STANDALONE UART TEST
# =====================================================

if __name__ == "__main__":

    # Replace COM5 with the port shown on your computer.
    PORT = "COM7"   

    fpga = FPGAUART(PORT)

    print(f"Connected to FPGA on {PORT}")
    print("Waiting for test packets...\n")

    try:

        while True:

            sweep = fpga.read_sweep()

            if sweep is None:
                continue

            print("=" * 50)
            print("IC TYPE:", sweep["ic_type"])
            print("TIME:", sweep["timestamp"])
            print("=" * 50)

            for gate in sweep["gate_results"]:

                print(
                    f"Gate {gate['gate']}: "
                    f"{gate['status']}"
                )

            print("\nAll observations:")

            for row in sweep["rows"]:
                print(
                    f"Gate {row['gate']} | "
                    f"A={row['a']} B={row['b']} | "
                    f"Expected={row['expected']} | "
                    f"Actual={row['actual']} | "
                    f"{'PASS' if row['passed'] else 'FAIL'}"
                )

            save_sweep_csv(sweep)

            print(
                f"\nSaved to {DEFAULT_HISTORY_PATH}"
            )

    except KeyboardInterrupt:
        print("\nStopping serial receiver...")

    finally:
        fpga.close()

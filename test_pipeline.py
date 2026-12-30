
import serial

from hardware.uart_decoder import decode_packet
from core.fault_classifier import classify_outputs

PORT = "COM7"
BAUD_RATE = 115200

ser = serial.Serial(PORT, BAUD_RATE, timeout=2)

buffer = bytearray()

print("Connected to PYNQ-Z2")
print("Waiting for valid FPGA packets...\n")

try:
    while True:

        data = ser.read(ser.in_waiting or 1)

        if not data:
            continue

        buffer.extend(data)

        while True:

            index = buffer.find(b'\xA5\x5A')

            if index == -1:
                if len(buffer) > 1:
                    del buffer[:-1]
                break

            if index > 0:
                del buffer[:index]

            if len(buffer) < 8:
                break

            packet = bytes(buffer[:8])
            del buffer[:8]

            decoded = decode_packet(packet)

            if decoded is None:
                print("Invalid packet")
                continue

            results = classify_outputs(
                decoded["ic_type"],
                decoded["outputs"]
            )

            print("\n========== IC TEST RESULTS ==========")
            print("IC Type:", decoded["ic_type"])
            print("Outputs:", decoded["outputs"])

            for gate, result in results.items():

                print(f"\n{gate}")
                print("Expected:", result["expected"])
                print("Actual:", result["actual"])
                print("Mismatches:", result["mismatch_count"])
                print("Fault:", result["fault"])

            print("=" * 38)

except KeyboardInterrupt:
    print("\nTesting stopped.")

finally:
    ser.close()

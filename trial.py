
import serial
import time

PORT = "COM7"
BAUD_RATE = 115200

ser = serial.Serial(PORT, BAUD_RATE, timeout=1)

print("Connected to PYNQ-Z2")
print("Capturing raw UART data...\n")

buffer = bytearray()

try:
    while True:
        data = ser.read(ser.in_waiting or 1)

        if not data:
            continue

        buffer.extend(data)

        while True:
            header_index = buffer.find(b'\xA5\x5A')

            if header_index == -1:
                if len(buffer) > 1:
                    del buffer[:-1]
                break

            if header_index > 0:
                del buffer[:header_index]

            if len(buffer) < 8:
                break

            packet = bytes(buffer[:8])

            calculated = 0

            for byte in packet[:7]:
                calculated ^= byte

            calculated = (~calculated) & 0xFF

            received = packet[7]

            print("Raw packet:       ", packet.hex(" ").upper())
            print(f"Calculated checksum: {calculated:02X}")
            print(f"Received checksum: {received:02X}")
            print("Checksum matches: ", calculated == received)
            print("-" * 45)

            del buffer[:8]

except KeyboardInterrupt:
    print("\nCapture stopped.")

finally:
    ser.close()

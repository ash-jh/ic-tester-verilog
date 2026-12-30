
HEADER = bytes([0xA5, 0x5A])

IC_TYPES = {
    0: "AND",
    1: "OR",
    2: "NAND"
}


def decode_packet(packet):

    if len(packet) != 8:
        return None

    if packet[:2] != HEADER:
        return None

    # Match the exact checksum implementation in Verilog
    checksum = 0

    for byte in packet[2:7]:
        checksum ^= byte

    if checksum != packet[7]:
        print("Invalid checksum!")
        return None

    ic_code = packet[2]

    if ic_code not in IC_TYPES:
        return None

    # Each output byte contains four physical IC outputs
    outputs = {
        "00": packet[3] & 0x0F,
        "01": packet[4] & 0x0F,
        "10": packet[5] & 0x0F,
        "11": packet[6] & 0x0F
    }

    return {
        "ic_type": IC_TYPES[ic_code],
        "ic_code": ic_code,
        "outputs": outputs,
        "checksum_valid": True
    }

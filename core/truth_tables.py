TRUTH_TABLES = {
    "AND": {
        "inputs": 2,
        "function": lambda a, b: a & b
    },
    "OR": {
        "inputs": 2,
        "function": lambda a, b: a | b
    },
    "NOT": {
        "inputs": 1,
        "function": lambda a: 1 - a
    },
    "NAND": {
        "inputs": 2,
        "function": lambda a, b: 1 - (a & b)
    },
    "NOR": {
        "inputs": 2,
        "function": lambda a, b: 1 - (a | b)
    },
    "XOR": {
        "inputs": 2,
        "function": lambda a, b: a ^ b
    }
}


def get_truth_table(gate):
    config = TRUTH_TABLES[gate]
    rows = []

    if config["inputs"] == 1:
        for a in (0, 1):
            rows.append({
                "A": a,
                "Expected": config["function"](a)
            })
    else:
        for a in (0, 1):
            for b in (0, 1):
                rows.append({
                    "A": a,
                    "B": b,
                    "Expected": config["function"](a, b)
                })

    return rows
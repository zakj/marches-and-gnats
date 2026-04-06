from logic_mill import HALT, INIT, L, Machine, R

m = Machine()

INPUT = "abcdefghijklmnopqrstuvwxyzäöõü-"

m.scan(INIT, INPUT, R)
m.rule(INIT, "_", "pickup", "#", L)

m.scan("pickup", ".", L)
for current in INPUT:
    m.rule("pickup", current, f"carry-{current}", ".", R)
    m.scan(f"carry-{current}", INPUT + ".#", R)
    m.rule(f"carry-{current}", "_", "seek-#", current, L)

m.scan("seek-#", INPUT, L)
m.rule("seek-#", "#", "pickup", "#", L)

m.rule("pickup", "_", "erase", "_", R)
m.erase("erase", ".", R)
m.rule("erase", "#", HALT, "_", R)


test = m.cases(
    ("hello-world", "dlrow-olleh"),
    ("even", "neve"),
    ("odd", "ddo"),
)


if __name__ == "__main__":
    m.print()

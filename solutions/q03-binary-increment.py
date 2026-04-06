from logic_mill import HALT, INIT, L, Machine, R

m = Machine()
m.rule(INIT, "0", INIT, "_", R)
m.rule(INIT, "_", HALT, "1", R)
m.rule(INIT, "1", "SCAN", "1", R)
m.scan("SCAN", "01", R)
m.rule("SCAN", "_", "CARRY", "_", L)
m.rule("CARRY", "0", HALT, "1", L)
m.rule("CARRY", "1", "CARRY", "0", L)
m.rule("CARRY", "_", HALT, "1", L)


test = m.cases(
    ("1010", "1011"),
    ("111", "1000"),
    ("0", "1"),
    ("001", "10"),
    ("1", "10"),
)


if __name__ == "__main__":
    m.print()

from logic_mill import HALT, INIT, Machine, R

m = Machine()
m.rule(INIT, "|", "ODD", "_", R)
m.rule("ODD", "|", "EVEN", "_", R)
m.rule("EVEN", "|", "ODD", "_", R)
m.rule("ODD", "_", HALT, "O", R)
m.rule("EVEN", "_", HALT, "E", R)


test = m.cases(
    ("|||||||", "O"),
    ("||||||", "E"),
    ("|", "O"),
    ("||", "E"),
)


if __name__ == "__main__":
    m.print()

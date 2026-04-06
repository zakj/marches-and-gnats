from logic_mill import HALT, INIT, Machine, R

m = Machine()
m.rule(INIT, "|", "ADD", "_", R)
m.scan("ADD", "|", R)
m.rule("ADD", "+", HALT, "|", R)


test = m.cases(
    ("|||+||||", "|||||||"),
    ("|+|", "||"),
    ("|+||||||", "|||||||"),
)


if __name__ == "__main__":
    m.print()

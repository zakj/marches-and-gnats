from logic_mill import HALT, INIT, L, Machine, R

m = Machine()

m.scan(INIT, "|", R)
m.rule(INIT, "-", "find-mark", "_", R)

m.scan("find-mark", "_", R)
m.rule("find-mark", "|", "sub-l", "$", L)
m.rule("find-mark", "$", "sub-r", "_", R)

m.rule("sub-r", "_", HALT, "_", R)
m.rule("sub-r", "|", "sub-l", "$", L)

m.scan("sub-l", "_", L)
m.rule("sub-l", "|", "find-mark", "_", R)


test = m.cases(
    ("|||||-||", "|||"),
    ("||-||", ""),
    ("|||||||-|", "||||||"),
)


if __name__ == "__main__":
    m.print()

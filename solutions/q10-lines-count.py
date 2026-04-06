from logic_mill import HALT, INIT, L, Machine, R

INPUT = "abcdefghijklmnopqrstuvwxyzäöõü-"


def one_pass(max_plus: int = 1022) -> Machine:
    """Count +s in states, output at end. Steps: n + k. Rules: ~33 * max_plus."""
    m = Machine()

    def state(n: int) -> str:
        return INIT if n == 0 else str(n)

    m.erase(INIT, INPUT, R)
    m.rule(INIT, "+", state(1), "_", R)
    m.rule(INIT, "_", HALT, "|", R)

    for n in range(1, max_plus + 1):
        s = state(n)
        m.erase(s, INPUT, R)
        if n < max_plus:
            m.rule(s, "+", state(n + 1), "_", R)
        m.rule(s, "_", state(n - 1), "|", R)

    return m


def two_pass(max_plus: int = 1020) -> Machine:
    """Reduce alphabet then count. Steps: 2n + k. Rules: ~3 * max_plus."""
    m = Machine()

    # Phase 1: reduce 31-char alphabet to ".", keep "+"
    m.scan(INIT, INPUT, R, write=".")
    m.rule(INIT, "+", INIT, "+", R)
    m.rule(INIT, "_", "rewind", "_", L)

    # Rewind to start
    m.rule("rewind", ".", "rewind", ".", L)
    m.rule("rewind", "+", "rewind", "+", L)
    m.rule("rewind", "_", "c0", "_", R)

    # Phase 2: count +s over reduced alphabet {., +, _}
    def state(n: int) -> str:
        return f"c{n}"

    m.rule("c0", ".", "c0", "_", R)
    m.rule("c0", "+", state(1), "_", R)
    m.rule("c0", "_", HALT, "|", R)

    for n in range(1, max_plus + 1):
        s = state(n)
        m.rule(s, ".", s, "_", R)
        if n < max_plus:
            m.rule(s, "+", state(n + 1), "_", R)
        m.rule(s, "_", state(n - 1), "|", R)

    return m


m = one_pass(645)

test = m.cases(
    ("hello+world+how-are-you", "|||"),
    ("hello", "|"),
    ("a+b", "||"),
    ("a+b+c+d+e", "|||||"),
)


if __name__ == "__main__":
    m.print()

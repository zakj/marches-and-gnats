from logic_mill import HALT, INIT, L, Machine, R

m = Machine()

# Scan past LHS to *, mark RHS | as M
m.scan(INIT, "|", R)
m.rule(INIT, "*", "MARK", "*", R)
m.rule("MARK", "|", "MARK", "M", R)
m.rule("MARK", "_", "TO_START", "_", L)

# Rewind: scan left over M, then handle * to check if LHS is exhausted
m.scan("TO_START", "M", L)
m.rule("TO_START", "*", "DONE?", "*", L)
m.rule("TO_START", "|", "TO_START", "|", L)  # still in LHS
m.rule("TO_START", "_", "CONSUME", "_", R)

# DONE? — are we left of * with no more LHS |?
m.rule("DONE?", "_", "DONE", "_", R)
m.rule("DONE?", "|", "TO_START", "|", L)

# Consume one LHS |, scan right to find first M
m.rule("CONSUME", "|", "FIND_M", "_", R)
m.scan("FIND_M", "|*", R)
m.rule("FIND_M", "M", "APPEND", "x", R)

# Append: scan right past remaining markers and output, write | at end
m.scan("APPEND", "Mx|", R)
m.rule("APPEND", "_", "NEXT_M", "|", L)

# Go back left for next M
m.scan("NEXT_M", "|x", L)
m.rule("NEXT_M", "M", "APPEND", "x", R)
m.rule("NEXT_M", "*", "SWAP", "*", R)

# Swap all x back to M for next round, then rewind
m.rule("SWAP", "x", "SWAP", "M", R)
m.rule("SWAP", "|", "TO_START", "|", L)

# Cleanup: erase * and remaining M markers
m.rule("DONE", "*", "DONE", "_", R)
m.rule("DONE", "M", "DONE", "_", R)
m.rule("DONE", "|", HALT, "|", R)


test = m.cases(
    ("||*|||", "||||||"),
    ("|*|", "|"),
    ("|||*||", "||||||"),
    ("|*|||||", "|||||"),
)


if __name__ == "__main__":
    m.print()

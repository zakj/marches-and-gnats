from logic_mill import HALT, INIT, L, Machine, R

m = Machine()

K = 200  # binary-searched until I found the lowest-possible K

# Count left |'s in states. At comma, optimistically write > and count down right.
# If right exhausts first, > is already correct — just halt.
# If right matches or exceeds left, scan back to fix the operator.

m.rule(INIT, "|", "left-1", "|", R)

for i in range(1, K):
    m.rule(f"left-{i}", "|", f"left-{i + 1}", "|", R)
    m.rule(f"left-{i}", ",", f"right-{i}", ">", R)

m.rule(f"left-{K}", ",", f"right-{K}", ">", R)

for i in range(K, 0, -1):
    m.rule(f"right-{i}", "|", f"right-{i - 1}", "|", R)
    m.rule(f"right-{i}", "_", HALT, "_", R)

m.rule("right-0", "|", "less", "|", L)
m.scan("less", "|", L)
m.rule("less", ">", HALT, "<", L)

m.rule("right-0", "_", "equal", "_", L)
m.scan("equal", "|", L)
m.rule("equal", ">", HALT, "=", L)


test = m.cases(
    ("|||,||||", "|||<||||"),
    ("||||,|||", "||||>|||"),
    ("|||,|||", "|||=|||"),
)

if __name__ == "__main__":
    m.print()

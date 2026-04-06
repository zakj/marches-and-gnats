from logic_mill import HALT, INIT, L, Machine, R

m = Machine()

# For each w or ch, insert [ before and ] after by right-shifting the tape
# twice. Rewind checks whether it hit [ (first shift done) or > (second shift
# done) to decide what to do next.

INPUT = "abcdefghijklmnopqrstuvwxyzäöõü-"

m.scan(INIT, INPUT, R, exclude="wc")
m.rule(INIT, "w", "carry-w", "[", R)
m.rule(INIT, "c", "peek-ch", "c", R)
m.rule(INIT, "_", HALT, "_", R)

m.scan("peek-ch", INPUT + "]_", L, to="not-ch", exclude="h")
m.rule("peek-ch", "h", "found-ch", "h", L)
m.rule("not-ch", "c", INIT, "c", R)
m.rule("found-ch", "c", "carry-c", "[", R)

for carried in INPUT:
    for current in INPUT:
        m.rule(f"carry-{carried}", current, f"carry-{current}", carried, R)
    m.rule(f"carry-{carried}", "_", "rewind", carried, L)

m.scan("rewind", INPUT, L)
m.rule("rewind", "[", "after-[", "[", R)
m.rule("rewind", "]", INIT, "]", R)

m.rule("after-[", "w", "insert-]", "w", R)
m.rule("after-[", "c", "after-[c", "c", R)
m.rule("after-[c", "h", "insert-]", "h", R)

for current in INPUT:
    m.rule("insert-]", current, f"carry-{current}", "]", R)
m.rule("insert-]", "_", HALT, "]", R)


test = m.cases(
    (
        "wõta-wastu-mu-soow-ja-chillitse-toomemäel",
        "[w]õta-[w]astu-mu-soo[w]-ja-[ch]illitse-toomemäel",
    ),
    ("w", "[w]"),
    ("ch", "[ch]"),
    ("abc", "abc"),
    ("cw", "c[w]"),
    ("wch", "[w][ch]"),
    ("cch", "c[ch]"),
    ("ww", "[w][w]"),
)


if __name__ == "__main__":
    m.print()

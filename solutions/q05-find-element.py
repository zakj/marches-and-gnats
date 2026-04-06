from logic_mill import HALT, INIT, L, Machine, R

m = Machine()

# Consume one index |
m.rule(INIT, "|", "done?", "_", R)

# Check if index exhausted
m.rule("done?", "|", "find-sep", "|", R)
m.rule("done?", ":", "found", "_", R)

# More index left: scan to :, erase element, go back left to :
m.scan("find-sep", "|", R)
m.rule("find-sep", ":", "wipe-elem", ":", R)
m.erase("wipe-elem", "_|", R)
m.rule("wipe-elem", ",", "back-sep", "_", L)
m.scan("back-sep", "_", L)
m.rule("back-sep", ":", "next-idx", ":", L)
m.scan("next-idx", "|", L)
m.rule("next-idx", "_", INIT, "_", R)

# Found element: skip blanks, keep it, erase rest
m.scan("found", "_", R)
m.rule("found", "|", "skip-elem", "|", R)
m.scan("skip-elem", "|", R)
m.rule("skip-elem", ",", "wipe-rest", "_", R)
m.rule("skip-elem", "_", HALT, "_", R)
m.erase("wipe-rest", "|,", R)
m.rule("wipe-rest", "_", HALT, "_", R)


test = m.cases(
    ("||:|||,|||||,||||||||,||||", "|||||"),
    ("|:|||,|||||", "|||"),
    ("|||:||,|||,||||", "||||"),
)


if __name__ == "__main__":
    m.print()

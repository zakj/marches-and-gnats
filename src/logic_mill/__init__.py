"""Logic Mill Turing machine compiler.

Helpers for generating transition rules for mng.quest puzzles.
Use Python as the DSL — loops, functions, and string formatting
handle the repetition that makes hand-written TM programs tedious.

Core idea: `scan` and `erase` generate the looping rules for a state.
Trigger rules (what happens when the loop ends) are explicit `rule()` calls.

Design philosophy: the library handles TM-specific concerns (rule emission,
dedup, validation). Algorithm patterns (digit arithmetic, character mapping)
are expressed as Python loops over `rule()` — the loop IS the abstraction.
"""

import functools
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

from logic_mill.evaluator import LogicMill, parse_transition_rules

MAX_STATES = 1024
MAX_CHARS = 710_000
MAX_STATE_LEN = 32

INIT = "INIT"
HALT = "HALT"

L = "L"
R = "R"
type Dir = Literal["L", "R"]


@dataclass(frozen=True)
class Rule:
    state: str
    read: str
    next_state: str
    write: str
    move: Dir

    def __str__(self) -> str:
        return f"{self.state} {self.read} {self.next_state} {self.write} {self.move}"


class Machine:
    def __init__(self) -> None:
        self.rules: list[Rule] = []
        self.states: set[str] = set()
        self._seen: set[tuple[str, str]] = set()
        self.runs: list[tuple[str, int]] = []

    def rule(
        self, state: str, read: str, next_state: str, write: str, move: Dir
    ) -> None:
        if len(read) != 1:
            raise ValueError(f"Read symbol must be single char: {read!r}")
        if len(write) != 1:
            raise ValueError(f"Write symbol must be single char: {write!r}")
        for s in (state, next_state):
            if len(s) > MAX_STATE_LEN:
                raise ValueError(f"State name too long: {s!r}")
        key = (state, read)
        if key in self._seen:
            raise ValueError(f"Duplicate rule for ({state}, {read!r})")
        self._seen.add(key)
        self.rules.append(Rule(state, read, next_state, write, move))
        self.states.add(state)
        self.states.add(next_state)

    def _syms(self, over: Iterable[str], exclude: str) -> set[str]:
        return set(over) - set(exclude)

    def scan(
        self,
        state: str,
        over: Iterable[str],
        move: Dir,
        *,
        write: str = "",
        to: str = "",
        exclude: str = "",
    ) -> None:
        next_state = to or state
        for sym in self._syms(over, exclude):
            self.rule(state, sym, next_state, write or sym, move)

    def erase(
        self,
        state: str,
        over: Iterable[str],
        move: Dir,
        *,
        to: str = "",
        exclude: str = "",
    ) -> None:
        next_state = to or state
        for sym in self._syms(over, exclude):
            self.rule(state, sym, next_state, "_", move)

    def compile(self) -> str:
        states = self.states
        if INIT not in states or HALT not in states:
            raise ValueError(f"{INIT} and {HALT} states are required")
        if len(states) > MAX_STATES:
            raise ValueError(f"Too many states: {len(states)} (max {MAX_STATES})")
        output = "\n".join(str(r) for r in self.rules)
        if len(output) > MAX_CHARS:
            raise ValueError(f"Output too long: {len(output)} chars (max {MAX_CHARS})")
        return output

    @functools.cached_property
    def _evaluator(self) -> LogicMill:
        return LogicMill(parse_transition_rules(self.compile()))

    def run(self, input_tape: str) -> tuple[str, int]:
        return self._evaluator.run(input_tape)

    def expect(self, input_tape: str, expected: str) -> None:
        result, steps = self.run(input_tape)
        self.runs.append((input_tape, steps))
        assert result == expected

    def cases(self, *cases: tuple[str, str]):
        """Return a pytest-parametrized test function for the given (input, expected) pairs."""
        import pytest

        @pytest.mark.parametrize("input_tape, expected", cases)
        def test(input_tape: str, expected: str) -> None:
            self.expect(input_tape, expected)

        test._machine = self  # pyright: ignore[reportFunctionMemberAccess]
        return test

    def print(self) -> None:
        output = self.compile()
        print(output)
        stats = [
            f"Rules: {len(self.rules)}",
            f"States: {len(self.states)}/{MAX_STATES}",
            f"Chars: {len(output)}/{MAX_CHARS}",
        ]
        print(f"// {', '.join(stats)}", file=sys.stderr)

# From <https://mng.quest/logic_mill.py>

"""
Logic Mill implementation.

This module provides a simple implementation of a Turing machine.

LICENSE: MIT
"""

RIGHT = "R"
LEFT = "L"
BLANK = "_"
COMMENT_PREFIX = "//"


TransitionType = tuple[str, str, str, str, str]


def parse_transition_rules(transition_rules_str: str) -> list[TransitionType]:
    transitions_list: list[TransitionType] = []
    for raw_line in transition_rules_str.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(COMMENT_PREFIX):
            continue
        line = line.split(COMMENT_PREFIX, 1)[0].strip()

        values: list[str] = []
        for raw_val in line.split(" "):
            val = raw_val.strip()
            if not val:
                continue
            values.append(val)

        transitions_list.append(tuple(values))  # type: ignore[arg-type]
    return transitions_list


class InvalidTransitionError(Exception):
    pass


class MissingTransitionError(Exception):
    pass


class InvalidSymbolError(Exception):
    pass


class LogicMill:
    def __init__(
        self,
        transitions_list: list[TransitionType],
        initial_state: str = "INIT",
        halt_state: str = "HALT",
        blank_symbol: str = BLANK,
        max_states: int = 2**10,
    ) -> None:
        self.initial_state = initial_state
        self.halt_state = halt_state
        self.blank_symbol = blank_symbol
        self.max_states = max_states
        self.transitions = self._parse_transitions_list(
            transitions_list, initial_state, halt_state
        )
        self._set_tape("")

    def _validate_transition(self, transition: TransitionType) -> TransitionType:
        if len(transition) != 5:
            raise InvalidTransitionError(f"Invalid transition: {transition}")
        current_state, current_symbol, new_state, new_symbol, move_direction = (
            transition
        )
        if move_direction not in [LEFT, RIGHT]:
            raise InvalidTransitionError(f"Invalid moveDirection: {move_direction}")
        if len(current_symbol) != 1:
            raise InvalidSymbolError(f"Invalid current symbol {current_symbol}")
        if len(new_symbol) != 1:
            raise InvalidSymbolError(f"Invalid new symbol {new_symbol}")
        return current_state, current_symbol, new_state, new_symbol, move_direction

    def _parse_transitions_list(self, transitions_list, initial_state, halt_state):
        transitions: dict[str, dict[str, tuple[str, str, str]]] = {}
        has_halt_state = False
        for transition in transitions_list:
            cs, csym, ns, nsym, md = self._validate_transition(transition)
            if cs not in transitions:
                transitions[cs] = {}
            if csym in transitions[cs]:
                raise InvalidTransitionError(
                    f"Duplicate transition for state {cs} and symbol {csym}"
                )
            transitions[cs][csym] = (ns, nsym, md)
            if ns == halt_state:
                has_halt_state = True

        if initial_state not in transitions:
            raise InvalidTransitionError(f"Initial state {initial_state} not found")
        if not has_halt_state:
            raise InvalidTransitionError(f"Halt state {halt_state} not found")
        if len(transitions) > self.max_states:
            raise InvalidTransitionError(f"Too many states: {len(transitions)}")
        return transitions

    def _set_tape(self, input_tape: str) -> None:
        self.tape: dict[int, str] = {
            i: s for i, s in enumerate(input_tape) if s != self.blank_symbol
        }
        self.head_position = 0
        self.current_state = self.initial_state

    def _render_tape(self, *, strip_blank: bool = True) -> str:
        if not self.tape:
            return ""
        min_pos = min(self.tape.keys())
        max_pos = max(self.tape.keys())
        tape_str = ""
        for i in range(min_pos, max_pos + 1):
            tape_str += self.tape.get(i, self.blank_symbol)
        if strip_blank:
            tape_str = tape_str.strip(self.blank_symbol)
        return tape_str

    def run(
        self,
        input_tape: str,
        max_steps: int = 20_000_000,
        *,
        verbose: bool = False,
    ) -> tuple[str, int]:
        self._set_tape(input_tape)
        steps_count = 0
        while steps_count < max_steps:
            if self.current_state == self.halt_state:
                return (self._render_tape(), steps_count)

            current_symbol = self.tape.get(self.head_position, self.blank_symbol)
            transition = self.transitions.get(self.current_state, {}).get(
                current_symbol
            )
            if not transition:
                raise MissingTransitionError(
                    f"No transition for symbol {current_symbol!r} "
                    f"in state {self.current_state}"
                )

            new_state, new_symbol, move_direction = transition
            if new_symbol == self.blank_symbol:
                self.tape.pop(self.head_position, None)
            else:
                self.tape[self.head_position] = new_symbol

            self.current_state = new_state
            if move_direction == LEFT:
                self.head_position -= 1
            elif move_direction == RIGHT:
                self.head_position += 1
            steps_count += 1

        raise RuntimeError(f"Max steps reached ({max_steps})")

from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

pytest.register_assert_rewrite("logic_mill")

if TYPE_CHECKING:
    from logic_mill import Machine

_collected_items: list[pytest.Item] = []


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    _collected_items.extend(items)


def pytest_terminal_summary(terminalreporter: pytest.TerminalReporter) -> None:
    seen: dict[str, Machine] = {}
    for item in _collected_items:
        if not isinstance(item, pytest.Function):
            continue
        machine: Machine | None = getattr(cast(object, item.obj), "_machine", None)
        if machine is not None:
            name = Path(item.fspath).stem
            _ = seen.setdefault(name, machine)

    if not seen:
        return

    lines: list[tuple[str, int, int, int, int]] = []
    for name, machine in seen.items():
        rules = len(machine.rules)
        states = len(machine.states)
        total_steps = sum(steps for _, steps in machine.runs)
        cases = len(machine.runs)
        lines.append((name, rules, states, total_steps, cases))

    terminalreporter.write_sep("=", "machine stats")
    for name, rules, states, total_steps, cases in lines:
        terminalreporter.write_line(
            f"{name:<30} {rules:>5} rules  {states:>4} states  {total_steps:>8} steps  ({cases} cases)"
        )

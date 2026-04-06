"""Generate Graphviz DOT state diagrams from a Machine's rules."""

import importlib.util
import sys
from dataclasses import dataclass, field

from logic_mill import HALT, INIT, L, Dir, Machine


@dataclass
class Edge:
    src: str
    dst: str
    reads: set[str] = field(default_factory=set)
    writes: set[str] = field(default_factory=set)
    moves: set[Dir] = field(default_factory=set)

    @property
    def is_self_loop(self) -> bool:
        return self.src == self.dst

    @property
    def uniform_write(self) -> str | None:
        if len(self.writes) == 1:
            return next(iter(self.writes))
        return None

    @property
    def is_transform(self) -> bool:
        w = self.uniform_write
        return w is not None and w not in self.reads


@dataclass
class Graph:
    edges: list[Edge]
    all_reads: dict[str, set[str]]
    non_self_reads: dict[str, set[str]]


def _build_graph(machine: Machine, collapse: bool) -> Graph:
    group_map = _detect_groups(machine.states) if collapse else {}

    def remap(state: str) -> str:
        return group_map.get(state, state)

    edge_map: dict[tuple[str, str], Edge] = {}
    for r in machine.rules:
        src, dst = remap(r.state), remap(r.next_state)
        key = (src, dst)
        if key not in edge_map:
            edge_map[key] = Edge(src, dst)
        edge_map[key].reads.add(r.read)
        edge_map[key].writes.add(r.write)
        edge_map[key].moves.add(r.move)

    edges = list(edge_map.values())

    all_reads: dict[str, set[str]] = {}
    non_self_reads: dict[str, set[str]] = {}
    for e in edges:
        all_reads.setdefault(e.src, set()).update(e.reads)
        if not e.is_self_loop:
            non_self_reads.setdefault(e.src, set()).update(e.reads)

    return Graph(edges, all_reads, non_self_reads)


def _detect_groups(states: set[str]) -> dict[str, str]:
    """Find collapsible state groups (e.g., carry-a, carry-b → carry-*)."""
    prefixes: dict[str, set[str]] = {}
    for s in states:
        if s in (INIT, HALT):
            continue
        for sep in ("-", "_"):
            i = s.find(sep)
            if i > 0:
                prefixes.setdefault(s[: i + 1], set()).add(s)
                break

    group_map: dict[str, str] = {}
    for prefix, members in prefixes.items():
        if len(members) >= 3:
            for m in members:
                group_map[m] = f"{prefix}*"
    return group_map


def _edge_label(edge: Edge, graph: Graph) -> str:
    label = _trigger_label(edge, graph)
    if edge.is_transform:
        label = (label + "\\n" if label else "") + f"→{edge.uniform_write}"
    return label


def _trigger_label(edge: Edge, graph: Graph) -> str:
    src_reads = graph.all_reads[edge.src]
    reads = edge.reads

    if reads == src_reads:
        return ""

    excluded = src_reads - reads
    if len(reads) <= 5:
        label = "".join(sorted(reads))
    elif len(excluded) <= 5:
        label = "¬" + "".join(sorted(excluded))
    else:
        label = f"({len(reads)})"

    # Suppress redundant ¬ on self-loops when the excluded chars
    # are already visible as explicit branches
    if edge.is_self_loop and label.startswith("¬"):
        if excluded <= graph.non_self_reads.get(edge.src, set()):
            return ""

    return label


def _dot_id(s: str) -> str:
    if s.isalnum() and s.isascii():
        return s
    escaped = s.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def to_dot(machine: Machine, *, collapse: bool = True) -> str:
    graph = _build_graph(machine, collapse)

    lines = [
        "digraph {",
        "  node [shape=box]",
        "  edge [fontname=Menlo, fontcolor=blue]",
        f"  {INIT} [shape=doublecircle]",
        f"  {HALT} [shape=doublecircle]",
    ]

    for edge in sorted(graph.edges, key=lambda e: (e.src, e.dst)):
        attrs: list[str] = []

        if edge.moves == {L}:
            attrs.append("style=dashed")

        label = _edge_label(edge, graph)
        if label:
            attrs.append(f"label={_dot_id(label)}")

        attr_str = f" [{', '.join(attrs)}]" if attrs else ""
        lines.append(f"  {_dot_id(edge.src)} -> {_dot_id(edge.dst)}{attr_str}")

    lines.append("}")
    return "\n".join(lines)


def _load_machine(path: str) -> Machine:
    spec = importlib.util.spec_from_file_location("solution", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for attr in dir(mod):
        obj = getattr(mod, attr)
        if isinstance(obj, Machine):
            return obj
    raise ValueError(f"No Machine instance found in {path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m logic_mill.diagram <solution.py>", file=sys.stderr)
        sys.exit(1)
    machine = _load_machine(sys.argv[1])
    print(to_dot(machine))

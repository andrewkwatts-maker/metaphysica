"""Which row names a module READS and which it OUTPUTS, from its syntax tree.

A row name in a docstring, a quotation table or a bare list is neither. Only
these count, and only when the string is exactly the row name:

* read: the argument of a registry/dict read (``get_param("x")``,
  ``.get("x")``), a ``d["x"]`` load, or an entry of an input declaration
  (``required_inputs``, ``inputParams``, ``input_params``);
* output: ``set_param``, a ``path=`` keyword, a dict key, a ``d["x"] = ...``
  store, or an entry of an output declaration (``output_params``,
  ``outputParams``).

Module-level constants named in a declaration are followed. Not seen: a name
built at run time, a read through a loop variable, and a value passed as a
Python attribute without its row name.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import ast
from functools import lru_cache
from typing import Dict, FrozenSet, Iterator, Set, Tuple

__all__ = ["reads_and_outputs"]

_READ_CALLS = {"get", "get_param", "get_entry", "get_value", "require_param",
               "_get_param", "_reg_value"}
_WRITE_CALLS = {"set_param"}
_INPUT_NAMES = {"required_inputs", "inputParams", "input_params"}
_OUTPUT_NAMES = {"output_params", "outputParams"}


def _strings(node: ast.AST, consts: Dict[str, ast.AST]) -> Iterator[str]:
    """String literals under `node`, following module-level constant names."""
    for child in ast.walk(node):
        if isinstance(child, ast.Constant) and isinstance(child.value, str):
            yield child.value
        elif isinstance(child, ast.Name) and child.id in consts:
            rest = {k: v for k, v in consts.items() if k != child.id}
            yield from _strings(consts[child.id], rest)


def _declarations(node: ast.AST) -> Iterator[Tuple[str, ast.AST]]:
    """(declared name, value) for keywords, assignments and properties."""
    if isinstance(node, ast.keyword) and node.arg:
        yield node.arg, node.value
    elif isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name):
                yield target.id, node.value
    elif isinstance(node, ast.FunctionDef):
        for statement in node.body:
            if isinstance(statement, ast.Return) and statement.value:
                yield node.name, statement.value


def _first_argument(node: ast.Call) -> Tuple[str, Set[str]]:
    """The called name, and the first positional string argument if any."""
    func = node.func
    called = getattr(func, "attr", getattr(func, "id", ""))
    first = node.args[0] if node.args else None
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        return called, {first.value}
    return called, set()


def _visit(node: ast.AST, consts: Dict[str, ast.AST],
           reads: Set[str], outputs: Set[str]) -> None:
    if isinstance(node, ast.Call):
        called, names = _first_argument(node)
        if called in _READ_CALLS:
            reads.update(names)
        elif called in _WRITE_CALLS:
            outputs.update(names)
    elif isinstance(node, ast.Subscript):
        found = reads if isinstance(node.ctx, ast.Load) else outputs
        if isinstance(node.slice, ast.Constant):
            found.update(_strings(node.slice, {}))
    elif isinstance(node, ast.Dict):
        outputs.update(key.value for key in node.keys
                       if isinstance(key, ast.Constant)
                       and isinstance(key.value, str))
    for name, value in _declarations(node):
        if name in _INPUT_NAMES:
            reads.update(_strings(value, consts))
        elif name in _OUTPUT_NAMES or name == "path":
            outputs.update(_strings(value, consts))


@lru_cache(maxsize=None)
def reads_and_outputs(source: str) -> Tuple[FrozenSet[str], FrozenSet[str]]:
    """(strings read, strings output) by one module's source text."""
    tree = ast.parse(source.lstrip("\ufeff"))
    consts = {name: value for statement in tree.body
              if isinstance(statement, ast.Assign)
              for name, value in _declarations(statement)}
    reads: Set[str] = set()
    outputs: Set[str] = set()
    for node in ast.walk(tree):
        _visit(node, consts, reads, outputs)
    return frozenset(reads), frozenset(outputs)

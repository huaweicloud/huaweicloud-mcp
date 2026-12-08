# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Complexity gates: max cyclomatic complexity 20, max block depth 6."""

import ast
from pathlib import Path

import pytest
from radon.visitors import Function

MAX_COMPLEXITY = 20
MAX_DEPTH = 6
SRC = Path(__file__).resolve().parent.parent / "src"

FUNCTIONS = sorted(SRC.rglob("*.py"))


def _functions():
    """(file, name, complexity, depth) for every function and method."""
    from radon.complexity import cc_visit

    rows = []
    for path in FUNCTIONS:
        blocks = cc_visit(path.read_text())
        by_line = {}
        for block in blocks:
            if isinstance(block, Function):
                by_line[block.lineno] = (block.name, block.complexity)
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name, complexity = by_line.get(node.lineno, (node.name, 0))
                rows.append((str(path.relative_to(SRC)), name, complexity, _depth(node)))
    return rows


def _depth(func):
    """Max block-nesting depth inside one function (elif stays at level)."""
    best = 0

    def walk_stmts(stmts, d):
        nonlocal best
        best = max(best, d)
        for s in stmts:
            if isinstance(s, ast.If):
                walk_if(s, d)
                continue
            opens = isinstance(
                s,
                (ast.For, ast.While, ast.Try, ast.With, ast.AsyncFor, ast.AsyncWith, ast.Match),
            )
            for field in ("body", "orelse", "finalbody"):
                sub = getattr(s, field, None)
                if isinstance(sub, list) and sub:
                    walk_stmts(sub, d + 1 if opens else d)
            for h in getattr(s, "handlers", []):
                walk_stmts(h.body, d + 1)
            for c in getattr(s, "cases", []):
                walk_stmts(c.body, d + 1)

    def walk_if(stmt, d):
        nonlocal best
        best = max(best, d + 1)
        walk_stmts(stmt.body, d + 1)
        orelse = stmt.orelse
        if len(orelse) == 1 and isinstance(orelse[0], ast.If):
            walk_if(orelse[0], d)
        elif orelse:
            walk_stmts(orelse, d + 1)

    walk_stmts(func.body, 0)
    return best


@pytest.mark.parametrize(
    "file,name,complexity,depth",
    _functions(),
    ids=[f"{r[0]}:{r[1]}" for r in _functions()],
)
def test_complexity_and_depth_limits(file, name, complexity, depth):
    assert complexity <= MAX_COMPLEXITY, (
        f"{file}:{name} cyclomatic complexity {complexity} exceeds {MAX_COMPLEXITY}"
    )
    assert depth <= MAX_DEPTH, f"{file}:{name} nesting depth {depth} exceeds {MAX_DEPTH}"


def _src_files():
    return sorted(SRC.rglob("*.py"))


def test_no_assert_statements_in_production_code():
    for path in _src_files():
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Assert):
                pytest.fail(
                    f"{path.relative_to(SRC)}:{node.lineno} assert is forbidden in "
                    "production code; raise an explicit error instead"
                )


def test_os_open_specifies_file_mode():
    for path in _src_files():
        _require_open_mode(path)


def _require_open_mode(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "open"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "os"
        ):
            has_mode = len(node.args) >= 3 or any(kw.arg == "mode" for kw in node.keywords)
            if not has_mode:
                pytest.fail(
                    f"{path.relative_to(SRC)}:{node.lineno} os.open without an "
                    "explicit file mode; pass the least privilege mode (e.g. 0o600)"
                )


def test_no_local_import_shadows_module_binding():
    for path in _all_files():
        _require_no_import_shadow(path)


def test_no_local_assignment_shadows_module_import():
    for path in _all_files():
        _require_no_assignment_shadow(path)


def test_no_silently_suppressed_broad_except():
    for path in _all_files():
        _require_no_silent_broad_except(path)


def test_branch_return_type_consistency():
    for path in _src_files():
        _require_consistent_returns(path)


_NESTED_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


def _own_returns(func):
    """Return statements of one function, excluding nested function scopes."""
    returns = []

    def visit(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, _NESTED_SCOPES):
                continue
            if isinstance(child, ast.Return):
                returns.append(child)
            visit(child)

    visit(func)
    return returns


def _return_shape(node):
    """Statically classifiable return shape; None means compatible/ignorable."""
    if node is None:
        return None
    if isinstance(node, ast.Constant):
        if node.value is None:
            return None
        return f"const:{type(node.value).__name__}"
    if isinstance(node, ast.JoinedStr):
        return "const:str"
    if isinstance(node, ast.Dict):
        return "dict"
    if isinstance(node, ast.List):
        return "list"
    if isinstance(node, ast.Set):
        return "set"
    if isinstance(node, ast.Tuple):
        return f"tuple:{len(node.elts)}"
    return None


def _require_consistent_returns(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        seen = {}
        for ret in _own_returns(node):
            label = _return_shape(ret.value)
            if label is None:
                continue
            seen.setdefault(label, ret.lineno)
        if len(seen) >= 2:
            detail = ", ".join(f"{shape} at line {line}" for shape, line in sorted(seen.items()))
            pytest.fail(
                f"{path.relative_to(SRC)}:{node.lineno} {node.name}: branches return "
                f"inconsistent shapes ({detail}); keep the return type and value "
                "count identical across all branches"
            )


def _module_level_bindings(tree):
    """Every name bound at module scope: imports, assignments, defs and classes."""
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            names.update(a.asname or a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.update(a.asname or a.name for a in node.names)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def _require_no_import_shadow(path):
    tree = ast.parse(path.read_text())
    module_names = _module_level_bindings(tree)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for stmt in ast.walk(node):
            names = []
            if isinstance(stmt, ast.Import):
                names = [a.asname or a.name.split(".")[0] for a in stmt.names]
            elif isinstance(stmt, ast.ImportFrom):
                names = [a.asname or a.name for a in stmt.names]
            for name in names:
                if name in module_names:
                    pytest.fail(
                        f"{path.relative_to(SRC.parent)}:{stmt.lineno} local import "
                        f"{name} shadows the module-level identifier"
                    )


def _require_no_assignment_shadow(path):
    tree = ast.parse(path.read_text())
    module_imports = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            module_imports.update(a.asname or a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            module_imports.update(a.asname or a.name for a in node.names)
    if not module_imports:
        return
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for stmt in ast.walk(node):
            targets = []
            if isinstance(stmt, ast.Assign):
                targets = [t for t in stmt.targets if isinstance(t, ast.Name)]
            elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                targets = [stmt.target]
            for target in targets:
                if target.id in module_imports:
                    pytest.fail(
                        f"{path.relative_to(SRC.parent)}:{stmt.lineno} local assignment "
                        f"shadows the module-level import '{target.id}'"
                    )


_LOG_CALL_NAMES = {
    "log",
    "debug",
    "info",
    "warning",
    "warn",
    "error",
    "exception",
    "critical",
    "_log",
    "print",
}


def _require_no_silent_broad_except(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if not isinstance(node, ast.ExceptHandler) or not _is_broad_except(node):
            continue
        scope = ast.Module(body=node.body, type_ignores=[])
        has_raise = any(isinstance(stmt, ast.Raise) for stmt in ast.walk(scope))
        uses_exc = bool(node.name) and any(
            isinstance(stmt, ast.Name) and stmt.id == node.name for stmt in ast.walk(scope)
        )
        has_log = any(
            isinstance(stmt, ast.Call) and _call_name(stmt) in _LOG_CALL_NAMES
            for stmt in ast.walk(scope)
        )
        if has_raise or uses_exc or has_log:
            continue
        label = "bare except" if node.type is None else f"except {node.type.id}"
        pytest.fail(
            f"{path.relative_to(SRC.parent)}:{node.lineno} {label} silently suppresses "
            "the exception; capture it, log the root cause, or re-raise"
        )


def _is_broad_except(handler):
    if handler.type is None:
        return True
    return isinstance(handler.type, ast.Name) and handler.type.id in ("Exception", "BaseException")


def _call_name(call):
    func = call.func
    if isinstance(func, ast.Attribute):
        return func.attr
    if isinstance(func, ast.Name):
        return func.id
    return ""


def _all_files():
    return (
        sorted(SRC.parent.rglob("*.py"))
        if False
        else sorted(
            list((SRC.parent / "src").rglob("*.py")) + list((SRC.parent / "tests").rglob("*.py"))
        )
    )


def test_max_indentation_depth():
    for path in _all_files():
        deepest, current = 0, None
        for line in path.read_text().split("\n"):
            stripped = line.lstrip(" ")
            if stripped.startswith(("def ", "async def ", "class ")):
                current = True
            if current and stripped and not stripped.startswith("#"):
                deepest = max(deepest, (len(line) - len(stripped)) // 4)
        if deepest > MAX_DEPTH:
            pytest.fail(
                f"{path.relative_to(SRC.parent)}: indentation reaches {deepest} levels "
                f"(limit {MAX_DEPTH}); hoist nested literals or split the function"
            )

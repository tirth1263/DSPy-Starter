from __future__ import annotations

import ast
import math
import shutil
from typing import Any


def wikipedia_search(query: str, max_results: int = 5) -> list[str]:
    """Search Wikipedia for the given query and return likely page titles."""
    import wikipedia

    limit = max(1, min(int(max_results), 10))
    try:
        return wikipedia.search(query, results=limit)
    except Exception as exc:  # The tool should report API issues back to the agent.
        return [f"Wikipedia search error: {exc}"]


def get_wikipedia_page(title: str, max_chars: int = 3000) -> str:
    """Fetch a Wikipedia page by title and return a useful content excerpt."""
    import wikipedia

    limit = max(500, min(int(max_chars), 8000))
    try:
        page = wikipedia.page(title, auto_suggest=False)
    except wikipedia.exceptions.DisambiguationError as exc:
        options = ", ".join(exc.options[:8])
        return f"Disambiguation for {title!r}. Try one of: {options}"
    except wikipedia.exceptions.PageError:
        return f"No Wikipedia page found for {title!r}."
    except Exception as exc:
        return f"Wikipedia page error: {exc}"

    content = page.content.replace("\n\n", "\n").strip()
    if len(content) > limit:
        content = f"{content[:limit].rsplit(' ', 1)[0]}..."

    return f"Title: {page.title}\nURL: {page.url}\nExcerpt:\n{content}"


def python_interpreter(code: str) -> str:
    """Run small Python snippets for calculation and data transformation tasks."""
    if shutil.which("deno"):
        try:
            import dspy

            with dspy.PythonInterpreter() as interpreter:
                return str(interpreter(code))
        except Exception:
            pass

    try:
        return _safe_python_math(code)
    except Exception as exc:
        return f"Python execution error: {exc}"


_MATH_NAMES = {
    name: getattr(math, name)
    for name in dir(math)
    if not name.startswith("_") and callable(getattr(math, name))
}
_SAFE_NAMES: dict[str, Any] = {
    "abs": abs,
    "len": len,
    "max": max,
    "min": min,
    "pow": pow,
    "range": range,
    "round": round,
    "sorted": sorted,
    "sum": sum,
    "math": math,
    "e": math.e,
    "pi": math.pi,
    "tau": math.tau,
    **_MATH_NAMES,
}

_ALLOWED_BINOPS = (
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
)
_ALLOWED_UNARYOPS = (ast.UAdd, ast.USub)
_ALLOWED_EXPR_NODES = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Constant,
    ast.Name,
    ast.Load,
    ast.Call,
    ast.Attribute,
    ast.List,
    ast.Tuple,
)


def _safe_python_math(code: str) -> str:
    """Evaluate a tiny, safe subset of Python when Deno is not installed."""
    source = code.strip()
    if not source:
        return "No code supplied."

    tree = ast.parse(source, mode="exec")
    local_env: dict[str, Any] = {}
    printed: list[str] = []
    last_value: Any = None

    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            _assign_value(statement, local_env)
            continue

        if isinstance(statement, ast.Expr):
            last_value = _eval_expression_statement(statement.value, local_env, printed)
            continue

        raise ValueError("Only assignments, expressions, and print(...) are supported.")

    if printed:
        return "\n".join(printed)
    if last_value is None:
        return "No result produced."
    return str(last_value)


def _assign_value(statement: ast.Assign, local_env: dict[str, Any]) -> None:
    if len(statement.targets) != 1 or not isinstance(statement.targets[0], ast.Name):
        raise ValueError("Only simple variable assignments are supported.")

    target = statement.targets[0].id
    if target.startswith("_") or target in _SAFE_NAMES:
        raise ValueError(f"{target!r} cannot be assigned.")

    local_env[target] = _eval_node(statement.value, local_env)


def _eval_expression_statement(
    node: ast.AST, local_env: dict[str, Any], printed: list[str]
) -> Any:
    if _is_print_call(node):
        values = [_eval_node(arg, local_env) for arg in node.args]  # type: ignore[attr-defined]
        output = " ".join(str(value) for value in values)
        printed.append(output)
        return output

    return _eval_node(node, local_env)


def _is_print_call(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "print"
        and not node.keywords
    )


def _eval_node(node: ast.AST, local_env: dict[str, Any]) -> Any:
    expression = ast.Expression(node)
    ast.fix_missing_locations(expression)
    _validate_expr(expression, local_env)
    names = {**_SAFE_NAMES, **local_env}
    return eval(compile(expression, "<safe-python>", "eval"), {"__builtins__": {}}, names)


def _validate_expr(node: ast.AST, local_env: dict[str, Any]) -> None:
    for child in ast.walk(node):
        if isinstance(child, ast.BinOp) and not isinstance(child.op, _ALLOWED_BINOPS):
            raise ValueError("Unsupported binary operator.")
        if isinstance(child, ast.UnaryOp) and not isinstance(child.op, _ALLOWED_UNARYOPS):
            raise ValueError("Unsupported unary operator.")
        if isinstance(child, ast.Name) and child.id not in _SAFE_NAMES and child.id not in local_env:
            raise ValueError(f"Unknown name: {child.id!r}.")
        if isinstance(child, ast.Call):
            _validate_call(child, local_env)
        if isinstance(child, ast.Attribute):
            _validate_attribute(child)
        if not isinstance(child, (*_ALLOWED_EXPR_NODES, *_ALLOWED_BINOPS, *_ALLOWED_UNARYOPS)):
            raise ValueError(f"Unsupported expression: {type(child).__name__}.")


def _validate_call(node: ast.Call, local_env: dict[str, Any]) -> None:
    if node.keywords:
        raise ValueError("Keyword arguments are not supported in the safe fallback.")

    if isinstance(node.func, ast.Name):
        if node.func.id not in _SAFE_NAMES and node.func.id not in local_env:
            raise ValueError(f"Calling {node.func.id!r} is not allowed.")
        return

    if isinstance(node.func, ast.Attribute):
        _validate_attribute(node.func)
        return

    raise ValueError("Only direct function calls are supported.")


def _validate_attribute(node: ast.Attribute) -> None:
    if (
        not isinstance(node.value, ast.Name)
        or node.value.id != "math"
        or node.attr.startswith("_")
        or node.attr not in _MATH_NAMES
    ):
        raise ValueError("Only math.<function> access is allowed.")


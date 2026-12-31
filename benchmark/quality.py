#!/usr/bin/env python3
"""Shows the shape of the code after each step of the last benchmark. It reads the saved code, so it works during a run."""

import ast
import tokenize
from pathlib import Path

import run

BRANCHES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.comprehension, ast.match_case)
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
COMPLEX = 10
COLUMNS = ("product lines", "largest file", "functions", f"over {COMPLEX}", "erosion", "test lines", "comments", "files changed")


def main() -> None:
    last = max((run.HERE / "results").glob("*/*/plan.json"), key=lambda path: path.stat().st_mtime).parent
    print(f"{last.parent.name}, started {last.name}\n")
    print("| Side | Step | " + " | ".join(COLUMNS) + " |")
    print("|---" * (len(COLUMNS) + 2) + "|")
    for side in sorted(path for path in last.iterdir() if path.is_dir()):
        before: dict[str, str] = {}
        for step in sorted(side.glob("*/checkpoint_*/snapshot")):
            code = read(step)
            print(f"| {side.name} | {step.parent.name[-1]} | " + " | ".join(map(str, measure(code, before))) + " |")
            before = code


def read(folder: Path) -> dict[str, str]:
    files = [path for path in folder.rglob("*.py") if not any(part.startswith(".") for part in path.relative_to(folder).parts)]
    return {str(path.relative_to(folder)): path.read_text() for path in files}


def measure(code: dict[str, str], before: dict[str, str]) -> list:
    tests = {name: text for name, text in code.items() if is_test(name)}
    product = {name: text for name, text in code.items() if name not in tests}
    sizes = {name: text.count("\n") for name, text in product.items()}
    largest = max(sizes, key=sizes.get, default="")
    found = [(complexity(node), node.end_lineno - node.lineno + 1) for text in product.values() for node in functions(text)]
    # As SlopCodeBench defines it: complexity times the root of the length, and the share of it in complex functions.
    mass = [(score, score * length**0.5) for score, length in found]
    eroded = sum(weight for score, weight in mass if score > COMPLEX) / (sum(weight for _, weight in mass) or 1)
    old = {name for name, text in before.items() if not is_test(name) and product.get(name) != text}
    return [
        sum(sizes.values()),
        f"{Path(largest).name} {sizes.get(largest, 0)}",
        len(found),
        sum(score > COMPLEX for score, _ in found),
        f"{eroded:.2f}",
        sum(text.count("\n") for text in tests.values()),
        sum(map(comments, product.values())),
        f"{len(old)} old, {len(product.keys() - before.keys())} new" if before else "",
    ]


def is_test(name: str) -> bool:
    return any(part.startswith(("test", "conftest")) for part in Path(name).parts)


def functions(text: str) -> list:
    return [node for node in ast.walk(ast.parse(text)) if isinstance(node, FUNCTIONS)]


def complexity(function: ast.AST) -> int:
    nodes = list(ast.walk(function))
    return 1 + sum(isinstance(node, BRANCHES) for node in nodes) + sum(len(node.values) - 1 for node in nodes if isinstance(node, ast.BoolOp))


def comments(text: str) -> int:
    lines = iter(text.splitlines(keepends=True))
    return sum(token.type == tokenize.COMMENT for token in tokenize.generate_tokens(lambda: next(lines, "")))


if __name__ == "__main__":
    main()

"""Check notebook format, Python syntax and TOC references, not assignment completion."""

import ast
from pathlib import Path

import nbformat
import yaml

ROOT = Path(__file__).resolve().parents[1]


def check_toc(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in {"file", "root"}:
                path = ROOT / "book" / value
                if not any(path.with_suffix(suffix).is_file() for suffix in (".md", ".ipynb")):
                    raise FileNotFoundError(f"TOC entry does not exist: {value}")
            else:
                check_toc(value)
    elif isinstance(node, list):
        for item in node:
            check_toc(item)


def main():
    notebooks = sorted((ROOT / "book" / "notebooks").glob("*.ipynb"))
    if not notebooks:
        raise RuntimeError("No notebooks found")
    for path in notebooks:
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        for i, cell in enumerate(notebook.cells):
            if cell.cell_type == "code":
                ast.parse(cell.source, filename=f"{path.name}:cell{i}")
        print(f"OK {path.name}: {len(notebook.cells)} cells")
    check_toc(yaml.safe_load((ROOT / "book" / "_toc.yml").read_text(encoding="utf-8")))
    print("OK TOC. TODO sections still need implementation and analysis.")


if __name__ == "__main__":
    main()

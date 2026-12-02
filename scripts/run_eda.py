"""Chạy EDA từ đầu, lưu outputs vào notebook để đọc trong IDE."""

import asyncio
import os
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main():
    # PowerShell cũ có thể dùng cp1252; stdout tiếng Việt cần UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for key, folder in (("IPYTHONDIR", ".ipython"), ("MPLCONFIGDIR", ".matplotlib")):
        cache = ROOT / "book" / "_build" / folder
        cache.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault(key, str(cache))
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    path = ROOT / "book" / "01_EDA_tabular.ipynb"
    notebook = nbformat.read(path, as_version=4)
    client = NotebookClient(
        notebook, timeout=600, kernel_name="python3", allow_errors=False,
        resources={"metadata": {"path": str(path.parent)}},
    )
    client.execute()
    nbformat.validate(notebook)
    nbformat.write(notebook, path)
    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    images = sum("image/png" in output.get("data", {}) for cell in code_cells for output in cell.outputs)
    print(f"Đã chạy {len(notebook.cells)} ô, {len(code_cells)} ô code, {images} hình; không có lỗi.")
    print(f"Notebook có outputs: {path}")


if __name__ == "__main__":
    main()

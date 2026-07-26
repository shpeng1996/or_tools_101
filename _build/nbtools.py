"""共用的 notebook 建構工具（供 _build/ 下各 build_*.py 使用）。

用 nbformat 以程式化方式產生 .ipynb，好處：
- 內容可版本控制、可重現、可自動執行驗證。
- 避免手寫 JSON 出錯。

執行 build 腳本後，.ipynb 就是給學習者的成品；_build/ 只是產生器來源。
"""

from __future__ import annotations

import nbformat as nbf
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell


KERNEL_NAME = "ortools-die"
KERNEL_DISPLAY = "Python 3.13 (ortools-die)"


def md(text: str):
    return new_markdown_cell(text.strip("\n"))


def code(src: str):
    return new_code_cell(src.strip("\n"))


def build(path: str, cells):
    nb = new_notebook()
    nb.cells = cells
    nb.metadata["kernelspec"] = {
        "name": KERNEL_NAME,
        "display_name": KERNEL_DISPLAY,
        "language": "python",
    }
    nb.metadata["language_info"] = {"name": "python"}
    with open(path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print("wrote", path)

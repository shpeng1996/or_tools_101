"""共用視覺化與輸出工具（Die Attach OR-Tools 教材）。

讓學習者專注在「建模」，把繪圖與結果輸出交給這裡的函式。
所有函式都只依賴 matplotlib / pandas，不綁定任何特定課程。

在 Notebook 中的用法：
    import sys, os
    sys.path.append(os.path.abspath(".."))   # 若 Notebook 在子資料夾
    from helpers.viz import plot_gantt, show_assignment, plot_route, print_solution_status
"""

from __future__ import annotations

from typing import Iterable, Sequence

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


# --------------------------------------------------------------------------- #
# 1) 求解狀態輸出
# --------------------------------------------------------------------------- #
def print_solution_status(solver, status, model_name: str = "",
                          has_objective: bool = True) -> None:
    """統一印出 CP-SAT 求解狀態、目標值與耗時。

    參數
    ----
    solver : ortools.sat.python.cp_model.CpSolver
        已呼叫過 solver.Solve(model) 的求解器。
    status : CpSolverStatus
        solver.Solve(model) 的回傳值。
    model_name : str
        （可選）模型名稱，方便一次跑多個模型時辨識。
    has_objective : bool
        模型是否有設定目標函數（Minimize/Maximize）。純可行性問題設為 False。
    """
    header = f"【{model_name}】" if model_name else ""
    print(f"{header}求解狀態：{solver.StatusName(status)}")

    status_name = solver.StatusName(status)
    if has_objective and status_name in ("OPTIMAL", "FEASIBLE"):
        print(f"目標值 (objective)：{solver.ObjectiveValue():.4g}")
        print(f"最佳界限 (best bound)：{solver.BestObjectiveBound():.4g}")
    print(f"求解耗時：{solver.WallTime():.3f} 秒")
    print(f"分支數 (branches)：{solver.NumBranches()}  衝突數 (conflicts)：{solver.NumConflicts()}")


# --------------------------------------------------------------------------- #
# 2) 甘特圖（排程用）
# --------------------------------------------------------------------------- #
def plot_gantt(tasks: Sequence[dict], title: str = "排程甘特圖",
               time_unit: str = "分鐘", figsize=(10, 4)):
    """畫排程甘特圖。

    參數
    ----
    tasks : list[dict]
        每個 task 為 dict，需包含：
            row   : str  —— 資源列（例如機台名 "Die Bonder 1"）
            start : int/float —— 開始時間
            dur   : int/float —— 持續時間
            label : str  —— （可選）條上顯示文字，例如工單/工序名
            group : str  —— （可選）用於上色分組（例如同一工單同色）
    回傳
    ----
    (fig, ax) —— 方便 Notebook 進一步調整。
    """
    fig, ax = plt.subplots(figsize=figsize)

    rows = list(dict.fromkeys(t["row"] for t in tasks))  # 保序去重
    row_index = {r: i for i, r in enumerate(rows)}

    groups = list(dict.fromkeys(t.get("group", t.get("label", "")) for t in tasks))
    cmap = plt.get_cmap("tab20")
    group_color = {g: cmap(i % 20) for i, g in enumerate(groups)}

    for t in tasks:
        y = row_index[t["row"]]
        g = t.get("group", t.get("label", ""))
        ax.broken_barh([(t["start"], t["dur"])], (y - 0.4, 0.8),
                       facecolors=group_color[g], edgecolors="black", linewidth=0.6)
        if t.get("label"):
            ax.text(t["start"] + t["dur"] / 2, y, str(t["label"]),
                    ha="center", va="center", fontsize=8, color="black")

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(rows)
    ax.set_xlabel(f"時間（{time_unit}）")
    ax.set_title(title)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.invert_yaxis()

    if len(groups) > 1:
        handles = [mpatches.Patch(color=group_color[g], label=str(g)) for g in groups]
        ax.legend(handles=handles, bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)

    fig.tight_layout()
    return fig, ax


# --------------------------------------------------------------------------- #
# 3) 指派結果表格
# --------------------------------------------------------------------------- #
def show_assignment(pairs: Iterable[tuple], row_name: str = "工單",
                    col_name: str = "機台", value_name: str | None = None):
    """把指派結果整理成 pandas 表格顯示。

    參數
    ----
    pairs : iterable of tuple
        (row, col) 或 (row, col, value)。value 可選（例如所需工時）。
    回傳
    ----
    pandas.DataFrame
    """
    import pandas as pd

    pairs = list(pairs)
    if pairs and len(pairs[0]) == 3:
        df = pd.DataFrame(pairs, columns=[row_name, col_name, value_name or "值"])
    else:
        df = pd.DataFrame(pairs, columns=[row_name, col_name])
    return df.sort_values(by=[col_name, row_name]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# 4) 路徑圖（TSP / VRP 用）
# --------------------------------------------------------------------------- #
def plot_route(coords: Sequence[tuple], routes, labels: Sequence[str] | None = None,
               title: str = "取放 / 巡檢路徑", figsize=(6, 6)):
    """畫 2D 路徑圖。

    參數
    ----
    coords : list[(x, y)]
        每個節點座標，index 對應節點編號。
    routes : list[int] 或 list[list[int]]
        單一路徑（節點編號序列），或多條路徑（VRP，多手臂/多車）。
    labels : list[str]
        （可選）節點標籤。
    回傳
    ----
    (fig, ax)
    """
    fig, ax = plt.subplots(figsize=figsize)

    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    ax.scatter(xs, ys, c="black", zorder=3)
    for i, (x, y) in enumerate(coords):
        txt = labels[i] if labels else str(i)
        ax.annotate(txt, (x, y), textcoords="offset points", xytext=(5, 5), fontsize=9)

    # 統一成 list[list]
    if routes and isinstance(routes[0], int):
        routes = [routes]

    cmap = plt.get_cmap("tab10")
    for k, route in enumerate(routes):
        color = cmap(k % 10)
        for a, b in zip(route[:-1], route[1:]):
            ax.annotate("", xy=coords[b], xytext=coords[a],
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        # 標記起點
        if route:
            ax.scatter(*coords[route[0]], s=160, facecolors="none",
                       edgecolors=color, linewidths=2, zorder=4,
                       label=f"路徑 {k + 1}")

    ax.set_title(title)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.grid(linestyle="--", alpha=0.4)
    if len(routes) > 1:
        ax.legend(fontsize=8)
    fig.tight_layout()
    return fig, ax


# --------------------------------------------------------------------------- #
# 5) 2D 打包 / 擺放圖（packing 用）
# --------------------------------------------------------------------------- #
def plot_packing(width, height, placements, title="2D 擺放結果", figsize=(6, 5)):
    """畫 2D 打包結果（載盤上的元件擺放）。

    參數
    ----
    width, height : 載盤尺寸。
    placements : list[dict]
        每個元件 dict：{name, x, y, w, h}（左下角座標 x,y 與寬高 w,h）。
    回傳
    ----
    (fig, ax)
    """
    fig, ax = plt.subplots(figsize=figsize)
    ax.add_patch(mpatches.Rectangle((0, 0), width, height,
                 fill=False, edgecolor="black", linewidth=2))
    cmap = plt.get_cmap("tab20")
    for i, p in enumerate(placements):
        ax.add_patch(mpatches.Rectangle((p["x"], p["y"]), p["w"], p["h"],
                     facecolor=cmap(i % 20), edgecolor="black", alpha=0.8))
        ax.text(p["x"] + p["w"] / 2, p["y"] + p["h"] / 2, str(p["name"]),
                ha="center", va="center", fontsize=9)
    ax.set_xlim(-0.5, width + 0.5)
    ax.set_ylim(-0.5, height + 0.5)
    ax.set_aspect("equal")
    ax.set_title(title)
    ax.grid(linestyle="--", alpha=0.3)
    fig.tight_layout()
    return fig, ax


# --------------------------------------------------------------------------- #
# 小工具：讓中文在 matplotlib 正常顯示（best-effort，找不到字型就略過）
# --------------------------------------------------------------------------- #
def use_cjk_font():
    """嘗試設定可顯示中文的字型；找不到就靜默略過（圖仍可畫，中文可能變方框）。"""
    import matplotlib
    candidates = [
        "PingFang TC", "Heiti TC", "Songti TC", "Arial Unicode MS",
        "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans CJK SC", "SimHei",
    ]
    from matplotlib import font_manager
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            matplotlib.rcParams["font.sans-serif"] = [name]
            matplotlib.rcParams["axes.unicode_minus"] = False
            return name
    return None

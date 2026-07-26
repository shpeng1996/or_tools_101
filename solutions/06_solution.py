"""第 06 課 練習題參考解答：允許 90° 旋轉的 2D 打包。

執行： .venv/bin/python solutions/06_solution.py
"""

from ortools.sat.python import cp_model

W, H = 8, 7
items = [("a", 4, 3), ("b", 3, 3), ("c", 5, 2), ("d", 2, 6),
         ("e", 3, 4), ("f", 4, 4), ("g", 2, 2)]


def solve(allow_rotation=True):
    model = cp_model.CpModel()
    x_ivs, y_ivs, placed, info = [], [], {}, {}

    for name, w, h in items:
        p = model.NewBoolVar(f"placed_{name}")
        x = model.NewIntVar(0, W, f"x_{name}")
        y = model.NewIntVar(0, H, f"y_{name}")
        xe = model.NewIntVar(0, W, f"xe_{name}")
        ye = model.NewIntVar(0, H, f"ye_{name}")

        if allow_rotation and w != h:
            rot = model.NewBoolVar(f"rot_{name}")
            wv = model.NewIntVar(min(w, h), max(w, h), f"wv_{name}")
            hv = model.NewIntVar(min(w, h), max(w, h), f"hv_{name}")
            model.Add(wv == w).OnlyEnforceIf(rot.Not())
            model.Add(hv == h).OnlyEnforceIf(rot.Not())
            model.Add(wv == h).OnlyEnforceIf(rot)      # 旋轉：寬高互換
            model.Add(hv == w).OnlyEnforceIf(rot)
        else:
            rot = None
            wv, hv = w, h

        xi = model.NewOptionalIntervalVar(x, wv, xe, p, f"xi_{name}")
        yi = model.NewOptionalIntervalVar(y, hv, ye, p, f"yi_{name}")
        x_ivs.append(xi)
        y_ivs.append(yi)
        placed[name] = p
        info[name] = (x, y, wv, hv, rot)

    model.AddNoOverlap2D(x_ivs, y_ivs)
    model.Maximize(sum(placed.values()))

    solver = cp_model.CpSolver()
    solver.Solve(model)
    count = sum(int(solver.Value(p)) for p in placed.values())
    layout = []
    for name in placed:
        if solver.Value(placed[name]) == 1:
            x, y, wv, hv, rot = info[name]
            layout.append((name, solver.Value(x), solver.Value(y),
                           int(solver.Value(wv)) if not isinstance(wv, int) else wv,
                           int(solver.Value(hv)) if not isinstance(hv, int) else hv))
    return count, layout


if __name__ == "__main__":
    c0, _ = solve(allow_rotation=False)
    c1, layout = solve(allow_rotation=True)
    print(f"不可旋轉：放進 {c0} 個")
    print(f"可旋轉  ：放進 {c1} 個")
    for name, x, y, w, h in sorted(layout):
        print(f"  {name}: 位置({x},{y}) 尺寸 {w}x{h}")

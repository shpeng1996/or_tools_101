"""第 03 課 練習題參考解答：工程師週值班表。

執行： .venv/bin/python solutions/03_solution.py
"""

from ortools.sat.python import cp_model

engineers = ["E1", "E2", "E3", "E4"]
seniors = {"E1", "E2"}
days = [f"D{d}" for d in range(7)]


def solve():
    model = cp_model.CpModel()
    y = {(e, d): model.NewBoolVar(f"y_{e}_{d}") for e in engineers for d in days}

    for d in days:
        model.Add(sum(y[e, d] for e in engineers) == 2)          # 每天恰好 2 人
        model.Add(sum(y[e, d] for e in seniors) >= 1)            # 每天至少 1 資深
    for e in engineers:
        model.Add(sum(y[e, d] for d in days) <= 5)               # 每人最多 5 天

    total = {e: model.NewIntVar(0, 7, f"tot_{e}") for e in engineers}
    for e in engineers:
        model.Add(total[e] == sum(y[e, d] for d in days))
    max_shifts = model.NewIntVar(0, 7, "max_shifts")
    model.AddMaxEquality(max_shifts, list(total.values()))
    model.Minimize(max_shifts)                                    # 公平：壓低最多者

    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    return solver, status, y, total


if __name__ == "__main__":
    solver, status, y, total = solve()
    print("狀態：", solver.StatusName(status))
    header = "      " + "  ".join(days)
    print(header)
    for e in engineers:
        row = "  ".join(" ✔" if solver.Value(y[e, d]) else " ·" for d in days)
        print(f"{e}   {row}   共 {solver.Value(total[e])} 天")
    print("最多值班天數：", int(solver.ObjectiveValue()))

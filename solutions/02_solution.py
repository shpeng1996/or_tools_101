"""第 02 課 練習題參考解答：5 張工單單機排程，最小化 makespan，含交期限制。

執行： .venv/bin/python solutions/02_solution.py
"""

from ortools.sat.python import cp_model

jobs = ["J1", "J2", "J3", "J4", "J5"]
dur = {"J1": 7, "J2": 5, "J3": 9, "J4": 4, "J5": 6}
family = {"J1": "X", "J2": "Y", "J3": "X", "J4": "Z", "J5": "Y"}


def setup_time(i, j):
    return 0 if family[i] == family[j] else 8   # 不同產品族換料 8 分鐘


def solve(deadline_J4=None):
    model = cp_model.CpModel()
    horizon = sum(dur.values()) + 8 * len(jobs)

    start, end, interval = {}, {}, {}
    for j in jobs:
        start[j] = model.NewIntVar(0, horizon, f"start_{j}")
        end[j] = model.NewIntVar(0, horizon, f"end_{j}")
        interval[j] = model.NewIntervalVar(start[j], dur[j], end[j], f"iv_{j}")

    # 順序相依換料（成對先後布林）
    n = len(jobs)
    for a in range(n):
        for b in range(a + 1, n):
            i, k = jobs[a], jobs[b]
            i_before_k = model.NewBoolVar(f"{i}_before_{k}")
            model.Add(start[k] >= end[i] + setup_time(i, k)).OnlyEnforceIf(i_before_k)
            model.Add(start[i] >= end[k] + setup_time(k, i)).OnlyEnforceIf(i_before_k.Not())

    if deadline_J4 is not None:
        model.Add(end["J4"] <= deadline_J4)     # 交期限制

    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [end[j] for j in jobs])
    model.Minimize(makespan)

    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    order = sorted(jobs, key=lambda j: solver.Value(start[j]))
    schedule = [(j, solver.Value(start[j]), solver.Value(end[j])) for j in order]
    return solver.StatusName(status), int(solver.ObjectiveValue()), schedule


if __name__ == "__main__":
    for label, dl in [("無交期限制", None), ("J4 需 20 分前完工", 20)]:
        st, mk, sched = solve(dl)
        print(f"\n=== {label} ===  狀態 {st}  makespan={mk}")
        for j, s, e in sched:
            print(f"  {j}({family[j]}族): {s:>3} → {e:>3}")

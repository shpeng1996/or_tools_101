"""第 04 課 練習題參考解答：Job-Shop，Bond 站加入順序相依換料。

執行： .venv/bin/python solutions/04_solution.py
"""

from ortools.sat.python import cp_model

stages = ["Sort", "Bond", "AOI"]
jobs = ["J1", "J2", "J3"]
dur = {
    "J1": {"Sort": 3, "Bond": 5, "AOI": 2},
    "J2": {"Sort": 2, "Bond": 4, "AOI": 3},
    "J3": {"Sort": 4, "Bond": 3, "AOI": 2},
}
family = {"J1": "X", "J2": "Y", "J3": "X"}
SETUP = 6   # 不同產品族在 Bond 站換料 6 分鐘


def solve():
    model = cp_model.CpModel()
    horizon = sum(dur[j][s] for j in jobs for s in stages) + SETUP * len(jobs)

    start, end, iv = {}, {}, {}
    for j in jobs:
        for s in stages:
            start[j, s] = model.NewIntVar(0, horizon, f"s_{j}_{s}")
            end[j, s] = model.NewIntVar(0, horizon, f"e_{j}_{s}")
            iv[j, s] = model.NewIntervalVar(start[j, s], dur[j][s], end[j, s], f"iv_{j}_{s}")

    # Sort、AOI：一般不重疊
    for s in ["Sort", "AOI"]:
        model.AddNoOverlap([iv[j, s] for j in jobs])

    # Bond：成對先後 + 順序相依換料（取代 NoOverlap）
    for a in range(len(jobs)):
        for b in range(a + 1, len(jobs)):
            i, k = jobs[a], jobs[b]
            setup = 0 if family[i] == family[k] else SETUP
            before = model.NewBoolVar(f"{i}_before_{k}")
            model.Add(start[k, "Bond"] >= end[i, "Bond"] + setup).OnlyEnforceIf(before)
            model.Add(start[i, "Bond"] >= end[k, "Bond"] + setup).OnlyEnforceIf(before.Not())

    # 工序先後
    for j in jobs:
        for c in range(len(stages) - 1):
            model.Add(start[j, stages[c + 1]] >= end[j, stages[c]])

    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [end[j, "AOI"] for j in jobs])
    model.Minimize(makespan)

    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    return solver, status, start, end


if __name__ == "__main__":
    solver, status, start, end = solve()
    print("狀態：", solver.StatusName(status), " makespan =", int(solver.ObjectiveValue()))
    for j in jobs:
        segs = "  ".join(
            f"{s}:{solver.Value(start[j, s])}-{solver.Value(end[j, s])}" for s in stages)
        print(f"{j}({family[j]}族)  {segs}")

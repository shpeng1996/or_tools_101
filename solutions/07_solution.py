"""第 07 課 Capstone 練習題參考解答：加第三台機、加換料、急單插隊。

執行： .venv/bin/python solutions/07_solution.py

重點:示範同一個整合模型的三種延伸。核心 pattern 與課堂一致
（optional interval + AddExactlyOne + 每台機 AddNoOverlap + makespan）。
"""

from ortools.sat.python import cp_model

orders = ["O1", "O2", "O3", "O4", "O5", "O6"]
dur = {"O1": 6, "O2": 4, "O3": 8, "O4": 5, "O5": 3, "O6": 7}
family = {"O1": "X", "O2": "Y", "O3": "X", "O4": "Z", "O5": "Y", "O6": "X"}


def build(machines, with_setup=False, deadline=None, setup_min=5):
    model = cp_model.CpModel()
    horizon = sum(dur.values()) + setup_min * len(orders)
    assign, start, end = {}, {}, {}
    machine_ivs = {m: [] for m in machines}
    mach_orders = {m: [] for m in machines}   # (order, presence, ls, le)

    for o in orders:
        start[o] = model.NewIntVar(0, horizon, f"s_{o}")
        end[o] = model.NewIntVar(0, horizon, f"e_{o}")
        pres = []
        for m in machines:
            a = model.NewBoolVar(f"a_{o}_{m}")
            assign[o, m] = a
            ls = model.NewIntVar(0, horizon, f"ls_{o}_{m}")
            le = model.NewIntVar(0, horizon, f"le_{o}_{m}")
            iv = model.NewOptionalIntervalVar(ls, dur[o], le, a, f"iv_{o}_{m}")
            machine_ivs[m].append(iv)
            mach_orders[m].append((o, a, ls, le))
            model.Add(start[o] == ls).OnlyEnforceIf(a)
            model.Add(end[o] == le).OnlyEnforceIf(a)
            pres.append(a)
        model.AddExactlyOne(pres)

    for m in machines:
        model.AddNoOverlap(machine_ivs[m])

    # 換料：同一台機、相鄰且不同產品族 → 若兩張都在這台且 i 在 k 前，le_i + setup <= ls_k
    if with_setup:
        for m in machines:
            lst = mach_orders[m]
            for i in range(len(lst)):
                for k in range(i + 1, len(lst)):
                    oi, ai, lsi, lei = lst[i]
                    ok, ak, lsk, lek = lst[k]
                    if family[oi] == family[ok]:
                        continue
                    both = model.NewBoolVar(f"both_{oi}_{ok}_{m}")
                    model.AddBoolAnd([ai, ak]).OnlyEnforceIf(both)
                    model.AddBoolOr([ai.Not(), ak.Not()]).OnlyEnforceIf(both.Not())
                    before = model.NewBoolVar(f"bef_{oi}_{ok}_{m}")
                    model.Add(lsk >= lei + setup_min).OnlyEnforceIf([both, before])
                    model.Add(lsi >= lek + setup_min).OnlyEnforceIf([both, before.Not()])

    if deadline:
        for o, t in deadline.items():
            model.Add(end[o] <= t)

    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [end[o] for o in orders])
    model.Minimize(makespan)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5
    status = solver.Solve(model)
    return solver, status, assign, start, end, makespan


def report(title, machines, **kw):
    solver, status, assign, start, end, mk = build(machines, **kw)
    print(f"\n=== {title} ===  狀態 {solver.StatusName(status)}", end="")
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print(f"  makespan = {int(solver.ObjectiveValue())}")
        for m in machines:
            js = sorted(((o, solver.Value(start[o]), solver.Value(end[o]))
                         for o in orders if solver.Value(assign[o, m]) == 1),
                        key=lambda z: z[1])
            print(f"  {m}: " + "  ".join(f"{o}({s}-{e})" for o, s, e in js))
    else:
        print()


if __name__ == "__main__":
    report("1) 兩台機（基準）", ["DB1", "DB2"])
    report("2) 三台機", ["DB1", "DB2", "DB3"])
    report("3) 兩台機 + 換料 5 分", ["DB1", "DB2"], with_setup=True)
    report("4) 兩台機 + 急單 O5≤10", ["DB1", "DB2"], deadline={"O5": 10})

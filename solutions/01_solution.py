"""第 01 課 練習題參考解答：加入產品 D 與 A+D>=10 限制。

執行： .venv/bin/python solutions/01_solution.py
"""

from ortools.linear_solver import pywraplp


def solve(min_AD=0):
    s = pywraplp.Solver.CreateSolver("SCIP")
    A = s.IntVar(0, s.infinity(), "A")
    B = s.IntVar(0, s.infinity(), "B")
    C = s.IntVar(0, s.infinity(), "C")
    D = s.IntVar(0, s.infinity(), "D")           # 新增變數 D

    s.Add(2 * A + 1 * B + 3 * C + 2 * D <= 40)   # 工時，含 D 的 2hr
    s.Add(4 * A + 5 * B + 2 * C + 3 * D <= 100)  # 物料，含 D 的 3 單位
    if min_AD > 0:
        s.Add(A + D >= min_AD)                    # A + D 至少 min_AD 批

    s.Maximize(30 * A + 20 * B + 25 * C + 28 * D)  # 目標含 D 的利潤 28
    s.Solve()
    return {
        "A": A.solution_value(), "B": B.solution_value(),
        "C": C.solution_value(), "D": D.solution_value(),
        "profit": s.Objective().Value(),
    }


if __name__ == "__main__":
    base = solve(0)
    withAD = solve(10)
    print("加入 D          :", base)
    print("再加 A+D>=10    :", withAD)
    print(f"A+D>=10 讓利潤變化：{withAD['profit'] - base['profit']:+.0f}")

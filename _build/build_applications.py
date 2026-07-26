"""產生應用批次 Notebook：03（指派）/ 04（排程）/ 05（路徑）。"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from nbtools import md, code, build  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


# ==========================================================================
# Lesson 03 — 指派與資源配置
# ==========================================================================
def lesson_03():
    cells = [
        md(r"""
# 第 03 課：指派與資源配置

「哪張工單交給哪台機」「哪個工程師值哪天班」都是**指派問題**。
它的骨架是一個 0/1 決策矩陣，本課帶你把它建起來，並學會兩個關鍵目標:
**最小化總成本** 與 **負載平衡（min-max）**。

## 🎯 學習目標
1. 用布林指派矩陣 `x[i, j]` 建模，`AddExactlyOne` 保證每項恰好指派一次。
2. 加入**能力限制**（某機台不能做某產品族）。
3. 比較「最小化總時間」與「最小化最忙機台（makespan）」兩種目標的差異。
4. 練習排一張**工程師週值班表**（涵蓋需求 + 公平性）。
"""),
        md(r"""
## 情境：8 張工單分派到 3 台 Die Bonder

- 每張工單有基準加工時間，每台機有**速度**（越快，實際耗時越短）。
- **DB-3 不能做產品族 Y**（能力限制，例如缺某個 bond head）。
- 每張工單只能整批在一台機上做完。
"""),
        code(r"""
import math
from ortools.sat.python import cp_model
from helpers.viz import show_assignment, use_cjk_font
use_cjk_font()

orders = ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W8"]
base = {"W1": 60, "W2": 40, "W3": 80, "W4": 50, "W5": 30, "W6": 70, "W7": 45, "W8": 55}
family = {"W1": "X", "W2": "Y", "W3": "X", "W4": "Z", "W5": "Y", "W6": "X", "W7": "Z", "W8": "Y"}

machines = ["DB1", "DB2", "DB3"]
speed = {"DB1": 1.0, "DB2": 1.2, "DB3": 0.8}     # DB2 最快、DB3 最慢
def can_do(m, o):
    return not (m == "DB3" and family[o] == "Y")  # DB3 不能做 Y 族

# 實際加工時間 time[o][m]（分鐘，取整數）
time = {o: {m: math.ceil(base[o] / speed[m]) for m in machines} for o in orders}
print("加工時間表（分鐘）：")
print("      " + "  ".join(f"{m:>4}" for m in machines))
for o in orders:
    print(f"{o}({family[o]}) " + "  ".join(f"{time[o][m]:>4}" for m in machines))
"""),
        md(r"""
## Part A — 最小化總加工時間

決策變數 `x[o, m] = 1` 代表「工單 o 交給機台 m」。
限制:每張工單**恰好一台**（`AddExactlyOne`）＋能力限制。
目標:所有被指派工作的**總時間最小**。
"""),
        code(r"""
def solve_assignment(objective="total"):
    model = cp_model.CpModel()
    x = {}
    for o in orders:
        for m in machines:
            if can_do(m, o):
                x[o, m] = model.NewBoolVar(f"x_{o}_{m}")

    # 每張工單恰好指派到一台（只在可行的機台之間選）
    for o in orders:
        model.AddExactlyOne(x[o, m] for m in machines if can_do(m, o))

    # 每台機的負載（分鐘）
    load = {}
    for m in machines:
        load[m] = model.NewIntVar(0, sum(base.values()) * 2, f"load_{m}")
        model.Add(load[m] == sum(time[o][m] * x[o, m] for o in orders if can_do(m, o)))

    if objective == "total":
        model.Minimize(sum(load[m] for m in machines))       # 最小化總時間
    else:  # balance
        makespan = model.NewIntVar(0, sum(base.values()) * 2, "makespan")
        model.AddMaxEquality(makespan, [load[m] for m in machines])
        model.Minimize(makespan)                             # 最小化最忙機台

    solver = cp_model.CpSolver()
    solver.Solve(model)
    assign = [(o, m, time[o][m]) for o in orders for m in machines
              if can_do(m, o) and solver.Value(x[o, m]) == 1]
    loads = {m: sum(t for o, mm, t in assign if mm == m) for m in machines}
    return assign, loads

assignA, loadsA = solve_assignment("total")
print("各機台負載（分鐘）：", loadsA, " → 最忙：", max(loadsA.values()))
show_assignment(assignA, "工單", "機台", "耗時(分)")
"""),
        md(r"""
你會看到工作幾乎全被塞給**最快的 DB2**（數學上總時間確實最省），
但 **DB1/DB3 很閒、DB2 變成瓶頸** —— 產線實際完工時間由最忙那台決定。
這就是為什麼「總時間最小」常常不是我們真正要的。
"""),
        md("## Part B — 改成負載平衡（最小化最忙機台）"),
        code(r"""
assignB, loadsB = solve_assignment("balance")
print("Part A 負載：", loadsA, " 最忙：", max(loadsA.values()))
print("Part B 負載：", loadsB, " 最忙：", max(loadsB.values()))
show_assignment(assignB, "工單", "機台", "耗時(分)")
"""),
        md(r"""
> 只是把目標從 `sum(load)` 換成 `max(load)`，指派結果就從「集中」變成「平均」。
> `AddMaxEquality(makespan, loads)` 是表達 **min-max** 的標準寫法 —— 你在排程、
> 派工、負載平衡裡會一直用到它。**目標函數選得對，比模型寫得複雜更重要。**
"""),
        md(r"""
## ✏️ 練習題：工程師週值班表

4 位工程師 `E1..E4`，一週 7 天 `D0..D6`。規則:
1. **每天需恰好 2 人**值班。
2. 每位工程師一週**最多值 5 天**（要休息）。
3. **每天至少 1 位資深**（資深 = E1 或 E2）。
4. 公平:**最小化「值班最多者」的天數**（讓大家盡量平均）。

用布林 `y[e, d]` 建模。骨架見下格，完整解答見 `solutions/03_solution.py`。
"""),
        code(r"""
from ortools.sat.python import cp_model

engineers = ["E1", "E2", "E3", "E4"]
seniors = {"E1", "E2"}
days = [f"D{d}" for d in range(7)]

model = cp_model.CpModel()
y = {(e, d): model.NewBoolVar(f"y_{e}_{d}") for e in engineers for d in days}

# TODO 1: 每天恰好 2 人  ->  for d: model.Add(sum(y[e,d] for e in engineers) == 2)
# TODO 2: 每人最多 5 天  ->  for e: model.Add(sum(y[e,d] for d in days) <= 5)
# TODO 3: 每天至少 1 位資深 -> for d: model.Add(sum(y[e,d] for e in seniors) >= 1)
# TODO 4: 公平 -> 建 max_shifts 變數，AddMaxEquality 後 Minimize

# solver = cp_model.CpSolver(); solver.Solve(model)
# 印出值班表
"""),
        md(r"""
<details>
<summary>👉 參考解答重點</summary>

四條限制各對應一行 `model.Add(...)`（見 TODO 註解）。公平性:
```python
total = {e: model.NewIntVar(0, 7, f"tot_{e}") for e in engineers}
for e in engineers:
    model.Add(total[e] == sum(y[e, d] for d in days))
max_shifts = model.NewIntVar(0, 7, "max_shifts")
model.AddMaxEquality(max_shifts, list(total.values()))
model.Minimize(max_shifts)
```
7 天 × 2 人 = 14 個班，4 人平均 3.5 → 最佳解的最大值會是 4。完整版:`solutions/03_solution.py`。
</details>
"""),
        md(r"""
## 本課小結
- 指派 = 0/1 矩陣 `x[i,j]` + `AddExactlyOne` + 能力/產能限制。
- **`AddMaxEquality` 表達 min-max**，是負載平衡與公平排班的關鍵。
- 換目標函數常比加限制更能改變結果的「氣質」。

## 下一課
**第 04 課:生產排程（Job-Shop）** —— 把「指派」升級成「帶時間軸的多工序排程」:
Sort → Bond → AOI，多機台、畫甘特圖。
"""),
    ]
    build(os.path.join(ROOT, "03_assignment_and_allocation.ipynb"), cells)


# ==========================================================================
# Lesson 04 — 生產排程 Job-Shop / Flexible Job-Shop
# ==========================================================================
def lesson_04():
    cells = [
        md(r"""
# 第 04 課：生產排程 —— Job-Shop 與 Flexible Job-Shop

Die Attach 產線是典型的多工序流程:**Sort → Bond → AOI**。
每張工單依序經過各站，每站有自己的機台與工時，站內一次只能做一張。
本課把它建成 job-shop 模型，求最短完工時間並畫甘特圖。

## 🎯 學習目標
1. 用**區間變數 + `AddNoOverlap`（每台機）+ 工序先後**建 job-shop 模型。
2. 求最小 makespan 並用 `plot_gantt` 視覺化。
3. 進階:**Flexible job-shop** —— 某工序可在多台機擇一（用 optional interval）。
"""),
        md(r"""
## 情境資料

3 張工單，各自依序經過 Sort、Bond、AOI 三站，工時（分）如下:

| 工單 | Sort | Bond | AOI |
|------|------|------|-----|
| J1 | 3 | 5 | 2 |
| J2 | 2 | 4 | 3 |
| J3 | 4 | 3 | 2 |

同一站（機台）一次只能處理一張;同一工單必須做完前一站才能進下一站。
"""),
        code(r"""
from ortools.sat.python import cp_model
from helpers.viz import plot_gantt, print_solution_status, use_cjk_font
use_cjk_font()

stages = ["Sort", "Bond", "AOI"]     # 固定順序
jobs = ["J1", "J2", "J3"]
dur = {
    "J1": {"Sort": 3, "Bond": 5, "AOI": 2},
    "J2": {"Sort": 2, "Bond": 4, "AOI": 3},
    "J3": {"Sort": 4, "Bond": 3, "AOI": 2},
}
horizon = sum(dur[j][s] for j in jobs for s in stages)   # 安全上界
print("horizon =", horizon)
"""),
        md("## Part A — 標準 Job-Shop 求最小 makespan"),
        code(r"""
model = cp_model.CpModel()
start, end, iv = {}, {}, {}
for j in jobs:
    for s in stages:
        start[j, s] = model.NewIntVar(0, horizon, f"s_{j}_{s}")
        end[j, s] = model.NewIntVar(0, horizon, f"e_{j}_{s}")
        iv[j, s] = model.NewIntervalVar(start[j, s], dur[j][s], end[j, s], f"iv_{j}_{s}")

# (1) 每台機（每個 stage）內部不重疊
for s in stages:
    model.AddNoOverlap([iv[j, s] for j in jobs])

# (2) 工序先後:同一工單，前一站做完才能進下一站
for j in jobs:
    for k in range(len(stages) - 1):
        model.Add(start[j, stages[k + 1]] >= end[j, stages[k]])

# (3) 目標:最小化 makespan
makespan = model.NewIntVar(0, horizon, "makespan")
model.AddMaxEquality(makespan, [end[j, "AOI"] for j in jobs])
model.Minimize(makespan)

solver = cp_model.CpSolver()
status = solver.Solve(model)
print_solution_status(solver, status, "Job-Shop")
"""),
        md("### 畫甘特圖（每列一台機，顏色代表工單）"),
        code(r"""
tasks = [
    {"row": s, "start": solver.Value(start[j, s]), "dur": dur[j][s],
     "label": j, "group": j}
    for j in jobs for s in stages
]
fig, ax = plot_gantt(tasks, title="Job-Shop 排程（列=站別，色=工單）", time_unit="分鐘")
"""),
        md(r"""
觀察甘特圖:同一工單的三個色塊一定是「Sort→Bond→AOI」由左至右（工序先後），
而同一列（同一台機）的色塊絕不重疊（`AddNoOverlap`）。**Bond 站通常是瓶頸**
（工時最長），makespan 多半卡在它 —— 這就引出 Part B。
"""),
        md(r"""
## Part B — Flexible Job-Shop：加開第二台 Bonder

Bond 是瓶頸，我們加一台 **Bond2**。現在每張工單的 Bond 工序可在 **Bond1 或 Bond2
擇一**。作法:對 Bond 工序,為每台候選機各建一個 **optional interval**（帶 presence
布林）,並用 `AddExactlyOne` 規定恰好選一台。
"""),
        code(r"""
model = cp_model.CpModel()
bond_machines = ["Bond1", "Bond2"]
machine_ivs = {m: [] for m in ["Sort", "Bond1", "Bond2", "AOI"]}

start, end = {}, {}
pres_var = {}      # (job, machine) -> presence 布林，之後用來讀「這張用了哪台 Bonder」
for j in jobs:
    for s in stages:
        start[j, s] = model.NewIntVar(0, horizon, f"s_{j}_{s}")
        end[j, s] = model.NewIntVar(0, horizon, f"e_{j}_{s}")

    # Sort / AOI:單一機台，直接建 interval
    for s in ["Sort", "AOI"]:
        machine_ivs[s].append(
            model.NewIntervalVar(start[j, s], dur[j][s], end[j, s], f"iv_{j}_{s}"))

    # Bond:可選 Bond1 或 Bond2
    presences = []
    for m in bond_machines:
        pres = model.NewBoolVar(f"use_{j}_{m}")
        pres_var[j, m] = pres
        ls = model.NewIntVar(0, horizon, f"ls_{j}_{m}")
        le = model.NewIntVar(0, horizon, f"le_{j}_{m}")
        opt = model.NewOptionalIntervalVar(ls, dur[j]["Bond"], le, pres, f"opt_{j}_{m}")
        machine_ivs[m].append(opt)
        # 選到這台時，主工序的 start/end 就等於這台上的 start/end
        model.Add(start[j, "Bond"] == ls).OnlyEnforceIf(pres)
        model.Add(end[j, "Bond"] == le).OnlyEnforceIf(pres)
        presences.append(pres)
    model.AddExactlyOne(presences)          # 恰好用一台 Bonder

# 每台機不重疊
for m, ivs in machine_ivs.items():
    model.AddNoOverlap(ivs)
# 工序先後
for j in jobs:
    for k in range(len(stages) - 1):
        model.Add(start[j, stages[k + 1]] >= end[j, stages[k]])

makespan = model.NewIntVar(0, horizon, "makespan")
model.AddMaxEquality(makespan, [end[j, "AOI"] for j in jobs])
model.Minimize(makespan)

solver = cp_model.CpSolver()
status = solver.Solve(model)
print_solution_status(solver, status, "Flexible Job-Shop")

# 讀出每張工單的 Bond 用了哪台（presence 為 1 的那台）
def bond_machine(j):
    return "Bond1" if solver.Value(pres_var[j, "Bond1"]) == 1 else "Bond2"

for j in jobs:
    print(f"{j} 的 Bond 使用：{bond_machine(j)}")
"""),
        md("### 畫圖：Bond 分流到兩台後，makespan 應該下降"),
        code(r"""
# 蒐集實際使用的機台來畫圖（Bond 落在 bond_machine(j) 傳回的那台）
tasks = []
for j in jobs:
    tasks.append({"row": "Sort", "start": solver.Value(start[j, "Sort"]),
                  "dur": dur[j]["Sort"], "label": j, "group": j})
    tasks.append({"row": bond_machine(j), "start": solver.Value(start[j, "Bond"]),
                  "dur": dur[j]["Bond"], "label": j, "group": j})
    tasks.append({"row": "AOI", "start": solver.Value(start[j, "AOI"]),
                  "dur": dur[j]["AOI"], "label": j, "group": j})

fig, ax = plot_gantt(tasks, title="Flexible Job-Shop（Bond 分流兩台）", time_unit="分鐘")
print("makespan =", int(solver.ObjectiveValue()), "（比 Part A 應更小或相等）")
"""),
        md(r"""
> **Flexible job-shop 的核心 pattern**:一道可選機的工序 = 多個 optional interval +
> `AddExactlyOne(presences)` + 用 `OnlyEnforceIf` 把主時間綁到被選中的那台。
> 這個 pattern 之後排「工單可上多台 Die Bonder」時會反覆用到。
"""),
        md(r"""
## ✏️ 練習題

在 Part A（單機版）基礎上，替 **Bond 站加入順序相依換料**:
相鄰兩張工單若**產品族不同**，中間要 +6 分鐘換料。

給定 `family = {"J1":"X","J2":"Y","J3":"X"}`。
提示:把第 02 課的「成對先後布林 + `OnlyEnforceIf` + setup」套到 Bond 站的三個區間上，
其他站不變。完整解答見 `solutions/04_solution.py`。
"""),
        md(r"""
<details>
<summary>👉 參考解答重點</summary>

- Sort、AOI 站維持 `AddNoOverlap`。
- Bond 站**改用成對 disjunction**(而非 NoOverlap)以塞入換料:
```python
bj = jobs
for a in range(len(bj)):
    for b in range(a+1, len(bj)):
        i, k = bj[a], bj[b]
        setup = 0 if family[i] == family[k] else 6
        before = model.NewBoolVar(f"{i}_b_{k}")
        model.Add(start[k,"Bond"] >= end[i,"Bond"] + setup).OnlyEnforceIf(before)
        model.Add(start[i,"Bond"] >= end[k,"Bond"] + setup).OnlyEnforceIf(before.Not())
```
其餘（工序先後、makespan）不變。完整版:`solutions/04_solution.py`。
</details>
"""),
        md(r"""
## 本課小結
- Job-shop = **每台機 `AddNoOverlap` + 工序先後 precedence + makespan 目標**。
- Flexible = 用 **optional interval + `AddExactlyOne`** 讓工序選機台。
- 甘特圖是你跟產線溝通排程結果最直接的工具。

## 下一課
**第 05 課:路徑最佳化** —— EFEM 手臂取放順序、AOI 巡檢路線，用 Routing 解 TSP/VRP。
"""),
    ]
    build(os.path.join(ROOT, "04_scheduling_jobshop.ipynb"), cells)


# ==========================================================================
# Lesson 05 — 路徑與佈局 TSP / VRP
# ==========================================================================
def lesson_05():
    cells = [
        md(r"""
# 第 05 課：路徑與佈局 —— TSP / VRP

EFEM 機械手臂要到多個座標取放晶圓、AOI 要巡檢多個檢測點。
**拜訪順序**決定了總移動距離與節拍。這是經典的 **TSP（單一路徑）**
與 **VRP（多手臂/多路徑）** 問題，OR-Tools 有專門的 Routing 引擎。

## 🎯 學習目標
1. 用 Routing 建 **TSP**:給座標，求最短巡迴路徑。
2. 讀出路徑並用 `plot_route` 畫出來。
3. 進階:**VRP** —— 兩支手臂分工，各有取放數量上限。
"""),
        md(r"""
## Routing 引擎的心智模型

和 CP-SAT 不同,Routing 用「**節點 (node) + 車輛 (vehicle) + depot（起訖點）**」的語言:
- **節點**:要拜訪的位置（取放點 / 檢測點）。
- **車輛**:EFEM 手臂 / 巡檢頭。TSP 就是 1 台車。
- **depot**:出發並返回的原點（例如手臂 home 位置）。
- **弧成本 (arc cost)**:節點間的距離或移動時間。

> Routing 距離必須是**整數**,所以我們把座標距離 ×10 再取整（保留一位小數的精度）。
"""),
        code(r"""
import math
from ortools.constraint_solver import pywrapcp, routing_enums_pb2
from helpers.viz import plot_route, use_cjk_font
use_cjk_font()

# 取放點座標（index 0 當作手臂 home / depot）
coords = [(0, 0), (2, 3), (5, 2), (6, 6), (1, 5), (4, 4), (3, 1), (6, 1)]
labels = ["home", "P1", "P2", "P3", "P4", "P5", "P6", "P7"]
n = len(coords)

def dist(a, b):
    # 歐氏距離 ×10 取整（Routing 需要整數成本）
    return int(round(math.hypot(coords[a][0] - coords[b][0],
                                coords[a][1] - coords[b][1]) * 10))
print("節點數：", n)
"""),
        md("## Part A — TSP：一支手臂的最短巡迴"),
        code(r"""
manager = pywrapcp.RoutingIndexManager(n, 1, 0)   # n 節點, 1 車, depot=0
routing = pywrapcp.RoutingModel(manager)

def transit(from_index, to_index):
    return dist(manager.IndexToNode(from_index), manager.IndexToNode(to_index))

transit_idx = routing.RegisterTransitCallback(transit)
routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

params = pywrapcp.DefaultRoutingSearchParameters()
params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
params.time_limit.FromSeconds(2)

solution = routing.SolveWithParameters(params)

def extract_route(vehicle=0):
    index = routing.Start(vehicle)
    route = []
    while not routing.IsEnd(index):
        route.append(manager.IndexToNode(index))
        index = solution.Value(routing.NextVar(index))
    route.append(manager.IndexToNode(index))
    return route

route = extract_route(0)
print("拜訪順序：", " → ".join(labels[i] for i in route))
print("總距離：", solution.ObjectiveValue() / 10, "（單位長度）")
"""),
        code(r"""
plot_route(coords, route, labels=labels, title="EFEM 手臂取放路徑（TSP）")
"""),
        md(r"""
> `PATH_CHEAPEST_ARC` 先貪婪建一條初始路徑,再由 `GUIDED_LOCAL_SEARCH` 反覆改良。
> TSP 是 NP-hard,Routing 用的是**元啟發式**（不保證絕對最佳,但實務上很接近且很快）——
> 這點和 CP-SAT 的「可證明最佳」不同,節點多時這種取捨很值得。
"""),
        md(r"""
## Part B — VRP：兩支手臂分工

現在有**兩支手臂**（2 台車），都從 home 出發、最後回到 home，一起把 7 個點取放完。
再加**容量限制**:每支手臂最多負責 4 個點（避免一支做太多）。目標:讓**較長那條路徑最短**
（min-max，平衡兩支手臂的工作量）。
"""),
        code(r"""
num_vehicles = 2
manager = pywrapcp.RoutingIndexManager(n, num_vehicles, 0)
routing = pywrapcp.RoutingModel(manager)

transit_idx = routing.RegisterTransitCallback(transit)
routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

# 容量:每個非 depot 節點需求 1,每支手臂上限 4
def demand(from_index):
    node = manager.IndexToNode(from_index)
    return 0 if node == 0 else 1

demand_idx = routing.RegisterUnaryTransitCallback(demand)
routing.AddDimensionWithVehicleCapacity(
    demand_idx, 0, [4, 4], True, "Count")     # 兩支手臂容量各 4

# 平衡兩支手臂:縮小單一路徑的最大長度
routing.AddDimension(transit_idx, 0, 10_000, True, "Distance")
dist_dim = routing.GetDimensionOrDie("Distance")
dist_dim.SetGlobalSpanCostCoefficient(100)    # 懲罰「最長 - 最短」路徑差 → 促成平衡

params = pywrapcp.DefaultRoutingSearchParameters()
params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
params.time_limit.FromSeconds(3)
solution = routing.SolveWithParameters(params)

routes = [extract_route(v) for v in range(num_vehicles)]
for v, r in enumerate(routes):
    print(f"手臂 {v + 1}：", " → ".join(labels[i] for i in r))
"""),
        code(r"""
plot_route(coords, routes, labels=labels, title="兩支 EFEM 手臂分工（VRP）")
"""),
        md(r"""
> `SetGlobalSpanCostCoefficient` 會懲罰「最長路徑與最短路徑的差距」,是 Routing 裡
> 做**負載平衡**的標準手段（對應第 03/04 課 CP-SAT 的 min-max，只是換了引擎的說法）。
> `AddDimensionWithVehicleCapacity` 則是表達「每支手臂最多幾個點 / 多少載重」。
"""),
        md(r"""
## ✏️ 練習題：AOI 巡檢路線

AOI 巡檢頭要巡 9 個檢測點（座標自訂或用下方），從 home（index 0）出發並返回。
**任務**
1. 建 TSP 求最短巡檢路線，印出順序與總距離、畫圖。
2. 進階:假設**P5 是必檢重點,且必須第一個檢**（提示:對第一段弧或用
   `routing.NextVar(routing.Start(0))` 固定下一站）。

骨架:把 Part A 的 `coords/labels` 換成 9 點即可。完整解答見 `solutions/05_solution.py`。
"""),
        code(r"""
coords_ex = [(0, 0), (1, 4), (4, 5), (7, 4), (8, 1), (5, 0), (3, 2), (6, 6), (2, 6)]
labels_ex = ["home", "A", "B", "C", "D", "E", "F", "G", "H"]
# TODO: 仿 Part A 建 RoutingIndexManager / RoutingModel / transit callback，求解並畫圖
"""),
        md(r"""
<details>
<summary>👉 參考解答重點</summary>

Part 1 與本課 Part A 幾乎一字不差,只換資料。Part 2「P5 必須第一個檢」:
```python
# 讓 depot 的下一站固定是節點 5
routing.solver().Add(routing.NextVar(routing.Start(0)) == manager.NodeToIndex(5))
```
完整版:`solutions/05_solution.py`。
</details>
"""),
        md(r"""
## 本課小結
- Routing 用 **節點 / 車輛 / depot / 弧成本** 描述路徑問題。
- **TSP = 1 車**;**VRP = 多車 + 容量 + 平衡（GlobalSpanCost）**。
- Routing 是**元啟發式**（快、接近最佳但不保證證明最佳），與 CP-SAT 取捨不同。

## 下一課
**第 06 課:產品開發最佳化** —— die 擺放 / 載盤 2D 打包（`AddNoOverlap2D`）與
bonding 參數組合搜尋。
"""),
    ]
    build(os.path.join(ROOT, "05_routing_and_layout.ipynb"), cells)


if __name__ == "__main__":
    lesson_03()
    lesson_04()
    lesson_05()

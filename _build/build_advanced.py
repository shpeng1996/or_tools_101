"""產生進階批次 Notebook：06（產品開發最佳化）/ 07（綜合實戰 Capstone）。"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from nbtools import md, code, build  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


# ==========================================================================
# Lesson 06 — 產品開發最佳化：擺放 / 打包 / 參數選擇
# ==========================================================================
def lesson_06():
    cells = [
        md(r"""
# 第 06 課：產品開發最佳化 —— 擺放、打包與參數選擇

產品開發階段也充滿最佳化:載盤上要塞下多少元件？bonding 的參數配方怎麼選才能
在符合規格下把節拍做到最短？本課用兩個代表性問題帶你把 CP-SAT 用在**設計決策**上。

## 🎯 學習目標
1. 用 **`AddNoOverlap2D`** 解 2D 擺放/打包:在固定載盤上塞入最多元件。
2. 讀出擺放座標並視覺化。
3. 用**離散選擇 + 邏輯限制**解 bonding 參數配方選擇（設計空間搜尋）。
"""),
        md(r"""
## Part A — 載盤 2D 打包

一塊 **8 × 7** 的載盤，要放下面這些矩形元件（不可重疊、不可超出邊界，先不考慮旋轉）。
元件面積總和會超過載盤，所以**放不下全部** —— 目標是**放進最多個**。
"""),
        code(r"""
from ortools.sat.python import cp_model
from helpers.viz import plot_packing, use_cjk_font
use_cjk_font()

W, H = 8, 7
# (名稱, 寬, 高)
items = [("a", 4, 3), ("b", 3, 3), ("c", 5, 2), ("d", 2, 6),
         ("e", 3, 4), ("f", 4, 4), ("g", 2, 2)]
total_area = sum(w * h for _, w, h in items)
print(f"載盤面積 {W*H}，元件總面積 {total_area} → 放不下全部，要挑")
"""),
        code(r"""
model = cp_model.CpModel()
x_ivs, y_ivs, placed, X, Y = [], [], {}, {}, {}

for name, w, h in items:
    p = model.NewBoolVar(f"placed_{name}")          # 是否放上載盤
    x = model.NewIntVar(0, W, f"x_{name}")          # 左下角 x
    y = model.NewIntVar(0, H, f"y_{name}")          # 左下角 y
    xe = model.NewIntVar(0, W, f"xe_{name}")
    ye = model.NewIntVar(0, H, f"ye_{name}")
    # optional interval:只有放上去 (p=1) 時才佔位、才需符合邊界與不重疊
    xi = model.NewOptionalIntervalVar(x, w, xe, p, f"xi_{name}")
    yi = model.NewOptionalIntervalVar(y, h, ye, p, f"yi_{name}")
    x_ivs.append(xi)
    y_ivs.append(yi)
    placed[name], X[name], Y[name] = p, x, y

# 任兩個放上去的元件在 2D 上不重疊
model.AddNoOverlap2D(x_ivs, y_ivs)
# 目標:放進最多個
model.Maximize(sum(placed.values()))

solver = cp_model.CpSolver()
solver.Solve(model)

placements = []
for name, w, h in items:
    if solver.Value(placed[name]) == 1:
        placements.append({"name": name, "x": solver.Value(X[name]),
                           "y": solver.Value(Y[name]), "w": w, "h": h})
print(f"放進 {len(placements)} / {len(items)} 個元件")
plot_packing(W, H, placements, title=f"載盤 {W}x{H} 打包（放進 {len(placements)} 個）")
"""),
        md(r"""
> **關鍵**:用 optional interval 的 presence 布林 `p` 代表「是否擺上去」,`AddNoOverlap2D`
> 只約束真正擺上去的元件。把 `Maximize(sum(placed))` 換成別的,就能解不同問題:
> 例如給每個元件價值、`Maximize(sum(value*placed))` 就是 **2D 背包**;
> 或改成「全部都要放、最小化載盤高度」就是 **strip packing**。
"""),
        md(r"""
## Part B — bonding 參數配方選擇

Bonding 有三類參數,每類要從離散等級中**選一個**:

| 參數 | 等級（品質分, 節拍成本） |
|------|------|
| Force | L(2,1) · M(3,2) · H(5,3) |
| Temp  | low(1,1) · mid(3,2) · high(4,3) |
| Time  | short(1,1) · long(3,3) |

規格要求:**總品質分 ≥ 8**。工程限制:**選 high temp 就必須配 long time**（附著力需求）。
目標:在滿足規格下,**最小化總節拍成本**。
"""),
        code(r"""
model = cp_model.CpModel()

params = {
    "Force": {"L": (2, 1), "M": (3, 2), "H": (5, 3)},
    "Temp":  {"low": (1, 1), "mid": (3, 2), "high": (4, 3)},
    "Time":  {"short": (1, 1), "long": (3, 3)},
}

pick = {}   # (參數, 等級) -> 布林
for cat, levels in params.items():
    for lvl in levels:
        pick[cat, lvl] = model.NewBoolVar(f"{cat}_{lvl}")
    model.AddExactlyOne(pick[cat, lvl] for lvl in levels)   # 每類恰選一個等級

quality = sum(q * pick[cat, lvl]
              for cat, levels in params.items() for lvl, (q, c) in levels.items())
cycle = sum(c * pick[cat, lvl]
            for cat, levels in params.items() for lvl, (q, c) in levels.items())

model.Add(quality >= 8)                                      # 規格：品質達標
# 邏輯限制：high temp ⟹ long time
model.AddImplication(pick["Temp", "high"], pick["Time", "long"])

model.Minimize(cycle)                                        # 目標：節拍成本最小

solver = cp_model.CpSolver()
status = solver.Solve(model)
chosen = {cat: lvl for (cat, lvl) in pick if solver.Value(pick[cat, lvl]) == 1}
print("狀態：", solver.StatusName(status))
print("最佳配方：", chosen)
print("總品質分：", int(sum(params[c][l][0] for c, l in chosen.items())),
      " 總節拍成本：", int(solver.ObjectiveValue()))
"""),
        md(r"""
> 這就是**設計空間搜尋**的縮影:每個參數是一個 `AddExactlyOne` 的選擇,規格是限制,
> 目標是你要優化的 KPI。`AddImplication` 表達了「若…則…」的工程耦合規則。
> 參數等級越多、規則越複雜,人工試誤越難,CP-SAT 越能發揮 —— 而且它會給你
> **可證明最佳**的配方,不是「試到還可以就停」。
"""),
        md(r"""
## ✏️ 練習題：允許 90° 旋轉的打包

回到 Part A。現在元件**可以旋轉 90°**（寬高互換）。這通常能多塞幾個。

提示:為每個元件加一個布林 `rot`，讓實際佔位寬 = `w`（rot=0）或 `h`（rot=1）。
CP-SAT 的區間 size 需要是變數,可用:
```python
wv = model.NewIntVar(min(w, h), max(w, h), f"wv_{name}")
model.Add(wv == w).OnlyEnforceIf(rot.Not())
model.Add(wv == h).OnlyEnforceIf(rot)
# 高同理（互換），再用 NewOptionalIntervalVar(x, wv, xe, p, ...)
```
完整解答見 `solutions/06_solution.py`。
"""),
        md(r"""
<details>
<summary>👉 參考解答重點</summary>

- 每個元件多兩個變數:`rot`（是否旋轉）、`wv/hv`（實際寬高，用 `OnlyEnforceIf` 綁定）。
- 區間改用變數尺寸:`NewOptionalIntervalVar(x, wv, xe, p, ...)`（size 可以是 IntVar）。
- 目標不變（`Maximize(sum(placed))`）。允許旋轉後通常能多放 1~2 個。
- 完整版:`solutions/06_solution.py`。
</details>
"""),
        md(r"""
## 本課小結
- **`AddNoOverlap2D` + optional interval** 是幾何擺放/打包的主力,presence 布林
  讓「要不要放」也變成決策。
- 參數配方 = **每類 `AddExactlyOne` + 規格限制 + `AddImplication` + KPI 目標**。
- 區間 size 可用**變數**,於是「旋轉、可變工時」都能建模。

## 下一課
**第 07 課:綜合實戰** —— 把指派、排程、路徑串成「一日產線管理」,並學會用
assumptions 除錯「為什麼今天排不出來」。
"""),
    ]
    build(os.path.join(ROOT, "06_design_optimization_packing.ipynb"), cells)


# ==========================================================================
# Lesson 07 — Capstone：一日產線管理
# ==========================================================================
def lesson_07():
    cells = [
        md(r"""
# 第 07 課（Capstone）：一日產線管理

早上你收到一批工單,要在兩台 Die Bonder 上做完,再規劃 AOI 巡檢路線。
本課把前面所有技巧串起來,並示範一個**真實會遇到的難題:當老闆插急單,
排程變成無解時,怎麼用工具快速找出「卡在哪條限制」。**

## 🎯 學習目標
1. 用**單一整合模型**同時決定「工單指派 + 每台機的排程」（指派 × 排程一起解）。
2. 產出可執行的當日甘特圖,再接一段 AOI 巡檢 TSP。
3. 用 **assumptions / unsat core** 診斷 `INFEASIBLE`,把問題定位到具體限制。
"""),
        md(r"""
## 早班工單

6 張工單,各有加工時間與完工後的成品放置座標（供 AOI 巡檢）。
"""),
        code(r"""
from ortools.sat.python import cp_model
from helpers.viz import plot_gantt, plot_route, print_solution_status, use_cjk_font
use_cjk_font()

orders = ["O1", "O2", "O3", "O4", "O5", "O6"]
dur = {"O1": 6, "O2": 4, "O3": 8, "O4": 5, "O5": 3, "O6": 7}
# 成品放置座標（AOI 巡檢用；index 對應下面 coords）
loc = {"O1": (2, 3), "O2": (5, 1), "O3": (6, 5), "O4": (1, 5), "O5": (4, 4), "O6": (7, 2)}
machines = ["DB1", "DB2"]
print("工單：", dur)
"""),
        md(r"""
## Stage 1+2 — 指派與排程一起解

沿用第 04 課的 optional-interval pattern:每張工單在**每台候選機**上各建一個
optional interval,presence 就是「指派到這台」。恰選一台、每台機不重疊、
最小化 makespan（全部做完的時間）。
"""),
        code(r"""
def build_model(deadline=None):
    model = cp_model.CpModel()
    horizon = sum(dur.values())
    assign, start, end = {}, {}, {}
    machine_ivs = {m: [] for m in machines}
    deadline_lits = {}

    for o in orders:
        start[o] = model.NewIntVar(0, horizon, f"s_{o}")
        end[o] = model.NewIntVar(0, horizon, f"e_{o}")
        presences = []
        for m in machines:
            a = model.NewBoolVar(f"assign_{o}_{m}")
            assign[o, m] = a
            ls = model.NewIntVar(0, horizon, f"ls_{o}_{m}")
            le = model.NewIntVar(0, horizon, f"le_{o}_{m}")
            iv = model.NewOptionalIntervalVar(ls, dur[o], le, a, f"iv_{o}_{m}")
            machine_ivs[m].append(iv)
            model.Add(start[o] == ls).OnlyEnforceIf(a)
            model.Add(end[o] == le).OnlyEnforceIf(a)
            presences.append(a)
        model.AddExactlyOne(presences)              # 每張工單恰好一台機

    for m in machines:
        model.AddNoOverlap(machine_ivs[m])          # 每台機不重疊

    # 交期（做成可開關的 assumption，方便之後除錯）
    if deadline:
        for o, t in deadline.items():
            lit = model.NewBoolVar(f"deadline_{o}")
            deadline_lits[lit.Index()] = (o, t)
            model.Add(end[o] <= t).OnlyEnforceIf(lit)
            model.AddAssumptions([lit])

    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [end[o] for o in orders])
    model.Minimize(makespan)
    return model, assign, start, end, makespan, deadline_lits


model, assign, start, end, makespan, _ = build_model()
solver = cp_model.CpSolver()
status = solver.Solve(model)
print_solution_status(solver, status, "當日排程")
"""),
        code(r"""
# 當日甘特圖
def machine_of(o):
    return "DB1" if solver.Value(assign[o, "DB1"]) == 1 else "DB2"

tasks = [{"row": machine_of(o), "start": solver.Value(start[o]),
          "dur": dur[o], "label": o, "group": o} for o in orders]
plot_gantt(tasks, title="早班工單排程（兩台 Die Bonder）", time_unit="分鐘")
"""),
        md(r"""
## Stage 3 — AOI 巡檢路線

工單做完後,AOI 要巡檢 6 個成品座標。用第 05 課的 TSP,從 home(0,0) 出發並返回。
"""),
        code(r"""
import math
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

coords = [(0, 0)] + [loc[o] for o in orders]         # 0 = home，其餘對應 O1..O6
labels = ["home"] + orders
n = len(coords)

def dist(a, b):
    return int(round(math.hypot(coords[a][0] - coords[b][0],
                                coords[a][1] - coords[b][1]) * 10))

manager = pywrapcp.RoutingIndexManager(n, 1, 0)
routing = pywrapcp.RoutingModel(manager)
t = routing.RegisterTransitCallback(lambda i, j: dist(manager.IndexToNode(i), manager.IndexToNode(j)))
routing.SetArcCostEvaluatorOfAllVehicles(t)
params = pywrapcp.DefaultRoutingSearchParameters()
params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
params.time_limit.FromSeconds(2)
sol = routing.SolveWithParameters(params)

idx = routing.Start(0)
route = []
while not routing.IsEnd(idx):
    route.append(manager.IndexToNode(idx))
    idx = sol.Value(routing.NextVar(idx))
route.append(0)
print("AOI 巡檢順序：", " → ".join(labels[i] for i in route))
plot_route(coords, route, labels=labels, title="AOI 成品巡檢路線")
"""),
        md(r"""
## 🔥 老闆插急單:當排程變無解

老闆要求 **O3（要 8 分鐘）必須在第 5 分鐘前完工**。這在物理上不可能
（工時就 8 分鐘）。我們把交期當成 assumption 丟進模型,看求解器怎麼回報。
"""),
        code(r"""
model2, assign2, start2, end2, mk2, dl_lits = build_model(deadline={"O3": 5, "O5": 30})
solver2 = cp_model.CpSolver()
status2 = solver2.Solve(model2)
print("狀態：", solver2.StatusName(status2))

if status2 == cp_model.INFEASIBLE:
    core = solver2.SufficientAssumptionsForInfeasibility()
    print("\n造成無解的關鍵限制（unsat core）：")
    for i in core:
        if i in dl_lits:
            o, t = dl_lits[i]
            print(f"  ✗ 交期限制：{o} 必須 ≤ {t} 分完工（但 {o} 工時就要 {dur[o]} 分）")
    print("\n👉 診斷:問題出在 O3 的交期,不是 O5。放寬 O3 即可。")
"""),
        md(r"""
> 我們同時丟了 **O3≤5**（不可能）與 **O5≤30**（很寬鬆）兩條交期,
> 但 `SufficientAssumptionsForInfeasibility()` 只回報 **O3** ——
> 它精準定位到「真正互相矛盾」的那條限制,不會把無辜的 O5 也算進去。
>
> 這在實務除錯無價:大模型裡有上百條限制,你不用一條條試,求解器直接告訴你
> 「拿掉哪幾條就有解」。這也是為什麼把**可疑/可談判的限制掛成 assumption** 是好習慣。
"""),
        code(r"""
# 放寬 O3 後重解 → 恢復可行
model3, assign3, start3, end3, mk3, _ = build_model(deadline={"O3": 12, "O5": 30})
solver3 = cp_model.CpSolver()
status3 = solver3.Solve(model3)
print("放寬 O3≤12 後：", solver3.StatusName(status3),
      " makespan =", int(solver3.ObjectiveValue()))
"""),
        md(r"""
## ✏️ 練習題（開放）

在這個 Capstone 上挑一個延伸:
1. **加第三台 Die Bonder**（DB3），看 makespan 下降多少。
2. **加入換料時間**:同台機相鄰工單若不同產品族 +5 分（把第 02/04 課的成對
   disjunction 併進來，需改成單台內排序）。
3. **急單插隊**:讓某張工單 `end ≤ T`（合理的 T），觀察其他工單被往後擠的情形。

參考做法與討論見 `solutions/07_solution.py`。
"""),
        md(r"""
## 🎓 結業:你現在的工具箱

| 產線問題 | 用哪一課的技術 |
|----------|----------------|
| 生產配量 / 資源分配 | 01（MIP）、03（指派） |
| 工單派工 + 負載平衡 | 03（`AddMaxEquality` min-max） |
| 多工序排程 / 換線 | 02、04（interval + `AddNoOverlap` + optional） |
| 手臂取放 / AOI 巡檢 | 05（Routing TSP/VRP） |
| 載盤打包 / 參數配方 | 06（`AddNoOverlap2D`、離散選擇） |
| 整合 + 除錯無解 | 07（分階段建模、assumptions） |

**下一步建議**
- 把你手上一個真實的排程/派工問題,先用第 00 課的「三要素」拆解,再挑對應章節建模。
- 資料量大時:設 `max_time_in_seconds`、用 `AddHint` 暖啟動、收緊變數域。
- 想更深入:回看我在對話中給的「技術原理」（CP-SAT 的 SAT+LP 混合、branch-and-cut、
  reification），或把它整理成 `附錄` 一起讀。
"""),
    ]
    build(os.path.join(ROOT, "07_capstone_production_management.ipynb"), cells)


if __name__ == "__main__":
    lesson_06()
    lesson_07()

"""產生基礎批次 Notebook：00 / 01 / 02。"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from nbtools import md, code, build  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


# ==========================================================================
# Lesson 00 — 環境設定與最佳化心智模型
# ==========================================================================
def lesson_00():
    cells = [
        md(r"""
# 第 00 課：最佳化心智模型 —— 用 OR-Tools 幫產線做決策

> 這是一整套「半導體 Die Attach 情境的 Google OR-Tools 自學教材」的第一課。
> 產線設備：**Die Bonder / Die Sorter / EFEM / AOI**。目標是把最佳化用在
> **產品開發、生產管理、工作安排**上。

## 🎯 學習目標
1. 理解「最佳化問題」的三個核心要素：**決策變數、限制式、目標函數**。
2. 能把一個產線上的口語決策，翻譯成這三個要素。
3. 確認你的 OR-Tools 環境可以運作，並跑出第一個模型。
"""),
        md(r"""
## 情境：Die Bonder 今天先做哪張工單？

早上你走到產線前，手上有三張待做工單，每台 Die Bonder 一次只能做一張。
你心裡其實一直在做「最佳化」：
- 哪張**最急**？（有客戶在等）
- 哪張**換料最快**？（剛好接續現在機台上的產品）
- 哪張做完**產出最高**？

人腦可以憑經驗選，但當工單有幾十張、機台有很多台、又要考慮交期與換線，
憑感覺就會失準。**最佳化（Optimization）** 就是把這種決策寫成數學模型，
交給求解器（solver）用演算法找出「在所有規則下最好的一組決定」。
"""),
        md(r"""
## 最佳化的三要素

任何最佳化問題都可以拆成三塊。請把這張表記牢，之後每一課都會回到它：

| 要素 | 白話 | 產線例子 |
|------|------|----------|
| **決策變數 (Decision Variables)** | 你可以「決定」的東西 | 哪張工單先做？指派到哪台機？幾點開始？ |
| **限制式 (Constraints)** | 不能違反的規則 | 一台機一次只做一張；換料要 15 分鐘；交期不能超過 |
| **目標函數 (Objective)** | 你想最大化或最小化的指標 | 最小化總完工時間、最大化產出、最小化延遲 |

> 建模的核心功夫，就是把口語規則正確地翻譯成這三塊。
> 翻譯對了，求解器就會幫你找到最佳解；翻譯錯了，答案再漂亮也沒用。
"""),
        md(r"""
## OR-Tools 有哪些工具？

Google OR-Tools 是免費開源的最佳化工具箱。這套教材主要用三個引擎：

- **CP-SAT**（`ortools.sat.python.cp_model`）—— 主力。最適合**排程、指派、排列、
  打包**這類「整數 / 邏輯」決策。之後大部分課程都用它。
- **MIP 線性規劃**（`ortools.linear_solver.pywraplp`）—— 適合**生產配量、資源配置**
  這類線性關係問題。第 01 課用它帶你認識最佳化。
- **Routing**（`ortools.constraint_solver.pywrapcp`）—— 專門解**路徑問題**
  （TSP/VRP），第 05 課用來排 EFEM 手臂與 AOI 巡檢路徑。
"""),
        md(r"""
## ✅ 先確認環境

執行下面這格。若看到版本號與「皆可匯入」，代表你已經在正確的 Python 3.13 環境。
若失敗，請回到 `setup_env.md` 依步驟建立 Python 3.13 的虛擬環境
（OR-Tools 目前尚未支援 Python 3.14）。
"""),
        code(r"""
import sys
print("Python 版本：", sys.version.split()[0])   # 應該是 3.13.x

import ortools
print("OR-Tools 版本：", ortools.__version__)

from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
print("CP-SAT 與 MIP(pywraplp) 皆可匯入 ✔")
"""),
        md(r"""
## 🚀 你的第一個最佳化模型

我們用三要素，把「先做哪張工單」寫成一個極小的 CP-SAT 模型。
每張工單有一個「緊急度」分數，我們要選**一張**先做，讓緊急度最大。

一邊讀程式，一邊對照註解裡的 `決策變數 / 限制式 / 目標`。
"""),
        code(r"""
from ortools.sat.python import cp_model

jobs = ["W-101", "W-102", "W-103"]
priority = {"W-101": 3, "W-102": 5, "W-103": 2}   # 數字越大越急

model = cp_model.CpModel()

# 決策變數：pick[j] = 1 表示「先做工單 j」，0 表示不先做
pick = {j: model.NewBoolVar(f"pick_{j}") for j in jobs}

# 限制式：一次只能先做一張
model.Add(sum(pick.values()) == 1)

# 目標函數：讓被選中那張的緊急度最大
model.Maximize(sum(priority[j] * pick[j] for j in jobs))

solver = cp_model.CpSolver()
status = solver.Solve(model)

print("求解狀態：", solver.StatusName(status))
for j in jobs:
    if solver.Value(pick[j]) == 1:
        print(f"👉 先做：{j}（緊急度 {priority[j]}）")
"""),
        md(r"""
這個例子的答案很直覺（挑最急的），但重點不是答案，而是**流程**：

1. 建立模型 `CpModel()`
2. 宣告**決策變數**（`NewBoolVar` / `NewIntVar`）
3. 加上**限制式**（`model.Add(...)`）
4. 設定**目標函數**（`model.Maximize/Minimize`）
5. 求解 `CpSolver().Solve(model)`，讀出結果 `solver.Value(...)`

接下來每一課都是這個流程，只是問題越來越貼近真實產線。
"""),
        md(r"""
## ✏️ 練習題（思考題，不用寫程式）

下面是一段產線規則描述，請你把它拆成三要素。先自己想，再展開解答對照。

> 「這週有 5 張 Die Attach 工單要排到 2 台 Die Bonder。
> 每張工單只能在一台機上做完，不能拆開。
> DB-1 不能做產品族 Y 的工單。
> 換不同產品族要花 15 分鐘換料。
> 我們希望所有工單越早全部做完越好。」

問題：
1. 決策變數是什麼？
2. 有哪些限制式？
3. 目標函數是什麼？（最大化還是最小化？）
"""),
        md(r"""
<details>
<summary>👉 點我看參考解答</summary>

**1. 決策變數**
- 「每張工單指派到哪一台機」→ 例如 `assign[工單, 機台] ∈ {0,1}`。
- 「每張工單幾點開始」→ `start[工單] ≥ 0`（若要排時間）。

**2. 限制式**
- 每張工單只能在一台機做完：對每張工單，`sum over 機台 assign = 1`。
- DB-1 不能做 Y 族：對 Y 族工單，`assign[工單, DB-1] = 0`。
- 同一台機同時只做一張（時間不重疊）。
- 換不同產品族要 +15 分鐘（順序相依的換料時間）。

**3. 目標函數**
- 「越早全部做完越好」= **最小化 makespan**（最後一張完成的時間）。

> 這正是第 03 課（指派）與第 04 課（排程）會實作的問題。你已經完成最難的一步：翻譯。

</details>
"""),
        md(r"""
## 下一課
**第 01 課：用線性/整數規劃做生產配量** —— 我們會用 `pywraplp` 解一個
「一週要各做多少產品，才能在工時與物料限制下利潤最大」的問題，
正式把三要素寫成可求解的模型。
"""),
    ]
    build(os.path.join(ROOT, "00_setup_and_mental_model.ipynb"), cells)


# ==========================================================================
# Lesson 01 — MIP 基礎（pywraplp）
# ==========================================================================
def lesson_01():
    cells = [
        md(r"""
# 第 01 課：生產配量最佳化 —— 線性 / 整數規劃 (MIP)

## 🎯 學習目標
1. 用 `pywraplp` 建立**變數、限制式、目標函數**並求解。
2. 分清楚**連續變數**與**整數變數**的差別與時機。
3. 讀懂求解結果，並觀察**加一條限制**後最佳解如何改變（情境分析）。
"""),
        md(r"""
## 情境：這週各產品要做多少？

你負責排這週 Die Attach 產線的生產量。有三種產品 A / B / C，
每做「一批」會消耗**機台工時**與**物料**，也帶來不同**利潤**。
本週資源有限：

| 產品 | 每批機台工時 (hr) | 每批物料 (單位) | 每批利潤 |
|------|------|------|------|
| A | 2 | 4 | 30 |
| B | 1 | 5 | 20 |
| C | 3 | 2 | 25 |
| **本週上限** | **40 hr** | **100 單位** | —— |

問題：**各做幾批，讓總利潤最大？**（批數必須是整數）
"""),
        md(r"""
## 翻譯成三要素

- **決策變數**：`A, B, C` = 各產品要做的批數（非負**整數**）。
- **限制式**：
  - 機台工時：`2A + 1B + 3C ≤ 40`
  - 物料：`4A + 5B + 2C ≤ 100`
- **目標函數**：最大化利潤 `30A + 20B + 25C`。

> 為什麼用**整數**變數？因為「做 6.4 批」沒有意義。
> 若改成連續（可切割）的量（例如公斤數），就用連續變數，求解更快。
"""),
        code(r"""
from ortools.linear_solver import pywraplp

# 建立 MIP 求解器（SCIP 是 OR-Tools 內建的混合整數規劃求解器）
solver = pywraplp.Solver.CreateSolver("SCIP")

# 決策變數：非負整數（批數）
A = solver.IntVar(0, solver.infinity(), "A")
B = solver.IntVar(0, solver.infinity(), "B")
C = solver.IntVar(0, solver.infinity(), "C")

# 限制式
solver.Add(2 * A + 1 * B + 3 * C <= 40)    # 機台工時
solver.Add(4 * A + 5 * B + 2 * C <= 100)   # 物料

# 目標函數：最大化利潤
solver.Maximize(30 * A + 20 * B + 25 * C)

status = solver.Solve()

if status == pywraplp.Solver.OPTIMAL:
    print("找到最佳解 ✔")
    print(f"A = {A.solution_value():.0f} 批")
    print(f"B = {B.solution_value():.0f} 批")
    print(f"C = {C.solution_value():.0f} 批")
    print(f"總利潤 = {solver.Objective().Value():.0f}")
    print(f"用掉工時 = {2*A.solution_value()+B.solution_value()+3*C.solution_value():.0f} / 40")
    print(f"用掉物料 = {4*A.solution_value()+5*B.solution_value()+2*C.solution_value():.0f} / 100")
else:
    print("沒有找到最佳解，狀態：", status)
"""),
        md(r"""
## 解讀

求解器會在「工時 ≤ 40、物料 ≤ 100」的所有整數組合裡，找出利潤最高的一組。
注意觀察：通常會有某個資源被「用好用滿」（成為**瓶頸**），另一個可能有剩。
這正是最佳化能告訴你的洞見 —— **哪個資源限制了你的產出**。
"""),
        md(r"""
## 情境分析：業務說「B 這週至少要 15 批」

現實中常有額外要求。我們只要**多加一條限制式**再求解，就能看到代價：
"""),
        code(r"""
from ortools.linear_solver import pywraplp

def solve(min_B=0):
    solver = pywraplp.Solver.CreateSolver("SCIP")
    A = solver.IntVar(0, solver.infinity(), "A")
    B = solver.IntVar(0, solver.infinity(), "B")
    C = solver.IntVar(0, solver.infinity(), "C")
    solver.Add(2 * A + 1 * B + 3 * C <= 40)
    solver.Add(4 * A + 5 * B + 2 * C <= 100)
    if min_B > 0:
        solver.Add(B >= min_B)          # 新增：B 至少 min_B 批
    solver.Maximize(30 * A + 20 * B + 25 * C)
    solver.Solve()
    return (A.solution_value(), B.solution_value(), C.solution_value(),
            solver.Objective().Value())

base = solve(0)
withB = solve(15)
print(f"原本    ：A={base[0]:.0f} B={base[1]:.0f} C={base[2]:.0f}  利潤={base[3]:.0f}")
print(f"B≥15 後 ：A={withB[0]:.0f} B={withB[1]:.0f} C={withB[2]:.0f}  利潤={withB[3]:.0f}")
print(f"這條限制讓利潤下降了 {base[3]-withB[3]:.0f}")
"""),
        md(r"""
> **重點**：限制不是免費的。多一條規則，最佳利潤通常會下降（或持平）。
> 最佳化能量化「這個要求值多少錢」，幫你跟業務／主管談判時有數據依據。
"""),
        md(r"""
## ✏️ 練習題

產線新增第四種產品 **D**：每批機台工時 **2 hr**、物料 **3 單位**、利潤 **28**。
資源上限不變（工時 40、物料 100）。

**任務**
1. 把 D 加進模型，求四種產品的最佳批數與總利潤。
2. 再加一條限制：**A 與 D 合計至少 10 批**（`A + D >= 10`），觀察利潤變化。

下面是骨架，把 `# TODO` 補完。
"""),
        code(r"""
from ortools.linear_solver import pywraplp

solver = pywraplp.Solver.CreateSolver("SCIP")
A = solver.IntVar(0, solver.infinity(), "A")
B = solver.IntVar(0, solver.infinity(), "B")
C = solver.IntVar(0, solver.infinity(), "C")
# TODO 1: 新增變數 D
# D = ...

solver.Add(2 * A + 1 * B + 3 * C <= 40)     # TODO: 把 D 的工時加進來
solver.Add(4 * A + 5 * B + 2 * C <= 100)    # TODO: 把 D 的物料加進來

# TODO 2: (第二階段再打開) A + D 至少 10 批
# solver.Add(A + D >= 10)

# TODO 3: 目標函數要包含 D 的利潤
solver.Maximize(30 * A + 20 * B + 25 * C)

status = solver.Solve()
print("狀態：", "OPTIMAL" if status == pywraplp.Solver.OPTIMAL else status)
# TODO 4: 印出 A B C D 與總利潤
"""),
        md(r"""
<details>
<summary>👉 點我看參考解答（也可執行 solutions/01_solution.py）</summary>

```python
from ortools.linear_solver import pywraplp

def solve(min_AD=0):
    s = pywraplp.Solver.CreateSolver("SCIP")
    A = s.IntVar(0, s.infinity(), "A")
    B = s.IntVar(0, s.infinity(), "B")
    C = s.IntVar(0, s.infinity(), "C")
    D = s.IntVar(0, s.infinity(), "D")
    s.Add(2*A + 1*B + 3*C + 2*D <= 40)
    s.Add(4*A + 5*B + 2*C + 3*D <= 100)
    if min_AD > 0:
        s.Add(A + D >= min_AD)
    s.Maximize(30*A + 20*B + 25*C + 28*D)
    s.Solve()
    return A.solution_value(), B.solution_value(), C.solution_value(), D.solution_value(), s.Objective().Value()

print("加入 D：", solve(0))
print("再加 A+D>=10：", solve(10))
```
關鍵：新增產品 = 新增一個變數，並記得在**每一條資源限制**和**目標函數**都加上它的係數。
</details>
"""),
        md(r"""
## 下一課
**第 02 課：CP-SAT 基礎** —— 換到主力求解器，學會布林變數、`AddAllDifferent`、
區間變數與 `AddNoOverlap`，開始處理「排序」這類 MIP 不擅長的邏輯問題。
"""),
    ]
    build(os.path.join(ROOT, "01_optimization_basics_mip.ipynb"), cells)


# ==========================================================================
# Lesson 02 — CP-SAT 基礎
# ==========================================================================
def lesson_02():
    cells = [
        md(r"""
# 第 02 課：CP-SAT 基礎 —— 排序與區間

CP-SAT 是 OR-Tools 的主力求解器，特別擅長**整數與邏輯**決策：排序、指派、
排程、打包。本課用「一台 Die Bonder 上排工單」帶你認識它最核心的幾個工具。

## 🎯 學習目標
1. 用 `CpModel` 建立布林 / 整數變數，加限制、設目標、求解。
2. 學會 `AddAllDifferent`、`OnlyEnforceIf`（條件限制）。
3. 認識**區間變數 (interval)** 與 `AddNoOverlap`，並求最小 makespan。
4. 用**解回呼 (solution callback)** 列舉所有可行解，並讀懂求解狀態。
"""),
        md(r"""
## 準備：載入共用繪圖工具

`helpers/viz.py` 提供甘特圖等工具，讓我們專注在建模。
（請從教材根目錄啟動 Jupyter，這樣才找得到 `helpers`。）
"""),
        code(r"""
from ortools.sat.python import cp_model
from helpers.viz import plot_gantt, print_solution_status, use_cjk_font
use_cjk_font()   # 讓圖上的中文正常顯示（找不到中文字型也不影響求解）
print("準備完成")
"""),
        md(r"""
## Part A — 列舉所有可行排序

先不談時間，只問：**4 張工單 A/B/C/D 排成一個順序，有幾種排法？**
再加一條產線規則：**A 是 B 的前置工序，A 必須排在 B 前面。**

作法：給每張工單一個「順位」`pos ∈ {0,1,2,3}`，用 `AddAllDifferent` 確保順位不重複。
"""),
        code(r"""
jobs = ["A", "B", "C", "D"]
n = len(jobs)

model = cp_model.CpModel()
# 決策變數：每張工單的順位 0..3
pos = {j: model.NewIntVar(0, n - 1, f"pos_{j}") for j in jobs}

# 限制式 1：順位互不相同（這就是一個排列）
model.AddAllDifferent(pos.values())

# 限制式 2：A 必須排在 B 前面
model.Add(pos["A"] < pos["B"])


# 解回呼：每找到一個可行解就印出來
class SequencePrinter(cp_model.CpSolverSolutionCallback):
    def __init__(self, pos, jobs):
        super().__init__()
        self._pos = pos
        self._jobs = jobs
        self.count = 0

    def on_solution_callback(self):
        self.count += 1
        order = sorted(self._jobs, key=lambda j: self.Value(self._pos[j]))
        print(f"{self.count:2d}:  " + " → ".join(order))


solver = cp_model.CpSolver()
solver.parameters.enumerate_all_solutions = True    # 要列舉所有解
printer = SequencePrinter(pos, jobs)
solver.Solve(model, printer)
print(f"\n共有 {printer.count} 種可行排序（沒有 A<B 限制的話會是 4! = 24 種）")
"""),
        md(r"""
> 4 張工單原本有 24 種排法，加上「A 在 B 前」剛好砍掉一半 → 12 種。
> `OnlyEnforceIf` 與 `AddAllDifferent` 這類限制，就是在幫你把不合規的排法一次排除。
"""),
        md(r"""
## Part B — 加入時間：最小化 makespan

現在讓問題有意義。每張工單有**加工時間**，而且切換不同**產品族**要**換料 5 分鐘**
（同族接續不用換）。一台 Die Bonder 一次只能做一張，求**最後一張完工時間 (makespan)
最短**的排法。

新工具：**區間變數 `NewIntervalVar(start, size, end)`**，代表「一段佔用時間」。
"""),
        code(r"""
jobs = ["A", "B", "C", "D"]
dur = {"A": 10, "B": 8, "C": 6, "D": 12}          # 各工單加工時間（分）
family = {"A": "X", "B": "X", "C": "Y", "D": "Y"}  # 產品族

def setup_time(i, j):
    # 從工單 i 換到 j 需要的換料時間：不同產品族要 5 分鐘
    return 0 if family[i] == family[j] else 5

model = cp_model.CpModel()
horizon = sum(dur.values()) + 5 * len(jobs)   # 時間上界（夠大即可）

start, end, interval = {}, {}, {}
for j in jobs:
    start[j] = model.NewIntVar(0, horizon, f"start_{j}")
    end[j] = model.NewIntVar(0, horizon, f"end_{j}")
    interval[j] = model.NewIntervalVar(start[j], dur[j], end[j], f"iv_{j}")

# 順序相依換料：對每一對工單，決定誰先誰後（布林變數），先者結束+換料 ≤ 後者開始
for a in range(n):
    for b in range(a + 1, n):
        i, k = jobs[a], jobs[b]
        i_before_k = model.NewBoolVar(f"{i}_before_{k}")
        # 若 i 在 k 前：k 的開始 ≥ i 的結束 + 換料(i→k)
        model.Add(start[k] >= end[i] + setup_time(i, k)).OnlyEnforceIf(i_before_k)
        # 否則 k 在 i 前
        model.Add(start[i] >= end[k] + setup_time(k, i)).OnlyEnforceIf(i_before_k.Not())

# 目標：最小化 makespan（最後一張完工時間）
makespan = model.NewIntVar(0, horizon, "makespan")
model.AddMaxEquality(makespan, [end[j] for j in jobs])
model.Minimize(makespan)

solver = cp_model.CpSolver()
status = solver.Solve(model)
print_solution_status(solver, status, "單機排程")

order = sorted(jobs, key=lambda j: solver.Value(start[j]))
print("\n最佳順序：", " → ".join(order))
for j in order:
    print(f"  {j}（{family[j]}族）: {solver.Value(start[j]):>3} → {solver.Value(end[j]):>3} 分")
"""),
        md(r"""
> 求解器會把**同產品族的工單盡量排在一起**，以減少換料次數 —— 這正是最小化
> makespan 帶出的效果。注意 `OnlyEnforceIf` 讓「換料時間」只在對應的先後關係成立時生效，
> 這是 CP-SAT 表達「if 條件 then 限制」的標準寫法。
"""),
        md("## 把排程畫成甘特圖"),
        code(r"""
tasks = [
    {"row": "Die Bonder 1",
     "start": solver.Value(start[j]),
     "dur": dur[j],
     "label": f"{j}",
     "group": family[j]}          # 用產品族上色
    for j in jobs
]
fig, ax = plot_gantt(tasks, title="單機工單排程（顏色 = 產品族）", time_unit="分鐘")
# 條與條之間的空白 = 換料造成的閒置時間
"""),
        md(r"""
## 求解狀態要會讀

`solver.Solve()` 會回傳狀態，實務上一定要檢查：

| 狀態 | 意義 | 你該做什麼 |
|------|------|-----------|
| `OPTIMAL` | 找到並證明是最佳解 | 直接採用 |
| `FEASIBLE` | 找到可行解，但（時間內）未證明最佳 | 可用，或放寬時間上限再找 |
| `INFEASIBLE` | 無解，限制互相矛盾 | 回頭檢查／放寬限制 |
| `MODEL_INVALID` | 模型寫錯 | 檢查變數範圍、型別 |

大問題常設**時間上限**，拿到夠好的 `FEASIBLE` 解就收工：
"""),
        code(r"""
solver2 = cp_model.CpSolver()
solver2.parameters.max_time_in_seconds = 2.0     # 最多算 2 秒
solver2.parameters.num_search_workers = 8        # 多執行緒平行搜尋
status2 = solver2.Solve(model)
print("2 秒內狀態：", solver2.StatusName(status2), " makespan =", int(solver2.ObjectiveValue()))
"""),
        md(r"""
## ✏️ 練習題

一台 Die Bonder 要排 **5 張**工單，資料如下：

| 工單 | 加工時間(分) | 產品族 |
|------|------|------|
| J1 | 7 | X |
| J2 | 5 | Y |
| J3 | 9 | X |
| J4 | 4 | Z |
| J5 | 6 | Y |

換料規則：**不同產品族換料 8 分鐘**，同族 0 分鐘。

**任務**
1. 仿照 Part B，求**最小 makespan** 的排序，並印出順序與甘特圖。
2. 加一條交期限制：**J4 必須在第 20 分鐘前完工**（`end[J4] <= 20`），重解看看變化。

（骨架見下一格；完整解答在 `solutions/02_solution.py`。）
"""),
        code(r"""
from ortools.sat.python import cp_model
from helpers.viz import plot_gantt, print_solution_status

jobs = ["J1", "J2", "J3", "J4", "J5"]
dur = {"J1": 7, "J2": 5, "J3": 9, "J4": 4, "J5": 6}
family = {"J1": "X", "J2": "Y", "J3": "X", "J4": "Z", "J5": "Y"}

def setup_time(i, j):
    return 0 if family[i] == family[j] else 8   # TODO: 換成 8 分鐘（已填好，理解即可）

model = cp_model.CpModel()
horizon = sum(dur.values()) + 8 * len(jobs)
start, end, interval = {}, {}, {}
for j in jobs:
    start[j] = model.NewIntVar(0, horizon, f"start_{j}")
    end[j] = model.NewIntVar(0, horizon, f"end_{j}")
    interval[j] = model.NewIntervalVar(start[j], dur[j], end[j], f"iv_{j}")

# TODO 1: 對每一對工單加入「順序相依換料」限制（照抄 Part B 的雙層迴圈）

# TODO 2: 建立 makespan 並 Minimize

# TODO 3（第二階段）: model.Add(end["J4"] <= 20)

# solver = cp_model.CpSolver(); status = solver.Solve(model)
# print_solution_status(solver, status, "練習")
"""),
        md(r"""
<details>
<summary>👉 參考解答重點</summary>

- 換料迴圈與 Part B 完全一樣，只是 `jobs/dur/family` 換成新資料。
- makespan：`model.AddMaxEquality(makespan, [end[j] for j in jobs])` 後 `Minimize`。
- 加上 `end["J4"] <= 20` 後，J4（Z 族，會產生換料）被逼早做，makespan 通常會變大——
  再次印證「限制不是免費的」。
- 完整可執行版本：`solutions/02_solution.py`。

</details>
"""),
        md(r"""
## 本課小結
- **布林/整數變數 + `Add` + `OnlyEnforceIf`** 可以表達複雜的邏輯規則。
- **區間變數 + `AddNoOverlap`**（或本課的成對先後布林）是排程的基石。
- 一律檢查**求解狀態**；大問題用 `max_time_in_seconds` 取夠好的解。

## 下一課
**第 03 課：指派與資源配置** —— 把 N 張工單指派到 M 台機、排工程師值班表，
學 `AddExactlyOne`、負載平衡與成本最小化。
"""),
    ]
    build(os.path.join(ROOT, "02_cpsat_fundamentals.ipynb"), cells)


if __name__ == "__main__":
    lesson_00()
    lesson_01()
    lesson_02()

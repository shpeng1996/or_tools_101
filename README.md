# Google OR-Tools 自學教材 —— 半導體 Die Attach 情境

給半導體設備商 Software Engineer 的最佳化實戰課。所有例子都圍繞你的產品線
**Die Bonder / Die Sorter / EFEM / AOI**，把 OR-Tools 應用在
**產品開發、生產管理、工作安排**。從零開始，邊讀邊改邊跑，每課都有練習題。

---

## 🚀 快速開始

> ⚠️ OR-Tools 目前（v9.15）尚未支援 Python 3.14，需用 Python 3.13。詳見 `setup_env.md`。

用 [uv](https://github.com/astral-sh/uv)（最快）：

```bash
cd "<本資料夾>"
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m ipykernel install --user --name ortools-die --display-name "Python 3.13 (ortools-die)"
.venv/bin/jupyter notebook          # 從「本資料夾根目錄」啟動，才找得到 helpers/
```

在 Notebook 右上角選擇核心 **Python 3.13 (ortools-die)**，然後從 `00_...ipynb` 開始。

其他安裝方式（pyenv / conda）見 `setup_env.md`。

---

## 📚 課程地圖

| # | 檔案 | 主題 | OR-Tools 技術 | 產線情境 |
|---|------|------|--------------|----------|
| 00 | `00_setup_and_mental_model.ipynb` | 最佳化心智模型 | 三要素、第一個 CP-SAT 模型 | Die Bonder 先做哪張工單 |
| 01 | `01_optimization_basics_mip.ipynb` | 線性/整數規劃 | `pywraplp`（MIP） | 一週生產配量最大化利潤 |
| 02 | `02_cpsat_fundamentals.ipynb` | CP-SAT 基礎 | 布林/整數變數、`AddAllDifferent`、`OnlyEnforceIf`、區間、makespan | 單機工單排序＋換料 |
| 03 | `03_assignment_and_allocation.ipynb` | 指派與資源配置 | 指派矩陣、`AddExactlyOne`、負載平衡 | 工單→機台、工程師值班表 |
| 04 | `04_scheduling_jobshop.ipynb` | 生產排程 | Job-Shop / Flexible、`AddNoOverlap`、甘特圖 | Sort→Bond→AOI 多工序 |
| 05 | `05_routing_and_layout.ipynb` | 佈局與路徑 | Routing（TSP/VRP）、時間窗 | EFEM 手臂取放、AOI 巡檢 |
| 06 | `06_design_optimization_packing.ipynb` | 產品開發最佳化 | 2D packing、`AddNoOverlap2D`、設計空間搜尋 | die 擺放、載盤排布、參數選擇 |
| 07 | `07_capstone_production_management.ipynb` | 綜合實戰 | 指派＋排程＋路徑整合、除錯無解 | 一日產線管理 |

> ✅ 全 8 課（00–07）皆已完成，且每一課都在 Python 3.13 環境**實際執行驗證通過**（零錯誤）。

**建議順序**：00 → 01 → 02 為必修基礎，之後可依興趣先跳你最需要的應用
（排程走 04、指派走 03、路徑走 05、產品開發走 06），最後用 07 串起來。

---

## 🗂️ 資料夾結構

```
or_tools/
├── README.md                 # 本檔
├── setup_env.md              # 環境安裝（Python 3.13）
├── requirements.txt
├── helpers/viz.py            # 共用：甘特圖 / 指派表 / 路徑圖 / 求解狀態輸出
├── 00_..07_*.ipynb           # 課程 Notebook
├── solutions/                # 各課練習題參考解答
└── _build/                   # （選讀）用 nbformat 產生 Notebook 的來源腳本
```

`_build/` 是給想「重新產生／修改」Notebook 的人看的來源；一般學習不需要動它。
若改了 `_build/build_*.py`，重跑 `.venv/bin/python _build/build_foundation.py` 即可重建。

---

## 每課的固定結構
1. **學習目標** 2. **情境**（對應真實產線） 3. **核心觀念**（圖解）
4. **手把手範例**（可直接跑） 5. **練習題**（含骨架與折疊解答） 6. **小結／下一課**

## 常見問題
- **匯入 `helpers` 失敗** → 請從教材根目錄啟動 Jupyter。
- **`No module named ortools`** → 用到系統 Python 3.14 核心了，改用 `ortools-die` 核心。
- 更多見 `setup_env.md`。

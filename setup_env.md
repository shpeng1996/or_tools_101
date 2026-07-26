# 環境設定

## 為什麼需要特別設定？

Google OR-Tools（`ortools`）最新版（v9.15, 2026-01）**只提供 Python 3.9–3.13 的
wheel，尚未支援 Python 3.14**。你的系統 Python 是 3.14，直接 `pip install ortools`
會失敗。因此我們建立一個 **Python 3.13 的虛擬環境**來跑這套教材。

---

## 方法 A：使用 uv（推薦，最快）

[uv](https://github.com/astral-sh/uv) 會自動下載 Python 3.13，不影響系統 Python。

```bash
cd "<本教材資料夾>"

# 1) 建立 Python 3.13 虛擬環境
uv venv --python 3.13 .venv

# 2) 安裝套件
uv pip install --python .venv/bin/python -r requirements.txt

# 3) 驗證
.venv/bin/python -c "from ortools.sat.python import cp_model; from ortools.linear_solver import pywraplp; print('OK')"

# 4) 啟動 Jupyter（用本 venv 的核心）
.venv/bin/jupyter notebook
```

## 方法 B：使用 pyenv + venv

```bash
pyenv install 3.13         # 安裝 Python 3.13
pyenv local 3.13           # 本資料夾使用 3.13
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -c "from ortools.sat.python import cp_model; print('OK')"
jupyter notebook
```

## 方法 C：使用 conda

```bash
conda create -n ortools python=3.13 -y
conda activate ortools
pip install -r requirements.txt
jupyter notebook
```

---

## 在 Jupyter 裡確認用對了核心

開任一 Notebook，執行：

```python
import sys; print(sys.version)          # 應顯示 3.13.x
import ortools; print(ortools.__version__)
```

若版本不是 3.13，請在 Jupyter 選單 **Kernel → Change Kernel** 選擇本 venv，
或用 `.venv/bin/jupyter notebook` 啟動。

---

## 常見問題

| 症狀 | 原因 | 解法 |
|------|------|------|
| `No module named ortools` | 用到系統 3.14 核心 | 改用 `.venv/bin/jupyter` 啟動 |
| `pip install ortools` 失敗、找不到 wheel | Python 是 3.14 | 依上方建立 3.13 venv |
| 甘特圖/路徑圖不顯示 | 少了 matplotlib | `pip install -r requirements.txt` |
| Notebook 匯入 `helpers` 失敗 | 工作目錄不對 | 從教材根目錄啟動 Jupyter |

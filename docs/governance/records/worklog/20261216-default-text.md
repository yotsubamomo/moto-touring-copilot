# W-DEFAULT-TEXT：正式入口的行程描述預設值（2026-12-16 現場報告用）

## 1. 契約（派工者）

- **來源**：D-95（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）。acceptor 原文：「把預設的行程描述寫進去textbox 裡面,」（2026-12-15）。派工者依 D-19 採用建議的做法。
- **lane**：Lightweight，一個 execution unit。
- **內容**：
  - `app/main.py` 新增選用的命令列參數 `--default-text`，與 `--config` 一起由既有的 `parse_known_args` 解析。
  - 有給時，在 `page.render(...)` 之前，若 `st.session_state` 還沒有 `K_TEXT`（`mtc_app.form.K_TEXT` = `"mtc-field-free-text"`），就設為該文字。第一次載入時填入 `行程描述`，之後不覆寫騎士輸入的內容。
  - 沒給時行為不變。
  - 更新 `app/main.py` 的 module docstring。
- **不改**：設定檔的鍵集合（SPEC-CONF）、`src/`、`app/demo.py`、`app/mtc_app/*`，以及其他欄位的預設值（日期、時間、油量、行程型態、Snapshot Mode）。
- **啟動方式**（D-95，供現場報告使用）：`--default-text "從埔里酒廠出發，騎到武嶺，再原路回到埔里酒廠。"`。本 work item 沒有以這段文字啟動任何 Streamlit server，測試只用合成文字。
- **Audit**：依 policy 預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-95 派工）。
- Binding：
  - 本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`。effort 在 context 內無法觀測。
  - 依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者在採用本回報前進行，本節不代填。
- Bounded assignments：沒有派 `gov-investigator`、`gov-bounded-worker`，也沒有派任何 review。
- 執行環境：本 session 的 Bash 工具無法執行（harness 回報 set-up 超過 Windows 的長度限制），所以 git 與 pytest 都以 PowerShell 工具在 repo 根目錄執行，沒有 `cd`。
- 存取：`data/`、`.env`、`../live2-data`、`../cwa-probe-raw` 都沒有碰。沒有執行 `experiments/` 下的腳本，沒有呼叫任何 API。

## 3. 變更

起點是 `c01aa5233b875b9daac2d293624af5b290bfa520`（branch `cwa-refresh-20261215`）。

| 檔案 | 變更 |
| --- | --- |
| `app/main.py` | 新增 `--default-text` 的 parser 參數；`from mtc_app import backend, form, page, texts`（多了 `form`）；在 `page.render` 前加條件設定：`args.default_text is not None and form.K_TEXT not in st.session_state`。docstring 補上這個參數的說明，並把「Only `--config` is read」改為「Only `--config` and `--default-text` are read」。 |
| `tests/test_app_product_entry.py` | 新增 D-95 的 6 個測試案例（5 個測試函式，其中 1 個參數化為 2 案），以既有的 `via_main` fixture 與 AppTest 執行，只用合成文字。 |
| 本 worklog | 新檔 |

新增的 import 是 `mtc_app.form`，在 `tests/test_app_page.py` 的 `_allowed` 規則允許的範圍內（`mtc_app.*`）。E-9 的 import 檢查（不載入 `anthropic`、`mtc_demo`、`experiments`）照常通過。

## 4. Self-verification

### 新增的測試（`tests/test_app_product_entry.py`，名稱以 `test_d95_` 開頭）

| 測試 | 驗證什麼 |
| --- | --- |
| `..._main_without_default_text_starts_with_an_empty_trip_description` | 沒給參數時，`行程描述` 是空字串（行為不變） |
| `..._default_text_fills_the_trip_description_on_the_first_load[False/True]` | 不論有沒有 `--config`，第一次載入都填入文字。也核對其他欄位沒有預填：時間、油量、行程型態是 None，路徑欄是空字串。不會自動規劃，`start_plan` 沒有被呼叫。 |
| `..._default_text_never_replaces_what_the_rider_typed` | 騎士改寫後，rerun 不會覆寫；清空後重跑兩次仍是空的，不會再填回預設值 |
| `..._default_text_does_not_overwrite_a_value_already_in_the_session` | 第一次 run 之前 session_state 已經有值時，保留原值 |
| `..._default_text_is_not_abbreviated` | `--default` 不會被當成 `--default-text`（`allow_abbrev=False`） |

### Mutation check

暫時把條件裡的 `form.K_TEXT not in st.session_state` 拿掉，再跑 `-k d95`：結果是 2 failed、4 passed，失敗的兩個是「騎士改寫後不覆寫」與「session 已有值不覆寫」。確認這兩個測試能抓到覆寫的錯誤之後，已改回原本的條件。

### 相關測試

`pytest -q tests/test_app_product_entry.py -k "d95 or ac4_main or e9 or allowed or ac11 or ac9"`：17 passed。

## 5. 結果

- 完整 pytest：`.\.venv\Scripts\python.exe -m pytest -q` → **17544 passed**，0 failed（613.52 s），包含本項新增的 6 個案例。
- contracts：`$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` → data contracts v0.3，`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 四項都是 OK，exit 0。

## 6. 未做／剩餘

- 沒有用 `streamlit run` 實際啟動 server 看畫面（派工規定只能用 AppTest）。現場報告前，請 acceptor 以 D-95 的指令啟動一次，確認文字已填入。
- 沒有 independent audit，依 policy 預設不做。
- 沒有 push 或開 PR（RB-1）。
- `DESIGN.md` §10 與 `README.md` 沒有補上 `--default-text` 的說明，因為不在派工的可修改檔案內。要不要補由 acceptor 決定。

## 7. 狀態

完成且依 policy 未要求 independent audit。本機 commit 的 SHA 見派工回報（commit 包含本檔，所以 SHA 無法寫進本檔）。

## 派工者紀錄（2026-12-16）

- **Binding**：結案前讀 subagent transcript，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 53}`，只有一個元素，等於有效 mapping。
- **Executor 的 commit**：`a9405f0`，只含 `app/main.py`、`tests/test_app_product_entry.py` 與本 worklog；message 沒有 Claude 標記。派工者讀過 `app/main.py` 的 diff：只有參數解析、在 `page.render` 之前的條件式填入與檔首說明。
- **啟動**：主 session 以 `config-live5-b-20261215.json` 加上 `--default-text "從埔里酒廠出發，騎到武嶺，再原路回到埔里酒廠。"` 在 `localhost:8772` 重新啟動正式入口；健康檢查回 `ok`，伺服器行程的命令列含該文字（以行程清單核對，沒有讀頁面）。畫面上是否填入由 acceptor 確認。
- **沒有做的**：`DESIGN.md` §10、`README.md` 的說明沒有補；independent audit 依 policy 未要求；push、PR（RB-1）。

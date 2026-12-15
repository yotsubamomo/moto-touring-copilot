# W-DEFAULT-FIELDS：正式入口其他欄位的預設值（2026-12-16 現場報告用）

## 1. 契約（派工者）

- **來源**：D-96（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`），延伸 D-95／commit `a9405f0`。acceptor 原文：「其他欄位也預填」（2026-12-16）。派工者依 D-19 採用建議的做法。
- **lane**：Lightweight，一個 execution unit。
- **內容**：
  - `app/main.py` 沿用 D-95 的做法，再加選用參數，與 `--config`、`--default-text` 由同一個 `parse_known_args` parser 解析（`allow_abbrev=False`）：
    - `--default-date` YYYY-MM-DD → `form.K_DATE`（`datetime.date`）
    - `--default-earliest`、`--default-deadline` HH:MM → `form.K_EARLIEST`、`form.K_DEADLINE`（`datetime.time`）
    - `--default-fuel` 數字 → `form.K_FUEL`（float，須符合正式入口油量欄與 FI-2 的 0–100 規則）
    - `--default-trip-type` → `form.K_TRIP`，必須完全等於 `form.TRIP_OPTIONS` 之一
    - `--default-snapshot` on／off → `form.K_SNAPSHOT`（bool）；backend 固定 Snapshot Mode（`snapshot_fixed`）時不設定
  - 每個值都只在第一次載入、該 key 還不在 `session_state` 時設定；格式不對的值靜默忽略（欄位維持原本的初值，不出錯、不讓例外到頁面）；沒給參數時行為完全不變。
  - 不能出現 Streamlit 的「created with a default value but also had its value set via the Session State API」警告；預填不能觸發規劃，也不能觸發 clarify／stale 邏輯。
  - 目標路線 GPX 不預填。
  - 更新 `app/main.py` 的 docstring；在 `tests/test_app_product_entry.py` 加 AppTest 測試（只用合成資料、不呼叫 API）；跑完整 pytest 與 contracts。
- **不改**：`app/mtc_app/*`、`src/`、`app/demo.py`、設定檔的鍵集合（SPEC-CONF）。
- **啟動方式**（D-96，供現場報告使用）：2026-12-16、08:00、17:00、100、來回、Snapshot Mode on。本 work item 沒有以這些參數啟動任何 Streamlit server，只用 AppTest。
- **Audit**：依 policy 預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-96 派工）。
- Binding：
  - 本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`。effort 在 context 內無法觀測。
  - 依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者在採用本回報前進行，本節不代填。
- Bounded assignments：沒有派 `gov-investigator`、`gov-bounded-worker`，也沒有派任何 review。
- 執行環境：本 session 的 Bash 工具無法執行（harness 回報 set-up 超過 Windows 的長度限制），git 與 pytest 都以 PowerShell 工具在 repo 根目錄執行，沒有 `cd`。
- 存取：`data/`、`.env`、`../live2-data`、`../cwa-probe-raw` 都沒有碰。沒有執行 `experiments/` 下的腳本，沒有呼叫任何 API。正在 `localhost:8772` 執行的 Streamlit server 沒有碰。

## 3. 查核過的實際 widget（`app/mtc_app/form.py`、Streamlit 1.67.0）

| 欄位 | widget 呼叫 | 預填值的型別與限制 |
| --- | --- | --- |
| 計畫日期 `K_DATE` | `st.date_input(..., key=K_DATE)`（沒給 `value`、`min_value`、`max_value`） | `date`。沒有明確上下限時 Streamlit 不以預設範圍重設 session 值（`_validate_date_value` 的 `has_explicit_bounds=False`） |
| 最早出發 `K_EARLIEST`、期限 `K_DEADLINE` | `st.time_input(..., value=None, key=...)`（預設 step） | `time`。step 只影響下拉選項，不檢查 session 值 |
| 出發油量 `K_FUEL` | 正式入口：`st.number_input(..., step=0.1, format=FUEL_FORMAT_FORMAL ("%g"), value=None)`，沒有 `min_value`／`max_value`（R-42-CONF-1） | float；以 `form.fuel_is_valid` 篩選，只收 0–100、最多一位小數 |
| 行程型態 `K_TRIP` | `st.radio(..., TRIP_OPTIONS, index=None, ...)` | `TRIP_OPTIONS` = `("單向", "來回")`（`TRIP_TYPE_LABELS` 的 `one_way`、`round_trip`） |
| Snapshot Mode `K_SNAPSHOT` | `st.toggle(..., key=K_SNAPSHOT, disabled=fixed)` | bool；`init_defaults` 在 fixed 時每次都設回 True，所以 fixed 時不預填 |

Session State 警告：Streamlit 1.67.0 的 `policies.check_session_state_rules` 只在 widget 的 `default_value` 不是 None、且 key 經 Session State API 設值時記 log 警告。上面 6 個 widget 傳入的 `default_value` 都是 None（`time_input` 的 `value=None`、`date_input` 的 `"today"`→None、`number_input` 的 `value=None`、`radio` 的 `index=None`、`toggle` 的 `False`→None、`text_area` 的 `""`→None）；`init_defaults` 本來就每次以 Session State 設定這些 key。所以預填不會產生該警告，測試另以 recorder 驗證（見第 5 節）。

規劃與 clarify／stale：`page.render` 只在 `slots.plan_clicked` 時呼叫 `S.plan`；`cancel_if_changed`、`cancel_if_profile_changed` 只在 `PENDING` 存在時動作，`stale_reason` 在 `SUBMITTED` 為 None 時回 None。第一次載入兩者都不存在，所以預填不觸發規劃、clarify 取消或 stale 通知。

## 4. 變更

起點是 `86377a4`（branch `cwa-refresh-20261215`）。

| 檔案 | 變更 |
| --- | --- |
| `app/main.py` | parser 以迴圈加入 `--default-text`、`--default-date`、`--default-earliest`、`--default-deadline`、`--default-fuel`、`--default-trip-type`、`--default-snapshot`。`main()` 內新增巢狀的 `as_date`、`as_clock`、`as_fuel` 與 `prefill(key, text, parse)`（行程型態、Snapshot 以 lambda），取代 D-95 的單行條件式，在 `page.render` 之前執行：只設定還不在 `session_state` 的 key；parse 回 None 或丟出例外（`except Exception:` 內只有一個 assignment）時略過該欄位。`form.snapshot_fixed(chosen, None)` 為 True 時不處理 `--default-snapshot`。`re` 與 `datetime.datetime` 在 `main()` 內 import（標準函式庫）。docstring 補上 D-96 的說明。 |
| `tests/test_app_product_entry.py` | `from datetime import time` 改為 `from datetime import date, time`；新增 D-96 的測試區段（見第 5 節）。 |
| 本 worklog | 新檔 |

各參數接受的格式（其他都忽略）：

| 參數 | 接受 | 例 |
| --- | --- | --- |
| `--default-date` | `[0-9]{4}-[0-9]{2}-[0-9]{2}` 且是存在的日期 | `2026-12-16` |
| `--default-earliest`、`--default-deadline` | `[0-9]{1,2}:[0-9]{2}`，時 0–23、分 0–59 | `08:00`、`8:00`、`17:00` |
| `--default-fuel` | `[0-9]{1,3}(\.[0-9]+)?` 且 `form.fuel_is_valid`（0–100、最多一位小數） | `100`、`55.5` |
| `--default-trip-type` | 完全等於 `單向` 或 `來回` | `來回` |
| `--default-snapshot` | `on` 或 `off`（不分大小寫） | `on` |

## 5. Self-verification

### 新增的測試（`tests/test_app_product_entry.py`，名稱以 `test_d96_` 開頭，共 14 個案例）

| 測試 | 驗證什麼 |
| --- | --- |
| `..._the_trip_type_options_are_the_page_labels` | `TRIP_OPTIONS == ("單向", "來回")` |
| `..._default_fields_fill_every_field_on_the_first_load[False/True]` | 不論有沒有 `--config`，七個欄位都照參數填入（日期、兩個時間、油量 100.0 且型別是 float、來回、Snapshot on、行程描述），GPX 路徑是空字串；期限欄的 label 隨「來回」改為來回的名稱；有 `--config` 時 toggle 是 disabled（DD-CONF-9）。沒有 `start_plan`／`continue_plan`，`OUTCOME`、`SUBMITTED`、`PENDING` 都沒有，頁面沒有 Error。同一組值以 `FieldValues` 經 `app_errors` 檢查沒有錯誤 |
| `..._snapshot_off_is_set_unless_the_backend_fixes_the_switch` | v1 時 `ON` → True、`off` → False；有 `--config`（`live_routing` False）時給 `off` 仍是 True 且 disabled |
| `..._without_the_arguments_the_fields_start_as_before` | 沒給參數時各欄位是原本的初值 |
| `..._a_value_in_another_form_is_ignored_without_an_error[0–4]` | 5 組錯誤格式（如 `2026/12/16`、`2026-02-30`、全形數字、`25:00`、`17:60`、`08:00:00`、`abc`、`100.5`、`12.34`、`nan`、`-1`、`round_trip`、`來回 `、`yes`、空字串）：每個欄位都等於沒給參數時的值，沒有例外、沒有 Error、沒有規劃 |
| `..._defaults_do_not_overwrite_values_already_in_the_session` | 第一次 run 前 session 已有值時，七個欄位都保留原值 |
| `..._defaults_never_replace_what_the_rider_changed` | 騎士改出發時間、清空油量、改行程型態、關 Snapshot 後，重跑兩次都不會被預設值蓋回；沒改的期限保持預填值 |
| `..._no_session_state_default_value_warning` | 以 recorder 包住 `streamlit.elements.lib.policies.check_session_state_rules`，確認七個欄位都經過這個檢查，且每次的 `default_value` 都是 None（警告的條件不成立）；頁面文字沒有「Session State API」；沒有規劃 |
| `..._the_new_arguments_are_not_abbreviated` | `--default-fu`、`--default-trip`、`--default-snap` 都不生效 |

說明：Streamlit 1.67.0 的這個警告是 `_LOGGER.warning`，不是頁面元素，而且只在 `runtime.exists()` 時檢查；AppTest 下不一定有 runtime，所以測試直接檢查警告條件的輸入（`default_value`）而不是 log。

### 第一次完整 pytest 與修正

第一版把 parser 函式寫成 `app/main.py` 的 module-level 函式、用 `except (ValueError, KeyError): continue`。第一次完整 pytest 結果是 3 failed、17555 passed（738.58 s）：

- `tests/test_app_page.py::test_e8_the_entries_are_a_few_lines`：入口檔 top-level 只能有一個函式、body 最多 8 個 statement。
- `tests/test_app_page.py::test_e8_er2_no_input_type_is_built_in_an_except_block`：except 必須是 `except Exception:`、不綁定名稱、body 只有一個 Assign 或 Return。
- `tests/test_app_results.py::test_r41_1_the_page_test_still_passes_in_full`：以 subprocess 完整跑 `test_app_page.py`，因上面兩項而失敗。

這些是既有的結構規則，沒有修改測試；改為把 helper 放進 `main()` 內、import 也放進 `main()`，例外處理改為 `except Exception:` 加單一 assignment。修正後 `pytest -q tests/test_app_page.py tests/test_app_product_entry.py -k "e8 or d95 or d96 or ac11 or ac9 or allowed or e7 or r40_2"`：58 passed。

### Mutation check

暫時修改 `app/main.py`，跑完即改回（以 `git diff --stat` 核對已還原）：

- 拿掉 `key in st.session_state` 的條件，跑 `-k "d95 or d96"`：4 failed、16 passed。失敗的是 D-95 的兩個「不覆寫」測試與 D-96 的 `..._do_not_overwrite_values_already_in_the_session`、`..._never_replace_what_the_rider_changed`。
- 拿掉油量的 `form.fuel_is_valid` 條件，跑 `-k d96`：2 failed、12 passed（錯誤格式案例 `bad1` 的 `100.5`、`bad2` 的 `12.34`）。
- 沒做 mutation 的：Snapshot fixed 時的跳過條件。即使拿掉它，`init_defaults` 在 fixed 時每次都把 toggle 設回 True，頁面結果相同，所以測試無法區分；這個條件是為了不在 fixed 時寫入 session。

## 6. 結果

- 完整 pytest（修正後）：`.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider`（只多了不寫 `.pytest_cache` 的選項）→ **17558 passed**，0 failed（764.49 s）。比 D-95 結束時的 17544 多 14 個，就是本項新增的 14 個案例。
- contracts：`$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` → data contracts v0.3，`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 四項都是 OK，exit 0（修正前後各跑一次，結果相同）。

## 7. 未做／剩餘

- 沒有用 `streamlit run` 實際啟動 server 看畫面（派工規定只能用 AppTest）。現場報告前，請 acceptor 以 D-96 的參數啟動一次確認。啟動範例（PowerShell，設定檔沿用 D-95 的啟動）：`... -m streamlit run app/main.py -- --config <設定檔> --default-text "<文字>" --default-date 2026-12-16 --default-earliest 08:00 --default-deadline 17:00 --default-fuel 100 --default-trip-type 來回 --default-snapshot on`。
- 正式入口目前的設定若使 `live_routing` 為 False，Snapshot Mode 本來就固定 on，`--default-snapshot` 不會生效（依契約）；若 `live_routing` 為 True，則 `on` 會預填，acceptor 可在頁面上關掉。
- 參數名稱後面缺值（例如命令列最後只寫 `--default-fuel`）時，argparse 會結束 script；這與既有的 `--config`、`--default-text` 相同，不在本契約「格式不對的值」的範圍內，沒有處理。以 `-` 開頭但不是負數的值（例如 `--default-earliest -1:00`）也屬同一情況。
- 沒有 independent audit，依 policy 預設不做。
- 沒有 push 或開 PR（RB-1）。
- `DESIGN.md` §10 與 `README.md` 沒有補上這些參數的說明，因為不在派工的可修改檔案內。

## 8. 狀態

完成且依 policy 未要求 independent audit。本機 commit 的 SHA 見派工回報（commit 包含本檔，所以 SHA 無法寫進本檔）。

## 派工者紀錄（2026-12-16）

- **Binding**：結案前讀 subagent transcript，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 93}`，只有一個元素，等於有效 mapping。
- **Executor 的 commit**：`3614645`，只含 `app/main.py`、`tests/test_app_product_entry.py` 與本 worklog；message 沒有 Claude 標記。派工者讀過 `app/main.py` 的 diff：參數解析、各欄位的解析函式、只在 session 沒有值時寫入，以及 Snapshot Mode 固定時不寫入。
- **啟動**：主 session 以 `config-live5-b-20261215.json` 加上 `--default-text`（D-95）與 `--default-date 2026-12-16 --default-earliest 08:00 --default-deadline 17:00 --default-fuel 100 --default-trip-type 來回 --default-snapshot on` 在 `localhost:8772` 重新啟動；健康檢查回 `ok`，伺服器行程的命令列含全部參數（以行程清單核對，沒有讀頁面）。畫面上的預填由 acceptor 確認。
- **沒有做的**：`DESIGN.md` §10、`README.md` 的說明；independent audit（依 policy 未要求）；push、PR（RB-1）。

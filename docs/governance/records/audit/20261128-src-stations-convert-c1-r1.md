# Audit Record — W-SRC-STATIONS-CONVERT（Lightweight independent audit，R1，cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ acceptor 授權 D-15（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` §5）與 W-SRC-STATIONS 紀錄（`docs/governance/records/worklog/20261128-src-stations.md`）→ Lightweight 契約 `docs/governance/records/decisions/derivation-spec-src.md` **§12.4（W-SRC-STATIONS-CONVERT 列）**、§12.2（DD-SRC-8、DD-SRC-10）、**§13（CL-SRC-22、CL-SRC-23、CL-SRC-24、CL-SRC-27）** → 已審查結案之 SRC-6 轉換器 `src/moto_copilot/sources/stations.py`（Issue #63；`docs/governance/records/audit/issue-63-c1-r1.md`、`docs/governance/records/worklog/issue-63.md` §13–§14 TI-63-1～TI-63-4） |
| Subject | detached HEAD `f9097661a2402e8f6a0627795611bce55a2de5a4`（`f909766`）；BASE `9b31024`（`9b31024c31d89cafb43dca16ba9f48cb97aaf76d`）；**受審 commit：`8d9cca1`**（`8d9cca13aef90e151d3274ddd7bd9b4a6771ae8b`）。同區間內其他 commits（`b062429`、`4230b1d`、`f909766`：run record 更新與 #65 R1 record）不在受審範圍 |
| 受審產物 | `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`、`docs/governance/records/worklog/20261128-src-stations-convert.md` |
| Audit 種類 | **W-SRC-STATIONS-CONVERT Lightweight independent audit，R1，cycle 1**（Bindings 第 5 節；非 Spec Integration Audit） |
| 高風險類別 | **H-3**（資料來源與限制之陳述：`decision-20261117-high-risk-categories.md` §3.3 第 4 項與 §5）、**H-4**（營業時間不明維持 `null`／UNKNOWN、不預設營業：§3.4 第 3 項與 §5） |
| 角色 | `primary_reviewer`（agy） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 208（前序事件 205） |
| 日期 | 2026-11-28（`+08:00`） |

---

## 1. Assurance（Bindings §3.3、§5）

### (a) Context independence 四項 properties（治理 §2.3）

1. **Independent context**：本審查於全新 agy 對話（以 `--new-project` 啟動）中進行，未繼承 Executor 或派工者之對話歷史；僅接收 bounded pack 路徑與受審 commit 識別，所有核對均由本審查者自行讀取檔案、檢視 git 歷史與 diff、執行目標測試及獨立 Python 驗證腳本，不以 Executor worklog 的敘述或結論代替證據。
2. **Verifiable binding**：依 Bindings m8（Run 7 事件 30 生效；m9 自事件 62 生效），agy 為 preferred `primary_reviewer`（O-7）。本次派工（Run 7 事件 208）之 session 層級 binding 證據與存取紀錄由派工者於本審查回傳後依 Bindings §3.3 (3) 核對並記入 `docs/governance/records/run/run-20261127-oc1-run7.md`；本審查者對自身本次派工之 binding 證據記為 **NOT VERIFIED**（待派工者核對）。
3. **Autonomous access**：本審查於專用 detached git worktree（無 `data/`、無 `.env`、無網路）中自主讀取追蹤檔案、檢視 git 歷史與 diff、重算快照雜湊與統計計數，並執行目標測試；未存取任何 worktree 以外之 repo 檔案或原始站點檔（`../src-stations-raw/`），未執行 `experiments/` 下的任何腳本，未使用任何網路或瀏覽器工具（僅於 agy 自身的 scratch 目錄配置 pytest `--basetemp`）。
4. **Self-written record**：本 record（`docs/governance/records/audit/20261128-src-stations-convert-c1-r1.md`）由 `primary_reviewer` 親自寫入；worktree 中未修改、未暫存、未提交任何其他檔案。

### (b) Model diversity

- **Executor**（依 Run 7 事件 205、208）：`gov-executor`（`agentId = a69ab0ea3babdc0f7`），`claude-opus-5-5`／`high`；派工說明註明 Executor 之正式 binding 核對由派工者於本派工後記入 run record，不在本審查範圍。
- **Primary Reviewer**：agy，model 為 Gemini 4 Neon (Medium)，其 session 層級 binding 證據待派工者於本審查回傳後核對並記入 Run 7（事件 208 之後）。
- **結論**：**no model diversity claim（無 model diversity 主張）**——因本審查時點雙方經派工者核對之 binding 證據均尚未定案，故不主張 model diversity。

---

## 2. 審查範圍與執行的檢查

本審查不連網、不存取 `../src-stations-raw/`、不存取 `data/` 或 `.env`，僅審查已提交的快照與 worklog 證據，並於本 worktree 內以已審查之 `src/moto_copilot/sources/stations.py` 讀回快照與執行目標測試。

### 2.1 目標測試與標記檢查（前景執行）

依派工說明（Run 6 事件 35、Run 7 事件 23、41 之已知 agy sandbox 限制：完整 pytest 套件會於 agy shell 停住，且 `.venv/tmp` 的 `os.mkdir` 會拋出 `PermissionError`），本審查**未執行完整 pytest 套件**（完整套件結果由派工者另行提供於 run record），僅於前景執行指定目標測試並傳入 `-p no:cacheprovider --basetemp=<agy scratch>`：

| 檢查 | 指令 | 結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=C:\Users\yotsu\.gemini\antigravity-cli\brain\392edca5-3a65-4b9c-8dec-8042ee6eef80\scratch\pt1 tests/test_sources_stations.py tests/test_sources_fuel_val2.py` | **PASS**：`766 passed in 4.38s`（exit 0） |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=C:\Users\yotsu\.gemini\antigravity-cli\brain\392edca5-3a65-4b9c-8dec-8042ee6eef80\scratch\pt2 tests/test_sources_stations.py tests/test_sources_fuel_val2.py` | **PASS**：`766 passed in 3.54s`（exit 0；0 skipped、0 xfail、0 xpass） |
| `xfail`/`skip` 標記檢查 | `Select-String -Path tests/test_sources_stations.py,tests/test_sources_fuel_val2.py -Pattern "xfail\|skipif\|pytest\.mark\.skip\|pytest\.skip"` | **PASS**：**0** 筆命中 |

### 2.2 逐項核對（檢查項目 (1)–(6) 與 H-3／H-4 最低核對範圍）

| 項目 | 契約依據 | 證據（檔案與行號／指令輸出） | 結果 |
| --- | --- | --- | --- |
| **(1) 快照讀回、SRC-6 鍵集合與 SHA-256 重算** | §12.3、§12.4、DD-SRC-8、TI-63-4 | 以 `git show 8d9cca1:src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` 取得 committed blob 位元組：長度 **464,752 bytes**、純 LF（`has_cr: False`、`ends_lf: True`）、與 `HEAD` 相同（`blob_at_HEAD_same: True`）、重算 SHA-256 為 **`b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1`**，與 worklog §4.5（L104–105）及 Run 7 事件 208 完全一致。呼叫本 worktree 內已審查之 `stations.load_snapshot(blob)` 與 `stations.read_snapshot(path)` 均成功載入且結果相等（`load_eq_read: True`）；`stations.snapshot_to_json(snap).encode("utf-8") == blob`（`reserialized_eq_blob: True`，逐位元相同）。`format = "moto-station-snapshot/1"`、`station_snapshot_version = "cpc-6065-20261128-2564aa6a46"`（與 worklog L106–107 一致）。鍵集合精確符合 SRC-6（`stations.py` L155–160）：頂層恰 9 鍵（`attribution`, `excluded_out_of_bounds`, `excluded_service_area_unflagged`, `format`, `note`, `record_count`, `source`, `station_snapshot_version`, `stations`）、`source` 恰 8 鍵（`dataset`, `dataset_id`, `dataset_updated`, `licence`, `provider`, `raw_sha256`, `retrieved`, `url`）、全部 1,965 站均恰 6 鍵（`hours_rule`, `lat`, `lon`, `name`, `on_freeway`, `station_ref`），無任何 SRC-6 格式外欄位。 | **PASS** |
| **(2) 計數一致性與停止條件（CL-SRC-22～24、H-4）** | §12.4、CL-SRC-22～24、TI-63-1～3、H-4 | 從快照獨立重算：`record_count = 1,967`、`len(stations) = 1,965`、`excluded_out_of_bounds = 0`、`excluded_service_area_unflagged = 2`（不變式 `1965 + 0 + 2 = 1967`，`sum_ok: True`）；`on_freeway == True` 計 **18** 站（其中站名含「服務區」者 12 站，站名含「服務區」而 `on_freeway == False` 者 **0** 站）。`hours_rule` 分布：`all_day` **844**、`daily`（同日 `open < close`）**1,098**、`daily`（營業至午夜 `close == "00:00"`）**12**、`daily`（跨午夜 `open > close` 且 `close != "00:00"`）**3**、`not_operating` **0**、`null`（`None`）**8**，加總 **1,965**，與 worklog §4.1–4.4（L55–97）逐項相符。停止條件：(a) `null` 站數 **8**（依 CL-SRC-23 含 `營業中 = 3` 之 7 站與空白 1 站），佔快照站數 **0.4071%**（佔 `record_count` **0.4067%**），遠低於 20% 上限；(b) `excluded_service_area_unflagged = 2` ≤ 10 上限——兩個停止條件均不成立。執行 `stations.station_inputs(snap, date(2026, 12, 1), evidence=True)`：回傳 1,965 站、當日時段 `None` 恰為 **8** 站（H-4：UNKNOWN，絕非 OPEN）、`[]` 為 **0** 站，`EV-STATION`（`source_type: "snapshot"`, `snapshot_at: "2026-11-28T00:00:00+08:00"`, `simulated: false`）通過 `plan.validate.validate_evidence`（回傳 `[]`）。 | **PASS**（原檔中 `3` 佔 7 筆與空白佔 1 筆之細分須靠原檔確認，見第 4 節 NOT VERIFIED） |
| **(3) `source`、`attribution`、`note` 與 H-3 誠信** | §12.3 (4)、H-3、root `CLAUDE.md` | 快照 `source`：`dataset = "台灣中油公司加油站服務資訊"`、`provider = "台灣中油股份有限公司"`、`dataset_id = "data.gov.tw dataset 6065"`、`url = "https://data.gov.tw/dataset/6065"`、`licence = "政府資料開放授權條款－第1版"`、`dataset_updated = "2024-05-24"`、`retrieved = "2026-11-28"`、`raw_sha256 = "f5fc05519f5e55293c592287f0f7925dcd39e352f8c8fb0e8434b2f989c97e9d"`，與 W-SRC-STATIONS worklog §3.1、§3.3（L40–42、L65、L69）及 `stations.py` §12.3(4) 常數完全一致。`attribution` 與 `note` 如實揭露更新日期（2024-05-24）、可能已過時、不含台塑石化、不明營業時間與 `營業中 = 3` 均為 `null`／規則 2 為 UNKNOWN 不預設營業、國道欄位未以其他來源核對、未標示服務區排除且僅計數；無任何超出資料本身之宣稱，亦無違反 root `CLAUDE.md` 用語規則之字句。 | **PASS** |
| **(4) `stations.py` 版本一致與 CL-SRC-27 匯出紀錄** | CL-SRC-27、issue-63 R1 | `git diff 2d0fead 9b31024 -- src/moto_copilot/sources/stations.py` 為空；`git rev-parse` 確認 `stations.py` blob hash 於 `2d0fead`、`9b31024`、`8d9cca1`、`f909766` 皆為 `5b02e1fb4ae8cd88c82408a7ba95d0df2da98d1b`，內容 SHA-256 為 `030c06e15c62a09d797e14248205e9665e669b1ec3651b8d4b83cfbd4a7eaecd`，與 SRC-6 R1（`issue-63-c1-r1.md` §2.1 L35）逐位元相同。`git rev-parse 9b31024:src` 為 `27cf1b8f724789f4bf2b6bc5fa15ceaa55ae525d`，與 worklog §3.1–3.2（L32、L41）一致。Worklog §3.2（L40–44）明確記錄以 `git -c core.autocrlf=false archive 9b31024 src` 匯出、`src` tree 雜湊、以及載入之 19 個 `moto_copilot` 模組 `__file__` 均位於匯出內（匯出外 0 個）。 | **PASS**（scratchpad 執行期 `__file__` 載入路徑見第 4 節 NOT VERIFIED） |
| **(5) 僅含公開站點資料、無私有資料／憑證與 worklog 僅記計數** | D-15、DD-SRC-10、CL-SRC-24 (2)、RB-7 | 快照僅含 SRC-6 定義之公開站點 6 欄；全部 1,965 站座標落於 `lat ∈ [21.9439754274, 26.1598]`、`lon ∈ [118.2407, 121.989]`（皆在台灣範圍 `[21.8, 26.5] × [118.0, 122.2]` 內，無站點以外座標）；正規表示式掃描快照全文對 `sk-ant-`、`CWA-`、`data/private`、`data/bmw`、`.gpx`、`.fit`、`.env` 均為 **0** 筆。Worklog（`8d9cca1` blob 長度 17,157 bytes，SHA-256 `bc1b23ee99df4a1f151f8ead3c388879c08799eb031925c138f7c7b80b2ac849`，與 Run 7 事件 208 相符）僅記計數：比對快照全部 1,965 個 `station_ref` 為 **0** 命中；比對長度 ≥ 3 之站名為 **0** 命中（長度 ≤ 2 僅子字串 `'立新'` 出現於 L48「只建立新檔」，非站名）；座標格式（`2[1-6].\d{3,}`／`11[89].\d{3,}`／`12[0-2].\d{3,}`）為 **0** 命中，亦無地址或電話。私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 筆數為 **0**。 | **PASS** |
| **(6) 受審 commit 邊界、無程式修改、FM-6 不變與 CL-SRC-1 測試** | §12.4、CL-SRC-1、DD-SRC-9、FM-6 | `git show --stat --name-status 8d9cca1` 確認受審 commit 僅新增 2 個檔：`A docs/governance/records/worklog/20261128-src-stations-convert.md` 與 `A src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`；`git diff --name-status 9b31024..f909766 -- src tests` 亦僅有 `A src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（無任何程式或測試修改）。FM-6 核對：`manifest_violations(fm) == []`、`code_fingerprint(Path(".")) == fm["code"]["files"]`（16/16 完全相符）、`experiments/e1_lite/ANALYSIS_PLAN.md` 規則 T 雜湊相符、`FM-20261120-01.json` 規則 T 雜湊 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`。CL-SRC-1 之 `sources/` 檔案集合測試（`tests/test_sources_fuel_val2.py` L1379–1387，只檢查 `sources/*.py`）已於 §2.1 `766 passed` 中通過。 | **PASS** |

---

## 3. Findings

### Blocking findings

無（0 項）。

### Non-blocking findings

| ID | Severity / Blocking | 證據與契約依據 | 說明與所需處置 | Disposition & Owner |
| --- | --- | --- | --- | --- |
| **NB-1** | Low / **non-blocking** | `docs/governance/records/worklog/20261128-src-stations-convert.md` L6、L154–156；契約：`docs/governance/records/decisions/decision-20261117-high-risk-categories.md` §4 第 1 項（「Lightweight。Executor 在 worklog 開始時，對 H-1～H-4 逐項記錄『涉及／不涉及』與依據；結案前以最終 diff 重新判定」） | Worklog 未依 §4 第 1 項逐項記錄 H-1～H-4 的涉及／不涉及判定，並於 L6、§8 記為「完成且依 policy 未要求 independent audit」。本項屬紀錄程序疏漏，不影響快照正確性或安全性，且派工者已於 Run 7 事件 208 主動依先例派發本次涵蓋 H-3、H-4 之 independent audit。不需重改 worklog。 | **Disposition**：Accepted as superseded by Run 7 事件 208 與本 audit record（不需修正）。**Owner**：Orchestrator |

---

## 4. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy 派工（Run 7 事件 208）之 session 層級 binding 證據與存取紀錄核對 | 依 Bindings §3.3 (3) 與派工說明，由派工者於本審查回傳後核對並記入 run record | Orchestrator（派工者） |
| Executor（`a69ab0ea3babdc0f7`）全程之 binding 核對 | 依派工說明，由派工者於本派工後記入 run record，不在本次審查範圍 | Orchestrator（派工者） |
| 完整 pytest 測試套件（full suite） | 依派工說明（Run 6 事件 35、Run 7 事件 23、41 觀測到完整套件於 agy shell 會停住，且 `.venv/tmp` `os.mkdir` 拋出 `PermissionError`），本審查未執行完整套件，僅於前景執行目標測試（`766 passed`）；完整套件結果由派工者另行提供於 run record | Orchestrator（派工者） |
| Repo 外原始檔（`../src-stations-raw/stations-6065.json`）與 Executor scratchpad（`convert.py`、`write-run.txt`、執行期 19 個 `moto_copilot` 模組之 `__file__` 載入位置） | 位於本 worktree 之外，屬硬性禁止存取範圍；無法由本審查者重算原始檔 SHA-256、直接驗證原檔中 `null`（8 站）拆為 `營業中 = 3`（7 站）與空白（1 站）及被排除 2 筆服務區原始欄位，亦無法直接檢視 scratchpad 腳本與執行期 `__file__` 輸出（已核對快照本身與 worklog §3.2、§4 之內部一致性及 `stations.py` 之版本） | Orchestrator／acceptor |
| 資料集外部語義與現況：`營業中` 值 `3` 於官方文件之定義、`license` 代碼 `1` 對應條款名稱、2 筆未標示服務區實際是否位於國道、原檔 1,967 筆與 metadata 1,964 筆差異、資料集更新日期 2024-05-24 後之現況正確性 | 本審查禁止連網且無原始檔存取；worklog 末節與快照 `note` 均已如實標示限制與未驗證狀態（與 SRC-6 R1 `issue-63-c1-r1.md` §6 一致） | Design Authority（若日後需查證） |

Verdict: PASS

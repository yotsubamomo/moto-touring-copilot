# Decision record — #23 的 Q-DA-23-1（CL-E1-24：`pace-geometry` 以重建的列綁定凍結的衍生列）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue23-qda`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；同一 DA 續派；有效 mapping 依 Bindings 第 3.1 節為預設 mapping；binding 由派工者依第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3` 事件 61、62：#23（E1-7）R1 `docs/governance/records/audit/issue-23-c1-r1.md`（Codex，`Verdict: BLOCKING`）第 2 節的 routing signal **Q-DA-23-1**，對應 Executor 的 C-23-4（worklog `docs/governance/records/worklog/issue-23.md`）（治理 §2.4、§4.2） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。裁決是 clarification（治理 §5.3 第 2 類）：CL-E1-24，同日追加到 `derivation-spec-e1.md` 第 13 節末；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `7d42601`；#23 實作 commit `f9985cc`（`experiments/e1_lite/run_e1.py`、`tests/test_e1_run.py`）。本 DA 唯讀 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5、§4.2、§5.3；Bindings m3 第 3.2 節 E-DA (D1)、(D2)、第 7 節；OC-1 §2.1 第 5 項、§3.1（AB-10）、§4.2；`derivation-spec-e1.md` AP-4、AP-6、AP-8、RE-6～RE-8、FM-6、FM-8、「取代與作廢」、IS-1、DD-E1-2、DD-E1-5、第 6.7 節、第 7 節（AB-10 NFR1 的分配）、第 8.1 節、第 13 節 CL-E1-8、CL-E1-21；`decision-20261119-issue22-qda.md`（CL-E1-21 第 4 節、R-23-17）；`DESIGN.md` §5 契約 1、§6.2「參數的來源與凍結」 |

## 0. 結論摘要

| 項目 | 內容 |
| --- | --- |
| E-DA | (D1)、(D2) 都不成立（第 2 節）。沒有 escalation |
| 裁決 | **CL-E1-24：現有的來源保證對 E1-7 不足。** `pace-geometry` 每開啟一趟配速行程 GPX，就以同一次讀取的點、凍結的 `IngestParams()` 與 `ingest` 重建流程相同的呼叫重建該趟的衍生列，轉成公開版，與 `verify_freeze` 回傳的凍結列逐列比對，必須完全相等（不設容許誤差）。任何一趟不相等，就在寫出幾何檔之前拒絕，不留下任何輸出。幾何、熟悉度與路段都只由通過比對的那一次讀取產生。幾何檔不需要新增 provenance 欄位 |
| **#23 是否需要修改** | **要修改**：R-23-19～R-23-21。可以修改的檔案只有 `experiments/e1_lite/run_e1.py`、`tests/test_e1_run.py`、worklog `docs/governance/records/worklog/issue-23.md`；不修改 E1-1～E1-6 或任何既有模組 |
| CL-E1-21 第 (2) 項（E1-6） | 不變（第 3.4 節說明 E1-6 與 E1-7 為什麼不同） |
| R1-23-01、R1-23-02 | 沒有契約問題，由 #23 Executor 依 R1 的 required fix 修正（第 5 節）。第 5 節只確認 R1 對 R-23-17 的讀法與本 DA 的原意一致，沒有新增要求 |
| SIA | 第 6 節 |
| Accepted 語義／boundary／acceptor | 不改變；在 OC-1 boundary 內；不需要 acceptor（真實資料上的比對結果 NOT VERIFIED，屬 W-E1-RUN） |

## 1. 已核對的事實

1. **R1 的 Q-DA-23-1**（audit record 第 2 節）：`pace-geometry` 由當下的配速行程 GPX 產生幾何（`run_e1.py` 第 570～591 行）；`report` 的留一趟用凍結的列（第 936 行）。現有檢查綁定了 `trip_ids`、角色與 `ingest_version`，沒有綁 GPX 的內容。R1 把它列為 non-blocking 的 routing signal，不自行增列需求。
2. **幾何檔被用在哪裡**（`run_e1.py` 第 925～964 行，只讀）：
   - `pace_familiarity` 取自幾何檔，用來把留一趟的結果分層（AP-8、AP-6 的熟悉度分層）；`pace_loo` 由 `verified.derived_rows`（凍結的列）計算。
   - 配速行程的路線引擎欄位（`_segment_comparisons("pace_loo", …)`）的實際時間，是幾何檔中 RE-6 子軌跡的列（`geometry.segment_rows`：由 GPX 的點經 `build_rows`），M1 的預測則用凍結列的留一趟折。
   - 所以 GPX 在凍結之後若改變，結果表中的熟悉度分層與路線引擎欄位的實際時間，可能與留一趟所用的凍結列描述不同的資料。
3. **凍結的列是怎麼來的**（`src/moto_copilot/ingest/__main__.py` 第 209～247 行，只讀）：對每一趟 `pace` 項目 `read_gpx(gpx_dir / source_file)`，再 `build_rows(points, trip_id=…, trip_role="pace", route_id=trip.get("route_id"), params=IngestParams())`，寫出私有版衍生路段表；E1-3 以 `to_public` 寫出公開版（DD-E1-5）。`pace-geometry` 已經以 `ingest` 的 `load_manifest`、`select_pace_trips`、`check_pace_entries` 取得同一組項目（`_pace_entries`，第 509～524 行），也以 `read_gpx` 開啟同一批檔案。
4. **重現性的前提已經被既有核對保證**：`IngestParams().ingest_version` 等於凍結清單（IS-2 的同一檢查，`_check_ingest_version`）；FM-6 的程式指紋涵蓋 `src/moto_copilot/ingest/` 全部 `.py`；FM-8 綁定凍結列的位元組。所以同一份 GPX 內容與同一個 `route_id`，在同一環境以同一個程式重建，必然得到相同的列。E1-6 的 AC(1) 已在合成資料上示範同一性質（保留行程的列等於對同一 GPX 呼叫 `build_rows` 的結果）。
5. **AB-10 NFR1 對本 Spec 的分配**（SPEC-E1 第 7 節）：「E1 結果表中的每個數字可追溯到凍結清單、封存資料與快照代號」。`DESIGN.md` §6.2：參數與研究資料凍結之後才評估。
6. **CL-E1-21 第 (2) 項**只裁決 E1-6，明寫「E1-7 `pace-geometry` 的同類情形不在本列，需要時 route 至 DA」。
7. 真實 GPX 在凍結後是否變動、真實環境的浮點結果是否與凍結時相同：**NOT VERIFIED**（RB-7，W-E1-RUN，acceptor）。本 DA 沒有讀取任何行程。

## 2. E-DA 判定（先做）

- **(D2) 不成立。** 本 DA 對 E1-7 的這個問題沒有先前的決定：CL-E1-21 第 (2) 項明文把 E1-7 排除在外（第 1 節第 6 項）。R1 沒有推翻或爭議 CL-E1-21，也沒有爭議本 DA 的任何其他決定；它指出條文沒有涵蓋的情形，請求裁決。
- **(D1) 不成立。** 候選：(i) 不核對，維持現有的來源保證；(ii) 只核對 GPX 檔案的位元組雜湊；(iii) 以重建的列與凍結列比對。後果確實不同，但證據足以裁決為 (iii)：
  - (i) 使結果表中的兩類數字（熟悉度分層、配速行程路線引擎欄位的實際時間）無法追溯到凍結清單，與 AB-10 NFR1 的分配（第 1 節第 5 項）不一致。
  - (ii) 需要凍結清單記錄每趟 GPX 的雜湊：FM-3 是封閉集合（`format` 1），沒有這個欄位；E1-2、E1-3 已結案，加入會改變凍結清單的格式。而且它綁定的是位元組而不是內容，換行或中繼資料的改變也會誤拒。
  - (iii) 只用既有的函式與已凍結的資料：IngestParams、FM-6、FM-8 已保證重建可以重現（第 1 節第 4 項），不需要修改任何已結案的模組或凍結清單的格式。比對失敗發生在讀取任何保留行程之前；配速行程不是被封存的資料，失敗可以補救（第 3.3 節）。
  - 剩下的子問題（比對的對象、時點、容許誤差、provenance）都由「可追溯到凍結清單」機械推出，不是後果實質不同而證據不足的選擇。

## 3. 裁決（CL-E1-24）

### 3.1 比對什麼

1. **對象**：研究用配速表 `trip_ids` 的每一趟（也就是 `pace-geometry` 開啟的全部配速行程）。
2. **重建**：以該趟 GPX 的同一次讀取（`read_gpx` 的點）呼叫 `build_rows(points, trip_id=<該趟>, trip_role="pace", route_id=<行程對照表的 route_id>, params=IngestParams())`，與 `ingest` 重建流程的呼叫相同（第 1 節第 3 項），再以 `to_public` 轉成公開版。
3. **比較**：與 `verify_freeze` 回傳的凍結列中 `trip_id` 為該趟的列（依凍結檔中的順序）逐列、逐欄比較，必須**完全相等**：
   - 列數相同，每一欄的值相同，不設數值容許誤差。
   - 型別的正規化屬 HOW，例如以 E1-2 的嚴格 JSON 往返後再比，避免 tuple 與 list 之別。
   - 不得只比列數、只比部分欄位或只比加總。
4. **同一次讀取**：每一趟 GPX 在一次 `pace-geometry` 中只開啟一次。比對所用的點，就是之後產生 `trimmed_track`、熟悉度、路段與 RE-6 子軌跡列所用的點；不得再開一次檔產生幾何。
5. 行程對照表的 `route_id` 在凍結後若改變，比對同樣不相等。這是預期的行為：凍結列帶的是凍結時的 `route_id`。

### 3.2 何時拒絕與失敗時的處理

1. **時點**：全部配速行程都讀取並比對完成之後，在計算任何要寫出的內容、寫出幾何檔之前（比對可以逐趟進行，但第一個不相等就停止）。這是開啟 GPX 之後的拒絕，階段屬「已開啟配速行程 GPX」（`run_e1.py` 現行的 `pace_opened`），不涉及保留行程。
2. **處理**：不寫出幾何檔或任何其他輸出，不自動重試，不以容許誤差放行，不改用當下 GPX 的結果、也不略過不相等的趟。狀態陳述依 H-3 如實寫明：在開啟配速行程 GPX 之後拒絕、沒有寫出幾何檔、原因是重建的列與凍結的列不一致。訊息可以寫不一致的趟數，不寫 `trip_id`、檔名、路徑或任何值。
3. **之後怎麼辦**（不是程式的行為）：
   - 配速行程沒有被封存，查明原因與再次執行屬真實執行的 work item（W-E1-RUN，acceptor 的指示）。
   - 若需要以新的資料重新凍結，只能在讀取任何保留行程之前，依「取代與作廢」由 DA 以 decision record 處理；讀取保留行程之後，屬 contract change（與 AR-22-3 同一原則）。

### 3.3 Provenance

幾何檔**不需要**新增欄位。理由：幾何檔已記錄 `manifest_id` 與凍結清單的雜湊，`report` 核對它（R-23-1）；FM-6 的程式指紋涵蓋 `run_e1.py`，所以在凍結的程式下產生的任何幾何檔都經過了這項比對。比對通過是產生幾何檔的前提，不是幾何檔的屬性。Executor 若加入說明性的欄位，不得含 `trip_id` 以外的私有值；也不是必要的。

### 3.4 與 CL-E1-21 第 (2) 項（E1-6）的差異

CL-E1-21 第 (2) 項不變。兩者不同的理由：

| 面向 | E1-6 的參考軌跡 | E1-7 `pace-geometry` |
| --- | --- | --- |
| 產出的用途 | 只決定保留行程的熟悉度標籤；保留行程路段的實際時間來自保留行程自己的 GPX，沒有凍結列可比 | 熟悉度分層套在凍結列的留一趟上；配速行程路線引擎欄位的實際時間與凍結列的 M1 預測並列——兩類數字都要可追溯到凍結清單（AB-10 NFR1） |
| 比對失敗的時點 | 解封當天、開啟保留行程之前 | 凍結之後、讀取任何保留行程之前（分析計畫的順序是先配速行程），仍可依「取代與作廢」補救 |
| 間接的保證 | E1-6 的參考 GPX 與 `pace-geometry` 開啟的是同一批檔案；`pace-geometry` 通過比對後，若真實執行時這些檔案不再改動，E1-6 的參考軌跡也就與凍結列一致。這是 W-E1-RUN 的執行條件（acceptor 的指示中保持 GPX 目錄不變），不是 E1-6 的新要求 | — |

## 4. 對 #23 的要求

- **R-23-19（行為）。** `pace-geometry` 依 CL-E1-24 第 3.1、3.2 節進行比對。重建只使用 `ingest` 的既有函式（`build_rows`、`to_public`、`IngestParams`；DD-E1-2）；配速行程仍只經 `load_manifest`、`select_pace_trips`、`check_pace_entries` 選取與檢查（IS-1）。模組說明與 `pace-geometry` 的說明寫明這項比對，以及它的意義：幾何與凍結的衍生列來自同一份資料。說明中不得宣稱比對驗證了 GPX 的真實性或熟悉度的效度。
- **R-23-20（測試）。** 只用合成資料：
  - (a) E1-7 AC(1) 的端到端合成流程（ingest 重建 → E1-3 → `pace-geometry`）通過比對。不得以替身略過比對；SE1-AC2 要求每一個環節都真的經過。
  - (b) 凍結之後，把一趟配速行程 GPX 的某一點的時間或位置改變、檔名不變：`pace-geometry` 拒絕。斷言幾何檔不存在、輸出目錄沒有新檔、狀態是開啟配速行程之後的拒絕、CLI 的訊息不含 `trip_id`、檔名或值。
  - (c) 行程對照表中一趟配速行程的 `route_id` 在凍結後改變（仍通過 `ingest` 的檢查）：同樣拒絕。
  - (d) 只改變不影響衍生列的位元組（例如 GPX 中的空白或換行）：比對通過，證明綁定的是內容而不是位元組。
  - (e) 以 spy 證明每一趟 GPX 只被 `read_gpx` 開啟一次，而且幾何所用的點就是比對所用的點。
- **R-23-21（紀錄與突變）。** Worklog：
  - C-23-4 標為已裁決（CL-E1-24），E-2 的表加入 R-23-19、R-23-20 的測試。
  - E-6 的突變至少加入：去掉比對；只比列數；比對時允許容許誤差；比對後重新開檔產生幾何；不相等時仍寫出幾何檔。每一種都要被測試抓到。
  - E-1 重跑全套 pytest。
- **可以修改的檔案**：`experiments/e1_lite/run_e1.py`、`tests/test_e1_run.py`、`docs/governance/records/worklog/issue-23.md`。不修改 E1-1～E1-6（`ANALYSIS_PLAN.md`、`freeze_manifest.py`、`freeze.py`、`metrics.py`、`geometry.py`、`holdout_eval.py`）、`src/moto_copilot/` 的任何模組或既有測試檔。R-23-19～R-23-21 與 R1-23-01、R1-23-02 的修正可以在同一次 targeted correction 中進行。

## 5. R1-23-01、R1-23-02：沒有契約問題

- **R1-23-01。** R-23-17（`decision-20261119-issue22-qda.md` 第 5.1 節）寫「E1-7 的任何子命令都不寫入、不刪除、不移動封存目錄中的檔案」，本 DA 的原意就是 R1 的讀法：適用於全部四個子命令，涵蓋它們寫出的每一個檔案與目錄，包括 `fetch-engine-times` 的快照目錄與時間檔、`pace-geometry` 的幾何檔，以及子目錄與解析後的別名。不以「收到封存檔參數才適用」縮小。辨識封存目錄所需的介面與檢查屬 HOW，例如要求每個子命令接受封存目錄，或辨認 E1-6 的四個固定名稱（CL-E1-22 第 4 項）；本 record 不指定。沒有新的契約要求。
- **R1-23-02。** 狀態陳述必須符合實際 evidence（高風險類別 record 第 5 節，H-3）。CL-E1-22 的暫存名稱與 `os.link` 發布只對 E1-6 寫定，E1-7 依序寫出不是缺陷；R1 也沒有要求 atomic 發布、回滾或修改 E1-2，本 DA 同意。CL-E1-24 第 3.2 節第 2 項的陳述同樣適用 R1-23-02 的原則。沒有新的契約要求。

## 6. SIA

- **SE1-AC2**：E1-7 AC(1) 的端到端合成整合實際經過 CL-E1-24 的比對。
- **SE1-AC4**（一致性）：配速行程的熟悉度分層與路線引擎欄位的實際時間，與留一趟所用的凍結列來自同一份資料（R-23-20 (a)～(e)）。
- **AB-10 NFR1**：配速行程這兩類數字經 CL-E1-24 可追溯到凍結清單。
- SIA 不得把真實 GPX 上的比對結果記為已驗證（**NOT VERIFIED**，W-E1-RUN，acceptor），也不得把比對描述為對 GPX 真實性或熟悉度效度的驗證。

## 7. 是否改變 accepted 語義；boundary；acceptor

- **是否改變 accepted 語義：否。** CL-E1-24 是 AB-10 NFR1 對本 Spec 的分配與 `DESIGN.md` §6.2「凍結後才評估」在 E1-7 `pace-geometry` 上的適用。它只使用既有的函式與已凍結的資料，不改變凍結清單的格式（FM-3），不修改已結案的 E1-1～E1-6，不改變 AP-1～AP-13、RE-1～RE-9 的任何分析內容，也不改變 CL-E1-21。屬治理 §5.3 第 2 類。沒有新增 Must，沒有修改 OC-1 Acceptance Boundary。
- **在 OC-1 boundary 內**：OC-1 §2.1 第 5 項的 E1 Lite 程式；只用合成資料，不涉及私有資料、網路或付費。
- **不需要 acceptor。** 真實執行時比對是否通過、不通過時如何處置，屬既有的 W-E1-RUN 與 A-7（acceptor）；本 record 沒有新增 acceptor 事項，也沒有授權任何真實執行。
- **Escalation：沒有**（第 2 節）。

## 8. 受影響的 work items

| 項目 | 內容 | Owner |
| --- | --- | --- |
| #23 | R-23-19～R-23-21（與 R1-23-01、R1-23-02 的修正同一次 targeted correction）；之後 R2 | Orchestrator；#23 Executor |
| #17～#22 | 沒有影響；CL-E1-21 第 (2) 項不變 | — |
| W-E1-RUN | 真實執行時保持 GPX 目錄在 `pace-geometry` 與 E1-6 之間不變（第 3.4 節）；比對結果 NOT VERIFIED | acceptor |
| SPEC-E1 SIA | pack 加入本 record；第 6 節 | Orchestrator；SIA reviewer |

既有 evidence：#23 中 R-23-1～R-23-18 與 AC(1)～(7) 的測試證據不因本 record 失效；AC(1) 的端到端測試要在比對加入後重新通過（R-23-20 (a)）。

## 9. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue23-qda.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續十）」：CL-E1-24；既有文字沒有改動 |

讀過：
- `docs/governance/records/audit/issue-23-c1-r1.md` 第 2、7、8 節；
- worklog `issue-23.md` 的 C-23-4～C-23-7；
- `experiments/e1_lite/run_e1.py` 第 509～600、925～964 行（`_pace_entries`、`_segments`、`_pace_geometry`、`report` 的留一趟與路線引擎欄位）；
- `experiments/e1_lite/geometry.py` 的 `segment_rows`；`src/moto_copilot/ingest/__main__.py` 第 209～256 行；
- 本 DA 的 `decision-20261119-issue22-qda.md`（CL-E1-21、R-23-17）與 `derivation-spec-e1.md` 第 7 節、第 13 節。

執行：`git log --oneline -5`（HEAD `7d42601`）；以上檔案的 `grep`／`sed`／`awk` 閱讀，路徑都在 `docs/`、`experiments/`、`src/` 下。

沒有讀取、列出或搜尋 `data/`，沒有使用 `git status --ignored`，沒有執行 `experiments/` 下任何腳本，沒有執行 pytest，沒有讀 `.env`，沒有網路請求，沒有碰 GitHub。沒有修改實作、測試、worklog、audit／run record、`DESIGN.md` 或 `docs/spec/`，沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1）。

Decision: Q-DA-23-1——E-DA 不成立（CL-E1-21 第 (2) 項明文不涵蓋 E1-7，沒有先前的決定被爭議；證據足以裁決）；CL-E1-24：現有來源保證對 E1-7 不足。`pace-geometry` 以每趟 GPX 的同一次讀取、凍結的 `IngestParams()` 與 `ingest` 重建流程相同的呼叫重建衍生列，轉成公開版，與 `verify_freeze` 的凍結列逐列完全相等（不設容許誤差），否則在開啟配速行程之後、寫出任何輸出之前拒絕並如實陳述。幾何只由通過比對的同一次讀取產生；幾何檔不需新增 provenance。CL-E1-21 第 (2) 項（E1-6）不變。**#23 要修改**：R-23-19～R-23-21，只改 `run_e1.py`、`tests/test_e1_run.py`、worklog。R1-23-01、R1-23-02 沒有契約問題（R1 對 R-23-17 的讀法即本 DA 原意），由 Executor 依 R1 修正。不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有 escalation。

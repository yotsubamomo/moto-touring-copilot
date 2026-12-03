# Derivation record — SPEC-ING：歷史 GPX 的上傳、行程清單的合併與去重複、Profile 更新（G-ING）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-ing`（v1，2026-12-03） |
| Spec | **SPEC-ING v1**＝第 2 節引用的既有段落＋第 5 節的 DA 決定＋第 6 節的 Tickets ING-1～ING-3＋第 7 節的 Lightweight 項目＋第 9 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 325）；`derivation-oc1-remaining.md` 第 3 節順序中與 SPEC-KB 並行的第二項（F2） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受） |
| 程式基線 | HEAD `fa6525f`（`.py` 與程式基線 `d5f157b` 相同；`src/moto_copilot/history/` 不存在。KB-1 的 Executor 在同一個 checkout 並行，它未提交的 `kb/` 不屬本基線） |
| Lane | **Formal**（ING-1～ING-3；第 3 節）；W-ING-SEED 是 **Lightweight**（第 7 節） |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義。新程式放在新的套件 `src/moto_copilot/history/`，**重用** `ingest` 的 GPX 讀取、清理、裁切與切段，`pace` 的配速表建立與版本選取，`app/mtc_app/backend.py` 的涵蓋度摘要（BE-4）；**不修改** FM-6 的 16 個檔，也不在 `ingest/`、`pace/`、`contracts/`、`experiments/e1_lite/` 新增 `.py`（E1 的程式指紋不變，D-39）。去重複以檔案位元組的 SHA-256 **或** 軌跡點序列的 SHA-256 判定；行程清單保留既有 `trip_id`、新檔接續編號；與保留行程或被排除行程內容相同的檔案略過。三張 Ticket 只用合成資料就能完成，**implementation-ready（Issue 建立後）**；SPEC-ING 的 phase acceptance 預定 12/8，之後 **AB-3 可以判定**。真實資料只在 W-ING-SEED 使用，需要 acceptor 回答 Q-ING-1、Q-ING-2（RB-7，D-19 不適用）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 AB-3：「FR2：歷史 GPX 多檔上傳、合併去重複、Profile 更新、涵蓋度摘要；資料不足時 UNKNOWN 並說明」；證據「derived Spec 的 AC 與測試；測試只用合成 GPX」。
- OC-1 AB-8（FR7 的 Profile 區）、AB-10（NFR2 私有資料不進版控、不送第三方；NFR4 資料缺漏時 UNKNOWN）、AB-13；AB-1 的間接依賴（W-LIVE-2 的配速由本 Spec 的程式提供）。
- OC-1 §2.3（RB-7：讀取 `data/` 只限明確路徑；保留行程在凍結前不得讀取；測試只用合成資料）、§4.2。
- `DESIGN.md` §2.1 FR2（多檔、可之後再加、合併並以內容去重複、重建個人配速表、涵蓋度摘要、不設最少檔數、資料不足時 UNKNOWN）、§2.2 NFR2、NFR4、§2.3「GPX 與 Profile」列、§5「資料處理流程（GPX）」第 5、6 項與「凍結之前不產生保留行程的列」、§6.1（配速表的建立規則，暫行的最低路段數 30）、§9.1 `ingest` 與 `app/` 列。
- acceptor 的決定：D-4（授權 G-ING 以明確路徑讀非保留行程；明確路徑由 DA 列出、acceptor 確認）、D-39（12/12 功能截止；E1、E2 的凍結檔不修改）、D-19（委任的範圍與例外）。

## 2. Spec 的內容（引用）

- SPEC-001 第 2 節 `trip_id` 列（行程清單是 `trip_id` 的唯一來源；新上傳的歷史 GPX 以內容去重複後接續編號；已指定的 `trip_id` 不變動）、第 6 節（重建的配速表是 `local_derived`）。
- `docs/ui/UI_CR01_DELTA.md` §3（Profile 區：§3.1 位置、§3.2 內容與合併的規則、§3.3 資料少時的說法、§3.4 隱私、§3.5 和規劃結果的關係）與 §11.1 的 CR-P1～CR-P6。
- SPEC-B1：`ingest`（`read_gpx`、`build_rows`、`to_public`、`IngestParams`；CL-B1-3 的停等事件）、`ingest/__main__.py` 的 `load_manifest`、`select_pace_trips`、`check_pace_entries`（CL-B1-11 的開檔前檢查）、`pace`（`create_pace_table`、`latest_user_pace_table`、`load_pace_table`、`build_pace_table`；CL-B1-4 第 9、10 項）。
- SPEC-RTE：RS-1（`compute_ridden_share` 的軌跡輸入）、TI-RTE-ING-1、TI-RTE-ING-2（`decision-20261119-issue26-qda-escalated.md` 第 7 節）。
- SPEC-PLN：`planner/types.py` 的 `PaceInputs`（PD-INJ：表頭、類別、行程的軌跡）。
- SPEC-APP：BE-1、BE-4（`ProfileSummary`、`profile_summary_from`）、PF-1～PF-5、SS-2、SS-5、SS-7、ER-1、PG-5、CL-APP-1、CL-APP-13、CL-APP-20；TI-APP-ING-1、TI-APP-ERR-2、TI-APP-PAGEDOC-1、R-39-CONF-1（`decision-20261126-spec-app-phase-acceptance.md` 第 6 節）。
- `decision-20261118-issue12-ui0.md` §3.3（真實檔名不得出現在截圖、Demo、README、evidence 與紀錄；app 不得另外列出檔名清單）、§4.4（上傳資料的保存契約由整合 Spec 定義；不得宣稱「不寫入磁碟」「只留在記憶體」；部署到騎士電腦以外的主機是 boundary 問題）。
- `decision-20261118-issue9-qda1.md` CL-B1-11 第 4 項的殘餘（內容相同、名稱不同的檔案；非 `pace` 端的別名）與 A-1；first-run derivation 的 G-ING (1)～(3) 與 A-4。
- UI-0 Skeleton 中已經 acceptor UI Delta Review 的上傳畫面文字（`app/ui0_texts.py` 的 `UPLOAD_NONE_SELECTED`、`STALE_TEMPLATE`；`app/ui0_scenarios.py` 的 `PROFILE_UPDATE_STEPS`；`app/ui0_mock_app.py` 第 220～245 行處理結果的句型）。

**不屬於本 Spec**（SIA 不得記為已涵蓋）：正式入口設定保存位置、把 `ProductBackend` 接上本 Spec 的保存區並由它提供 `PaceInputs`（SPEC-CONF 的 CONF-1，TI-ING-CONF）；以騎士的真實 GPX 建立保存區（W-ING-SEED）；AB-1 的實際執行（W-LIVE-2）；`DESIGN.md`、`README.md` 的同步（SPEC-DOC v3）；刪除已上傳的行程（FR2 沒有要求，TI-ING-DELETE）；目標路線 GPX 的介面上傳（Should）。

## 3. Lane determination

**Formal。** 三個 execution units 有依賴（ING-1 → ING-2 → ING-3）；建立其他工作將依賴的新設計基線：保存區（行程清單、去重複的鍵、配速表與衍生路段表的保存）的格式與不變條件、`AppBackend` 的新方法、配速與軌跡的提供介面（SPEC-CONF、W-LIVE-2 都依賴它）（Bindings 第 4 節；治理 §3.6-B、C）。W-ING-SEED 是以已審查的程式對真實資料執行一次，契約清楚、一次完成，屬 Lightweight；它涉及 H-2、H-3，依高風險類別 record 第 5 節必須 independent audit。

## 4. Boundary determination

1. **在 OC-1 boundary 內。** FR2 是 `DESIGN.md` §9.1 的 Must（`ingest` 與 `app/` 列）、AB-3 的既有內容。不新增 Must、不恢復 Scope Reduction（不訓練分位數模型、不處理 279 趟、`ETA_safe` 不是 P90）。
2. **模組位置。** `DESIGN.md` §9.1 把「清單合併與去重複」對到 `ingest/`；`ingest/` 屬 FM-6，新增 `.py` 會改變 FM-20261120-01 的程式指紋鍵集合（FG-8；`decision-20261119-issue18-qda1-escalated.md` 第 246 行），D-39 不允許。所以新程式放在 `src/moto_copilot/history/`，只**匯入** `ingest` 與 `pace` 的既有函式。這是實作位置，不改變 FR2 的語義；`DESIGN.md` §9.1 的對照由 SPEC-DOC v3 更新（TI-ING-DOC）。
3. **E2 的凍結。** 新套件使 E2 凍結清單 EF-6 的程式鍵集合在 HEAD 上不同（與 `derivation-spec-kb.md` 的 TI-KB-E2-VERIFY 相同性質）；E2 的重現以凍結 commit 為準（D-39）。本 Spec 不修改 E2 凍結的任何檔。
4. **保留行程。** 研究凍結（FM-20261120-01，2026-11-20）與 E1 的正式執行（W-E1-RUN，保留行程依計畫讀了唯一一次）都已完成。本 Spec 的程式**不開啟、不雜湊、不 stat** 行程清單中非 `pace` 的項目（沿用 CL-B1-11）；它們的內容雜湊只能由呼叫者提供。取得真實的雜湊需要再讀那 5 個檔，屬 RB-7(2) 與 D-4「最後讀一次」的範圍，**required authority = acceptor**（Q-ING-1）。合成資料的測試不需要任何授權。
5. **上傳的私有資料**（H-2，`decision-20261118-issue12-ui0.md` §4.4）：保存契約由 DD-ING-8 寫定；保存區的實際位置由 acceptor 確認（Q-ING-2）。**部署只限騎士自己的電腦**；部署到其他主機會使上傳的 GPX 離開本機，超出 NFR2，屆時依治理 §1.2 fail closed 至 acceptor。
6. **能確立 boundary。** acceptor 的事項只在真實資料的讀取與保存位置（Q-ING-1、Q-ING-2），不擋 ING-1～ING-3。

## 5. DA 決定（SPEC-ING 的一部分）

| ID | 決定 |
| --- | --- |
| DD-ING-1 | **模組與匯入。** 新增 `src/moto_copilot/history/`：`__init__.py`（只有模組說明與空的 `__all__`，不匯入子模組）、`reading.py`、`ledger.py`（ING-1）、`store.py`、`__main__.py`（ING-2）。`history` 只匯入標準函式庫、`moto_copilot.ingest`（含 `ingest.segments` 的 `clean_points`、`trim_ends`、`TripReport`，以及 `__main__.py` 匯入 `moto_copilot.ingest.__main__` 的 `load_manifest`、`select_pace_trips`、`check_pace_entries`、`ManifestError`）、`moto_copilot.pace`、`moto_copilot.contracts`。不匯入 `planner`、`validator`、`routing`、`routes`、`sources`、`kb`、`app`、任何 LLM client、HTTP 或 `logging`；不讀環境變數；不連網。`app/` 中只有 `app/mtc_app/backend.py` 可以匯入 `moto_copilot.history`（CL-APP-1 的例外擴大一項）；`planner`、`validator` 不得匯入 `history` |
| DD-ING-2 | **去重複的鍵**（first-run G-ING (1)）。`content_sha256`＝上傳位元組的 SHA-256（小寫十六進位）。`track_sha256`＝`ingest.read_gpx` 讀出的帶時間軌跡點，依檔案順序，每點一行 `f"{lat:.6f},{lon:.6f},{time.timestamp():.3f}\n"`，UTF-8 相接後的 SHA-256；只對可讀取的檔計算。一個上傳檔是**重複**，當它的 `content_sha256` 等於清單中任何項目（任何角色，值非 `null`）或同一批中先處理的檔；或它的 `track_sha256` 等於任何 `pace` 項目或同一批中先被接受的檔。與 `holdout`、`excluded` 項目相同的檔也記為重複（`DESIGN.md` §5 第 5 項：「以內容去重複略過，不重新歸為配速行程」），內部另計 `skipped_reserved`；畫面只顯示略過的總數（DELTA §3.2 的三個數目）。理由：位元組雜湊對應「檔案內容」，軌跡雜湊另外擋下同一趟行程以不同位元組重新匯出的情形，避免同一趟在配速表中算兩次；兩者都是確定性的。已知不涵蓋：軌跡點本身不同的重新匯出（TI-ING-DOC） |
| DD-ING-3 | **讀取上傳的檔**（`history/reading.py`）：`read_upload(data: bytes, *, max_bytes=MAX_FILE_BYTES) -> UploadRead`，`MAX_FILE_BYTES = 50 * 1024 * 1024`。依序：超過上限 → `too_large`（不解析）；以 `ingest.read_gpx(io.BytesIO(data))` 解析，`ET.ParseError`、`ValueError`、`KeyError`、`LookupError` → `not_gpx`；沒有帶時間的點 → `no_timed_points`；以 `ingest.build_rows(points, trip_id="T000", trip_role="pace", route_id=None)`（預設 `IngestParams`）得到零列 → `too_short`。`UploadRead` 是凍結的 dataclass：`content_sha256`、`track_sha256`（不可讀時 `None`）、`reason`（`None` 或上列四個代碼之一）、軌跡點與公開版的列（`to_public`，不含 `start_time`）；`repr` 只有雜湊是否存在、原因代碼與計數。四個原因代碼的順序固定為 `REASONS = ("too_large", "not_gpx", "no_timed_points", "too_short")` |
| DD-ING-4 | **保存區的格式**（`history/ledger.py` 解析與輸出）。`store.json`：嚴格 JSON、UTF-8、沒有重複的鍵，`{"format": "moto-history-store/1", "pace_version": <null 或 "user-NN">, "trips": [entry, …]}`；`entry` ＝ `{"trip_id", "trip_role", "content_sha256", "track_sha256", "origin"}`，鍵集合封閉。`trip_id` 符合 `^T[0-9]{3}$`、不重複；`trip_role` ∈ `pace`、`holdout`、`excluded`；`origin` ∈ `seed`、`upload`（`upload` 只能是 `pace`）；`pace` 的兩個雜湊都必須是 64 個小寫十六進位字元；`holdout`、`excluded` 的 `track_sha256` 必須是 `null`，`content_sha256` 是 64 個十六進位字元，或在 `origin = seed` 時可以是 `null`（雜湊未知）；非 `null` 的 `content_sha256` 不重複，`pace` 的 `track_sha256` 不重複；`trips` 依 `trip_id` 排序；`pace_version` 是 `null` 或符合 `^user-[0-9]{2,}$`，而且 `pace_version` 是 `null` 若且唯若清單中沒有 `pace` 行程（`store.json` 在同一次寫入中同時更新行程與版本，DD-ING-7）。任何不符就拒絕整份（固定訊息，不含值）。輸出是確定性的位元組（固定的鍵順序、縮排 2、結尾換行），解析後再輸出位元相同。**不含**檔名、路徑、日期時間、座標 |
| DD-ING-5 | **合併的規則**（`ledger.plan_merge(state, reads) -> MergePlan`，純函式）。依輸入的順序判定每個檔：不可讀取（原因代碼）、重複（`content`、`track`、`reserved`），或接受。被接受的檔依 `content_sha256` 由小到大接續編號：起點是清單中**所有角色**的 `trip_id` 數字的最大值加 1（保留行程與被排除行程的代號也不重用）；超過 `T999` 時整批拒絕（`trip_id_exhausted`）。既有項目的值與順序不變（CR-P2：重複上傳、改檔名或改變上傳順序都不會讓既有的行程換編號；同一批的不同排列得到相同的對應）。沒有任何檔被接受時，清單與配速表都不變 |
| DD-ING-6 | **Profile 更新**（`history/store.py`）。有檔被接受時：以預設 `IngestParams` 對清單中**全部 `pace` 行程**（既有的由保存的 GPX 重新計算，新的用讀取的結果）建立公開版的衍生路段表，以 `contracts.validate_derived_segments(rows, "public")` 核對；再以 `pace.create_pace_table(<保存區>/pace, rows, pace_trip_ids, kind="user", min_segments=MIN_SEGMENTS, built_at=now)` 建立新的 `user-NN`，`MIN_SEGMENTS = 30`（`DESIGN.md` §6.1 與 DELTA §3.3 的暫行值，與 `research-01` 相同）。保留行程與被排除行程**不建立列、不開檔**，也不在配速表與摘要中。配速表無法建立（沒有任何計時路段）或衍生路段表不合格時，整次更新取消（`no_timed_segment`、`invalid_rows`），保存區不變。各類別路段不足 30 時配速表照常建立、該類別沒有速度，ETA 依既有規則為 UNKNOWN（契約 4 不變條件 7），介面依 U-6 說明還缺什麼 |
| DD-ING-7 | **寫入順序、原子性與鎖。** 開始時以排他建立 `store.lock`，已存在 → `StoreBusy`（什麼都不寫）；結束時（成功或失敗）刪除它。順序：`gpx/<content_sha256>.gpx`（排他建立；已存在時核對位元組相同）→ `rows/<pace_version>.json`（`{"format": "moto-history-rows/1", "pace_version", "derived_segments": [公開版的列]}`，排他建立）→ `pace/<pace_version>.json`（`create_pace_table`）→ `store.json`（同一資料夾的暫存檔加 `os.replace`）。讀取（`current()`）：`store.lock` 存在 → `StoreBusy`；`pace_version` 是 `null` → `None`；否則 `pace.latest_user_pace_table` 的檔名必須等於 `pace_version`、表頭的 `trip_ids` 必須等於清單中 `pace` 行程的排序、`rows` 檔的版本與行程集合必須相符，任一不符 → `StoreInconsistent`（fail closed，不回傳任何表）。中途失敗留下的孤立檔不自動刪除；下一次成功的更新會建立更大的版本而恢復一致（`create_pace_table` 以最大號加 1 編號）。程式**不刪除、不覆寫**任何檔（`store.json` 的取代與 `store.lock` 的刪除除外） |
| DD-ING-8 | **上傳資料的保存契約**（first-run G-ING (3)；`decision-20261118-issue12-ui0.md` §4.4 第 2 點）。(1) 位置：保存區的資料夾由呼叫者提供，`history` 沒有預設路徑；正式入口的位置由 SPEC-CONF 設定，必須是 acceptor 依 Q-ING-2 確認的路徑，且在 `.gitignore` 涵蓋的 `data/private/` 之下。測試只用 `tmp_path`，任何測試、Executor 或 Reviewer 都不建立、不讀取真實的保存區。(2) 保存的內容：`pace` 行程的原始 GPX 位元組（以內容雜湊命名，不保存原始檔名）、清單、每個版本的公開版衍生路段表與配速表；保留行程與被排除行程只保存代號、角色與（若有）雜湊。(3) 期間：直到騎士自己刪除該資料夾；程式不提供刪除。(4) 記憶體：上傳的位元組在 Streamlit 的上傳元件中隨 session 存在；處理之後 app 以新的元件 key 清除元件，不把位元組、檔名或檔案物件放入 session state。框架在單一檔案超過 1 MiB 時會先寫入作業系統的暫存目錄、關閉即刪除（`decision-20261118-issue12-ui0.md` §4.1，本次沒有重新實測）。(5) 不送第三方：`history` 不連網；軌跡只交給本機的 `compute_ridden_share`；送給語言模型的內容不變（NFR2、LM-6）。(6) 不寫 log。(7) 部署只在騎士自己的電腦（`server.address = "localhost"`） |
| DD-ING-9 | **錯誤與輸出。** `history` 的錯誤是固定訊息的例外（`StoreFormatError`、`StoreBusy`、`StoreInconsistent`、`UpdateRefused(reason)`；`reason` ∈ `no_timed_segment`、`trip_id_exhausted`、`invalid_rows`），不含檔名、路徑、位元組、座標、時間、雜湊或行程代號，不帶 chained exception；`repr` 只有計數。`UpdateResult` 只有計數（`added`、`skipped`、`skipped_reserved`、各原因的 `unreadable`）與新的 `pace_version`（或 `None`），以及每個輸入的判定（依輸入的位置，不含檔名） |
| DD-ING-10 | **提供給規劃的軌跡**（TI-RTE-ING-1、TI-RTE-ING-2）。`ProfileStore.tracks(trip_ids)` 只接受目前配速表表頭的 `trip_ids`（其他代號，含保留行程 → 錯誤），讀保存的 GPX（先核對位元組的 SHA-256，不符 → `StoreInconsistent`），回傳 `trip_id` → `ingest` 的 `clean_points` 與 `trim_ends`（預設 `IngestParams`）之後的**全部**軌跡點（含停留的點，不抽稀）。紀錄缺口（點距可超過 100 m，F-11）使 RTE 的條件 D 在缺口處不成立，由 SPEC-DOC v3 寫明。組成 `PaceInputs` 屬 SPEC-CONF |
| DD-ING-11 | **由既有的行程對照表建立保存區**（`python -m moto_copilot.history seed --trip-manifest M --gpx-dir D --store S [--reserved-hashes R]`）。依序：`S` 必須存在且是空的；`load_manifest(M)`；任何項目有 `role_status` 且不是 `confirmed` → 拒絕；`R`（若有）是 `{"format": "moto-reserved-hashes/1", "entries": [{"trip_id", "content_sha256"}]}`，必須恰好列出 `M` 的每一個非 `pace` 項目各一次；`select_pace_trips(M, None)` 與 `check_pace_entries(D, chosen, M)` 在開啟任何檔之前通過；只以確切列出的名稱開啟 `pace` 項目；**非 `pace` 項目不開啟、不雜湊、不 stat**，它們的雜湊只來自 `R`，沒有 `R` 時是 `null`。角色：`pace` → `pace`；`holdout` → `holdout`；其他 → `excluded`；`trip_id` 原樣保留。任何 `pace` 檔不可讀取、太短或與另一個 `pace` 檔重複 → 整次拒絕（既有的清單必須原樣保留）。之後依 DD-ING-6、DD-ING-7 建立第一個 `user-` 配速表。標準輸出只有計數（各角色的趟數、雜湊未知的趟數、`pace_version`），不印檔名、路徑、雜湊或行程代號 |
| DD-ING-12 | **介面**（ING-3，取代 PF-4；CR-P1～CR-P6）。(1) BE-1 加 `profile_store() -> ProfileStore \| None`；`ProductBackend` 與 `DemoBackend` 回傳 `None`（正式入口的設定屬 CONF-1）。(2) 有保存區時：Profile 區內 `st.file_uploader`（`type=["gpx"]`、`accept_multiple_files=True`、key 含 session 的計數）與 `st.button("更新 Profile")`（**沒有 `on_click`**，在腳本本體處理，CL-APP-13）；沒有選檔 → `st.warning(TX-ING-NONE-SELECTED)`，不呼叫 `update`；有選檔 → 在 Profile 區下方以 `st.status` 顯示 TX-ING-STEPS 的步驟文字，呼叫 `store.update([f.getvalue() for f in files], now=backend.now())`，再把計數存入 session（`mtc-profile-result`），計數加 1 以清除元件。結果：TX-ING-RESULT（有無法讀取時 `st.warning`，否則 `st.info`）；拒絕時顯示對應的固定文字。**不列出任何檔名**（`decision-20261118-issue12-ui0.md` §3.3：app 不得另外列出檔名清單；DELTA §3.4 只限定檔名出現的情形，不要求列出）。(3) 摘要：有保存區而 `current()` 是 `None` → 預設展開，顯示 U-6 的第一則（TX_U6_NO_GPX）；有表 → `profile_summary_from(header, categories, rows)`（BE-4，R-39-CONF-1 由建構保證並以測試核對）；`StoreBusy` → TX-ING-BUSY；`StoreInconsistent` → TX-ING-INCONSISTENT。沒有保存區 → PF-3 不變，另以 `st.caption` 顯示 TX-ING-NO-STORE（正式入口）或 TX-ING-DEMO-NO-UPLOAD（示範入口），取代 TX-APP-PROFILE-UPLOAD-PENDING。(4) CR-P6：存下結果時一併存下當時摘要的 `pace_version`（新的 session key，列入 `RESULT_KEYS`）；之後摘要的 `pace_version` 不同時，SS-5 的過期理由加上 TX-ING-STALE-PROFILE（在欄位變更的理由之前），舊結果保留；有待回覆的追問時，比照 SS-7 取消追問。更新 Profile 不呼叫任何規劃函式。(5) TI-APP-ERR-2：`store.update` 與摘要的讀取各包在自己的 `try/except Exception`；捕捉到時只顯示 TX_APP_INTERNAL（摘要讀取失敗時顯示在 Profile 區），**並呼叫 `S.clear_result()`**（無法確定配速表是否已變更時，不留下沒有過期提示的舊結果）；不顯示例外的類別、訊息或 traceback，不寫 log，`except` 區塊內不建構任何輸入型別（ER-2） |
| DD-ING-13 | **固定文字**（DA 文字，治理 §5.3 type 2；放在 `app/mtc_app/texts.py`）。TX-ING-UPLOAD-LABEL「選取歷史 GPX（可多選）」；按鈕「更新 Profile」（DELTA §3.2）；TX-ING-NONE-SELECTED「還沒有選取任何 .gpx 檔。」（UI-0）；TX-ING-STEPS「讀取選取的檔案」「略過內容重複的檔案」「切分路段並分類」「重建個人配速表」「更新涵蓋度摘要」；`st.status` 的標題：執行中「正在更新 Profile」、完成「Profile 更新完成」、未變更或拒絕「Profile 沒有更新」；TX-ING-RESULT＝「處理結果：」＋以「；」連接的「新增 {added} 個」「略過 {skipped} 個內容重複的」與每個出現的原因「{n} 個無法讀取（原因：{原因}）」（依 `REASONS` 的順序）＋「。」，`added` 是 0 時再接「個人配速表沒有變更。」；原因：`too_large`「檔案超過 50 MB」、`not_gpx`「不是可讀取的 GPX 檔」、`no_timed_points`「檔案中沒有帶時間的軌跡點」、`too_short`「裁掉起點與終點附近的路段之後太短，沒有可用的路段」；TX-ING-NO-TIMED「這次的檔案沒有可以用來估計配速的路段，Profile 沒有變更。」；TX-ING-FULL「行程代號已經用完，Profile 沒有變更。」；TX-ING-BUSY「Profile 正在更新，請稍後再試。」；TX-ING-INCONSISTENT「Profile 的保存資料不一致，無法顯示涵蓋度摘要，也不會用於規劃。請依 README 的說明處理。」；TX-ING-NO-STORE「尚未設定歷史 GPX 與個人配速表的保存位置，目前不能上傳。」；TX-ING-DEMO-NO-UPLOAD「示範模式不提供歷史 GPX 的上傳；這裡的摘要是示範用的模擬資料。」；TX-ING-STALE-PROFILE「Profile 已更新。」（UI-0）。隱私說明維持 U-7 原文。**任何新文字不得宣稱**檔案只留在使用者的電腦上、不寫入磁碟、只留在記憶體或不離開本機 |
| DD-ING-14 | **用語與宣稱。** 涵蓋度摘要與更新結果不稱配速表的保守估計為 P90 或百分位數；去重複規則、軌跡雜湊與 50 MB 上限是 MVP 的設定，沒有以真實資料驗證；不宣稱個人配速比 Google Maps 準確；模擬資料（示範入口）維持「模擬」標示 |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

- Spec：SPEC-ING v1，`docs/governance/records/decisions/derivation-spec-ing.md`（commit <建立 Issue 時本檔所在的 commit>）；所屬 Outcome Contract：OC-1。只能新增或修改該 Ticket 表中列出的檔與該 Ticket 的 worklog。
- **不得修改**：FM-6 的 16 個檔（`src/moto_copilot/contracts/`、`ingest/`、`pace/` 與 `experiments/e1_lite/` 下的 `.py`），也**不得在 `src/moto_copilot/ingest/`、`pace/`、`contracts/`、`experiments/e1_lite/` 新增任何檔**；`experiments/`（全部，含 `experiments/freeze/`）；`src/moto_copilot/planner/`（含兩個凍結的 `prompts.py`、`budget.py`、`transport.py`、`privacy.py`）、`validator/`、`plan/`、`routing/`、`routes/`、`sources/`、`kb/`；既有測試檔（該 Ticket 表中明列者除外）；`DESIGN.md`、`README.md`、`docs/`（該 Ticket 的 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`。
- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）與 `.env`；不對任何名為 `data` 或 `.env` 的路徑使用 `ls`、`test`、`find`、`cat`；要知道是否被追蹤只用 `git ls-files` 的計數；`cd` 或 `git worktree add` 失敗就停止。產品程式沒有預設的保存區路徑；**任何測試都不得使用 `data/` 之下或 repo 之內的路徑作為保存區或 GPX 資料夾**，一律用 `tmp_path`。
- **合成資料**：GPX 一律在測試執行時產生，**不得把 `.gpx` 檔加入 git**（release gate 要求追蹤中的 `*.gpx` 是 0）；座標使用遠離台灣的合成值（例如 `tests/test_ingest_cli.py` 的緯度 10、經度 20 附近），時間使用 2030 年的合成時刻；合成檔名以 `synthetic-` 開頭；合成的行程代號與雜湊不得取自任何私有檔。不得複製或改寫任何私有檔的內容作為 fixture。
- **網路與費用**：不連網、不呼叫 API 或 LLM、不讀環境變數、不建立 `SpendAuthorization` 或任何 Anthropic client。不執行 `experiments/` 下的腳本。
- 每一次搜尋都指定明確的路徑，不從 repo root 搜尋。
- 錯誤訊息、`repr`、標準輸出與 worklog 不含檔名、路徑、座標、時間、雜湊值或行程代號以外的私有資訊；`history` 與修改的 `app/` 檔不寫 log。
- 用語依 DD-ING-13、DD-ING-14 與 root `CLAUDE.md`：隱私說明不得宣稱檔案只留在使用者的電腦上；不寫「不寫入磁碟」「只留在記憶體」；`ETA_safe` 不是百分位數；模擬資料不稱為真實。
- 完整的 pytest 通過；`tests/test_e2_groups.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過；`git diff --stat <Ticket 的基線>..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments` 是空的；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0；worklog 列出 AC → 測試名稱。

### 6.1 ING-1 讀取上傳的檔、行程清單的格式與合併規則（`history/reading.py`、`history/ledger.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `history/__init__.py`（DD-ING-1）。(2) `reading.py`：`MAX_FILE_BYTES`、`REASONS`、`content_sha256`、`track_sha256`（DD-ING-2）、`read_upload`、`UploadRead`（DD-ING-3）、`trimmed_track(points)`（DD-ING-10 的清理與裁切，純函式）。(3) `ledger.py`：`TripEntry`、`StoreState`、`parse_store(raw: bytes)`、`dump_store(state) -> bytes`（DD-ING-4）、`plan_merge(state, reads) -> MergePlan`（DD-ING-5）、`seed_state(entries) -> StoreState`（DD-ING-11 的項目核對）、`StoreFormatError`、`MergeRefused`。全部只在記憶體中運作：不開檔、不寫檔 |
| 檔 | `src/moto_copilot/history/__init__.py`、`history/reading.py`、`history/ledger.py`、`tests/history_synthetic.py`（合成 GPX 位元組的產生器）、`tests/test_history_reading.py`、`tests/test_history_ledger.py`（皆新） |
| AC | (1) `content_sha256` 等於 `hashlib.sha256(data).hexdigest()`；同一組軌跡點以不同位元組寫出（屬性順序、空白、metadata 不同）時 `track_sha256` 相同、`content_sha256` 不同；點的經緯度在小數第 6 位或時間不同時 `track_sha256` 不同。(2) 合格的合成 GPX：`reason` 是 `None`，列是公開版（沒有 `start_time`）並通過 `validate_derived_segments(rows, "public")`。(3) 四個原因各有案例：`max_bytes` 加 1 位元組（另以預設上限核對邊界值）、不是 XML、缺 `lat` 屬性或非數值、GPX 1.0 或沒有時間的點、裁切後太短；拒絕時沒有部分結果。(4) `trimmed_track` 等於 `clean_points` 後 `trim_ends` 的切片，含停留的點、沒有抽稀。(5) 格式：DD-ING-4 的每一條規則各有拒絕的案例（多出或缺少的鍵、重複的鍵、代號樣式、角色、`origin = upload` 而非 `pace`、`pace` 缺雜湊、非 `pace` 有 `track_sha256`、`origin = upload` 的雜湊是 `null`、雜湊重複、未排序、`pace_version` 樣式、`pace_version` 與 `pace` 行程的有無不一致、非 UTF-8）；解析後再輸出位元相同。(6) 合併：批內與清單中的位元組重複；軌跡重複（不同位元組）；與 `holdout`、`excluded` 的雜湊相同 → 略過且 `skipped_reserved` 加 1、不成為 `pace`；雜湊是 `null` 的保留項目不比對；編號從所有角色的最大號加 1；同一批的所有排列得到相同的「雜湊 → 代號」對應；既有項目不變；`T999` 用完時整批拒絕；不可讀取的檔不加入。(7) `reading`、`ledger` 的匯入閉包只有標準函式庫與 `moto_copilot.ingest`、`moto_copilot.contracts`；不含 `planner`、`app`、`kb`、LLM、HTTP、`logging`（AST 與 `python -I`）；執行中沒有開檔與讀環境變數（monkeypatch 計數）。(8) 錯誤訊息與 `repr` 不含輸入的值、雜湊或座標。(9) 突變至少涵蓋：拿掉保留項目的比對、拿掉軌跡雜湊的比對、改為依輸入順序編號、編號只看 `pace` 項目 |
| 依賴 | 無 |
| 高風險類別 | H-2（開啟上傳的 GPX 位元組，判定 3.2 第 1 項）、H-3（與保留行程內容相同的檔的去重複，判定 3.3 第 1 項）、H-4（不可讀取與太短的檔拒絕而不是猜測，判定 3.4 第 3 項） |

### 6.2 ING-2 保存區、Profile 更新與由行程對照表建立（`history/store.py`、`history/__main__.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `store.py`：`ProfileStore.create(directory)`（資料夾必須存在且是空的；建立 `store.json`、`gpx/`、`rows/`、`pace/`）、`ProfileStore.open(directory)`、`update(datas: Sequence[bytes], *, now) -> UpdateResult`（DD-ING-5～DD-ING-7）、`current() -> CurrentPace \| None`（`header`、`categories`、`rows`；DD-ING-7 的一致性核對）、`tracks(trip_ids)`（DD-ING-10）、`status()`（各角色的趟數、雜湊未知的趟數，只有計數）、`seed_store(directory, *, trip_manifest, gpx_dir, reserved_hashes, now)`（DD-ING-11）；`StoreBusy`、`StoreInconsistent`、`UpdateRefused`、`UpdateResult`（DD-ING-9）。(2) `__main__.py`：`seed` 子命令（DD-ING-11），exit code：0 成功、2 拒絕 |
| 檔 | `src/moto_copilot/history/store.py`、`history/__main__.py`、`tests/test_history_store.py`、`tests/test_history_seed.py`（皆新）；可以擴充 ING-1 的 `tests/history_synthetic.py` |
| AC | (1) `create` 拒絕不存在或非空的資料夾；`open` 拒絕不合格的 `store.json`。(2) 合成檔的第一次更新：`gpx/` 只有以雜湊命名的 `pace` 檔，位元組與輸入相同；`rows/user-01.json`、`pace/user-01.json`、`store.json` 的 `pace_version` 都是 `user-01`；配速表的速度、停等比例、`margin_coeff`、各類別路段數等於以同一批列直接呼叫 `pace.build_pace_table` 的結果（版本與 `built_at` 除外）。(3) 第二次更新（新檔加上改名的舊檔）：建立 `user-02`；既有 `trip_id` 不變；只上傳重複的檔時 `added = 0`、沒有新版本、任何檔的位元組不變。(4) 保留項目：與它雜湊相同的檔被略過；`gpx/`、列、表頭都沒有保留項目；`tracks` 對保留項目的代號報錯。(5) 交易：在 gpx、rows、pace table、`os.replace` 各步驟注入失敗 → `store.json` 不變，`current()` 回傳先前的表或 `StoreInconsistent`（絕不回傳混合的狀態）；之後的一次更新成功並恢復一致。(6) 鎖：`store.lock` 存在時 `update` 與 `current` 都是 `StoreBusy` 且什麼都不寫；成功與失敗後鎖都被移除。(7) `current()`：孤立的較新配速表、表頭 `trip_ids` 不符、`rows` 版本不符 → `StoreInconsistent`；保存的 GPX 位元組被改動 → `tracks` 與下一次 `update` 報錯。(8) 配速表無法建立（所有路段都不是計時路段的合成檔）→ `UpdateRefused("no_timed_segment")`，保存區不變；只有一個類別足夠的單一檔 → 建立配速表、其他類別沒有速度，以 `pace.compute_eta` 對含不足類別的合成路線得到 `unknown`。(9) `tracks`：等於 ING-1 `trimmed_track` 的結果；只接受目前表頭的代號。(10) `seed`：以合成的行程對照表與 `tmp_path` 的 GPX 資料夾執行；monkeypatch 開檔紀錄證明非 `pace` 項目從未被開啟、stat 或雜湊；`--reserved-hashes` 的缺漏、多出、樣式錯誤 → 開啟任何檔之前拒絕；`role_status` 不是 `confirmed` → 拒絕；角色對應與 `trip_id` 原樣保留；`pace` 檔不可讀取或彼此重複 → 整次拒絕、保存區不變；標準輸出只有計數（以合成檔名、路徑、雜湊與代號掃描輸出，皆不出現）。(11) 除了 `store.json` 的取代與 `store.lock` 的刪除，沒有任何檔被刪除或覆寫（monkeypatch `os.remove`、`os.unlink`、`Path.unlink`、`shutil.rmtree` 計數）。(12) 匯入限制同 ING-1 AC(7)（另加 `moto_copilot.pace`、`moto_copilot.ingest.__main__`）；不讀環境變數、不連網、不寫 log；錯誤訊息與 `repr` 不含路徑或值。(13) 突變至少涵蓋：拿掉一致性核對、`os.replace` 改為直接寫入、拿掉鎖、`seed` 開啟非 `pace` 項目、重新計算時漏掉既有行程 |
| 依賴 | ING-1 結案 |
| 高風險類別 | H-2（決定衍生輸出寫到哪裡、上傳檔的保存，判定 3.2 第 1、5 項）、H-3（保留行程不開啟、`user-` 與 `research-` 分離，判定 3.3 第 1 項）、H-4（配速表無法建立或資料不一致時 fail closed，判定 3.4 第 3 項） |

### 6.3 ING-3 Profile 區的上傳與更新（`app/`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-ING-12、DD-ING-13：(1) `app/mtc_app/backend.py`：BE-1 的 `profile_store()`；`ProductBackend.profile_store()` 回傳 `None`；`summary_from_store(store) -> ProfileSummary \| None`（`current()` 加 BE-4）。(2) `app/mtc_demo/backend.py`：`DemoBackend.profile_store()` 回傳 `None`。(3) `app/mtc_app/page.py`：PF-1～PF-5 依 DD-ING-12 修訂（上傳元件、按鈕、`st.status`、結果、沒有保存區時的文字）；模組說明與追問元件 key 的常數（TI-APP-PAGEDOC-1）。(4) `app/mtc_app/session.py`：存下結果時的 `pace_version`、SS-5 的 Profile 過期理由、追問的取消（DD-ING-12 (4)）。(5) `app/mtc_app/texts.py`：DD-ING-13 的文字；TX-APP-PROFILE-UPLOAD-PENDING 不再使用 |
| 檔 | `app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`、`app/mtc_demo/backend.py`；`tests/test_app_profile_upload.py`（新）；`tests/test_app_page.py`（只限斷言 PF-3、PF-4 與 TX-APP-PROFILE-UPLOAD-PENDING 的部分，worklog 逐一列出）；`tests/app_support.py`（只限新增測試用的保存區後端） |
| AC | (1) AppTest 執行 `app/main.py`：PF-3 的文字與 TX-ING-NO-STORE，沒有上傳元件與「更新 Profile」，沒有開檔（monkeypatch 計數）。(2) AppTest 執行 `app/demo.py`：TX-ING-DEMO-NO-UPLOAD、沒有上傳元件，既有的示範摘要與「模擬」標籤不變。(3) 測試後端（`tmp_path` 的保存區）：上傳元件接受多個 `.gpx`；沒有選檔就按 → TX-ING-NONE-SELECTED，`update` 的呼叫次數是 0；三個合成檔（一個重複、一個不可讀取）→ 有 `st.status` 與 TX-ING-STEPS、TX-ING-RESULT 的文字完全相符（`st.warning`）、摘要的三個數字與類別表等於 `profile_summary_from(store.current())`；之後上傳元件是空的；session state 中沒有 `bytes`、`UploadedFile` 或檔名（掃描所有值的型別與字串）。(4) 有保存區而沒有配速表 → 預設展開、TX_U6_NO_GPX、沒有 metric。(5) `StoreBusy`、`StoreInconsistent` 與各 `UpdateRefused` → 對應的固定文字，保存區不變。(6) CR-P6：有規劃結果時更新 Profile → 過期提示含 TX-ING-STALE-PROFILE、舊結果仍顯示、`start_plan` 與 `new_context` 的呼叫次數不變；有待回覆的追問時更新 → 追問被取消；只上傳重複的檔 → 沒有過期提示。(7) TI-APP-ERR-2：在 `store.update`、`update` 成功之後的摘要讀取、過期判定各注入例外 → 只顯示 TX_APP_INTERNAL（不含例外的類別或訊息），而且畫面上沒有「沒有過期提示的舊結果」。(8) CL-APP-13：「更新 Profile」按鈕沒有 `on_click`（AST）。(9) 合成檔名（`synthetic-…`）只出現在上傳元件本身，不出現在任何其他元素；TX-ING-* 與 U-7 不含「只在你的電腦」「不會離開」「不寫入磁碟」「只留在記憶體」等宣稱（字串檢查）。(10) 匯入：`app/` 中只有 `mtc_app/backend.py` 匯入 `moto_copilot.history`。(11) 完整 pytest 通過；修改的既有斷言逐一列在 worklog。(12) 突變至少涵蓋：更新後不清除元件、不比較 `pace_version`、例外時不清除結果、在 `on_click` 中處理 |
| 依賴 | ING-2 結案 |
| 高風險類別 | H-2（Streamlit 的 GPX 上傳、保存與顯示，判定 3.2 第 5 項）、H-3（隱私說明與介面文字的宣稱，判定 3.3 第 4 項） |

## 7. Lightweight 的資料 work item

| ID | 內容 | 前提 | 授權 |
| --- | --- | --- | --- |
| **W-ING-SEED** | 以 ING-2 的 `seed` 子命令，從 E1 凍結時的行程對照表建立正式的保存區：(1) 以 `contracts.freeze_manifest.rule_b_file_sha256` 核對 `data/private/e1_freeze/trip_manifest_e1.json` 的雜湊等於 `9928eba069e2cc7baa658ac6655f986c3b7f52704c393b2c69d6d33a931cceb6`，不符即停止；(2) Q-ING-1 若是 (A)：以一次性的 repo 外程式，只讀該對照表 5 個非 `pace` 項目所指的檔的**位元組**、計算 SHA-256（不解析），寫成保存區之外、`data/private/` 之下的 `moto-reserved-hashes/1` 檔（路徑在 worklog 寫明），不印出雜湊；(3) 執行 `seed`（`--gpx-dir data/bmw`，`--store` 是 Q-ING-2 確認的資料夾，執行前必須不存在而由本項建立為空資料夾）；(4) worklog 只記各角色的趟數、雜湊未知的趟數與 `pace_version`；不記檔名、雜湊、行程代號或由騎乘資料算出的數值（含類別門檻）；讀寫的明確路徑照 Q-ING-2 的回答記錄。不連網、沒有 API 支出 | ING-2 結案；Q-ING-1、Q-ING-2 的回答 | RB-7（Q-ING-1、Q-ING-2）；涉及 H-2、H-3，必須 independent audit（Bindings 第 5 節觸發條件） |

W-ING-SEED 的產出是 W-LIVE-2 (b) 的配速來源；它**不是** AB-3 的完成條件（AB-3 只要求合成 GPX 的測試）。

## 8. 分配到的 Outcome Contract acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-3 | FR2 的其餘部分：介面多檔上傳（ING-3）、合併與以內容去重複、行程清單保留既有代號並接續編號、與保留行程或被排除行程相同的檔略過（ING-1）、Profile 更新（重建 `user-` 配速表）與保存（ING-2）、涵蓋度摘要的實際計算與「資料不足時 UNKNOWN 並說明」在上傳流程中的呈現（ING-2 AC(8)、ING-3 AC(3)(4)）。與 SPEC-B1（重建核心）、SPEC-RTE（`ridden_share_pct`）、SPEC-PLN、SPEC-APP（摘要的顯示）既有的分配合起來，**SPEC-ING phase acceptance 之後 AB-3 的全部分配都有 evidence**，由 W-OC1-JUDGE 判定 |
| AB-8 | Profile 區的上傳元件與「更新 Profile」、更新後舊結果標示過期（CR-P1、CR-P2、CR-P6；ING-3）。正式入口實際能上傳要等 CONF-1 設定保存位置（TI-ING-CONF） |
| AB-10 | NFR2：上傳的 GPX 與衍生資料只在 `.gitignore` 涵蓋的保存區、不寫 log、不送第三方、不列出檔名（DD-ING-8、DD-ING-9）；NFR4：不可讀取的檔回報原因、配速表無法建立時不變更、資料不足的類別為 UNKNOWN |
| AB-1 | 間接：保存區提供配速表與軌跡（`current()`、`tracks()`）。實際執行屬 W-LIVE-2 |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

## 9. Spec 層級的驗收

| 編號 | 條件 |
| --- | --- |
| SING-AC1 | ING-1～ING-3 依 orch-default §7 結案 |
| SING-AC2 | 整合（合成資料，`tmp_path`）：以 AppTest 經 `page.render` 與測試後端，依序 (a) 空的保存區 → TX_U6_NO_GPX；(b) 上傳 3 個合成檔 → `user-01`，摘要等於直接以 `pace.build_pace_table` 計算的數字；(c) 改名重新上傳同樣的檔 → 新增 0、`trip_id` 不變、沒有新版本；(d) 上傳 1 個新檔 → `user-02`、代號接續；(e) 以 `seed` 建立含合成保留項目（有雜湊）的保存區，上傳與保留項目相同的檔 → 略過、不在配速表與摘要中；(f) 有規劃結果時更新 → 過期提示，沒有觸發規劃 |
| SING-AC3 | 凍結：FM-6 的 16 個檔與 `ingest/`、`pace/`、`contracts/`、`experiments/e1_lite/` 的檔案集合不變（`git diff --name-status <SPEC-ING 基線>..<最終 subject>` 中沒有這些路徑）；`experiments/`、兩個 `prompts.py`、`budget.py`、`transport.py` 不變；E2 的 EF-6 鍵集合在 HEAD 的差異只來自新套件（TI-ING-E2-VERIFY） |
| SING-AC4 | 隱私：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0；測試、fixture、紀錄與 evidence 中的座標與時間都是合成的；`history` 與修改的 `app/` 檔沒有 `logging`、網路或 LLM 的匯入；沒有測試使用 `tmp_path` 以外的保存區 |
| SING-AC5 | 保留行程：沒有任何程式路徑開啟、stat 或雜湊行程清單中非 `pace` 項目所指的檔（`history` 的程式閱讀與 ING-2 AC(10) 的開檔紀錄） |
| SING-AC6 | 用語：DD-ING-13、DD-ING-14；U-7 原文不變 |

已知不涵蓋、SIA 不得記為已涵蓋：以真實 GPX 執行（W-ING-SEED、W-LIVE-2）；正式入口的保存位置與 `ProductBackend` 的接線（CONF-1）；真實檔案重新匯出時位元組或軌跡點是否穩定（NOT VERIFIED，需要 RB-7）；Streamlit 暫存檔的實際生命週期（`decision-20261118-issue12-ui0.md` §4.1，沒有實測）；多個瀏覽器 session 同時更新時除了鎖以外的行為；中途失敗留下的孤立檔的清理（手動，SPEC-DOC v3 寫明）。

## 10. 依賴、並行與時程

- **依賴**：ING-1（無）→ ING-2（ING-1）→ ING-3（ING-2）→ SPEC-ING 的 SIA（三張 Ticket，不適用單 Ticket fast path）→ phase acceptance。W-ING-SEED 依賴 ING-2 與 Q-ING-1、Q-ING-2，與 ING-3 可以並行（只寫保存區與 worklog）。SPEC-CONF 的 CONF-1 依賴 ING-2 的介面（`ProfileStore`）與 ING-3 的 BE-1 擴充。
- **並行**（並行度 2）：ING 的三張 Ticket 與 KB-1、KB-2 不修改同一批檔（ING 不改 `planner/`、`kb/`；KB 不改 `app/`、`history/`），可以並行；ING 之間是串行。
- **時程**（`derivation-oc1-remaining.md` 第 3.2 節）：ING-1 12/4（R1 12/5）；ING-2 12/5（R1 12/6）；ING-3 12/6～12/7（R1 12/7）；SIA 與 phase acceptance 12/8 → **AB-3 可以判定**。W-ING-SEED 在 ING-2 結案且 acceptor 回答之後（最晚 12/11，W-LIVE-2 之前）。任何 correction cycle 都使 12/8 延後；ING-3 晚於 12/12 的功能截止（D-39）時依 `derivation-oc1-remaining.md` 第 4 節 R-5 如實判定，不寫成完成。

## 11. 給 acceptor 的問題（D-19 不適用：兩題都屬 RB-7，且 D-4 規定明確路徑須由 acceptor 確認）

**Q-ING-1（保留行程與被排除行程的內容雜湊；RB-7(2)、D-4「最後讀一次」；first-run A-4）**

> 產品要能在騎士上傳時辨認「和研究用保留行程（4 趟）或被排除行程（1 趟）內容相同的檔」並略過（`DESIGN.md` §5 第 5 項）。這需要那 5 個檔的 SHA-256。要怎麼取得？
> - (A) 授權 W-ING-SEED 以一次性的程式只讀這 5 個檔的位元組計算 SHA-256（不解析、不讀時間或座標），檔案由 E1 行程對照表（先核對雜湊 `9928eba0…cceb6`）的非 `pace` 項目指定；雜湊只寫入 `data/private/` 之下的私有檔，不進 git、不印出、不寫入 worklog。E1 的最終結果已在 W-E1-RUN 提交，這次讀取不影響任何凍結的結果 (Recommended)
> - (B) acceptor 自己執行一行指令計算這 5 個檔的 SHA-256，存成私有的雜湊檔；Agent 只讀那個雜湊檔，不碰 GPX
> - (C) 不取得雜湊：保存區記錄這 5 趟的代號與角色但沒有雜湊，產品無法辨認它們被重新上傳；`DESIGN.md` §12 揭露，並在 README 提醒不要上傳它們

**Q-ING-2（W-ING-SEED 的明確路徑與保存區的位置；RB-7(1)、(3)；D-4）**

> W-ING-SEED 建立產品的歷史 GPX 保存區，使介面與 W-LIVE-2 使用由你的配速行程重建的 `user-` 配速表，並保留研究時的行程代號。讀取：`data/private/e1_freeze/trip_manifest_e1.json`（先核對雜湊）、`data/bmw/` 的檔名清單（只取名稱）、對照表 16 個 `pace` 項目所指的 GPX；寫入：新的保存區資料夾。結果只有計數進 git（worklog），不連網，沒有 API 支出。
> - (A) 確認；保存區放在 `data/private/profile/`（`.gitignore` 涵蓋，並且仍在 RB-7(1) 的 `data/` 保護之下），正式入口之後也使用這個位置 (Recommended)
> - (B) 確認，但保存區放在 repo 之外、與 repo 同一層的 `../moto-profile-store/`（比照 `../cwa-probe-raw/`；注意 RB-7(1) 的文字只提到 `data/`）
> - (C) 現在不授權：W-LIVE-2 的配速來源另議，AB-1 的實際執行可能記為 BLOCKED

建議選項的理由：(A) 使私有的保存區同時受 `.gitignore` 與 RB-7(1) 的路徑規則保護；放在 repo 外雖然不會被追蹤，但不在 RB-7(1) 的文字範圍內。

## 12. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-ING-CONF | `ProductBackend.profile_store()` 接上設定的保存區（Q-ING-2 的位置）；以 `current()` 與 `tracks()` 組成 `PaceInputs`（快取軌跡）；BE-3 的 `pace` 是否就緒依保存區的狀態；`StoreBusy`、`StoreInconsistent` 時不規劃 | DA（SPEC-CONF CONF-1） | SPEC-CONF |
| TI-ING-E2-VERIFY | 新套件 `history/` 使 E2 的 EF-6 鍵集合在 HEAD 上不同；E2 的重現以凍結 commit 為準（與 TI-KB-E2-VERIFY 一起寫明） | DA（SPEC-DOC v3） | SPEC-DOC v3 |
| TI-ING-DOC | `DESIGN.md` §5 第 5、6 項與 §9.1、§9.7 的現況（`history/` 承擔合併與去重複的理由是 FM-6）；§10 與 README：保存區的位置、`seed` 指令、中途失敗後的手動處理（移除孤立的較新配速表）、刪除資料的方式（刪除保存區資料夾）；§12：去重複只涵蓋位元組或軌跡點相同的檔、Streamlit 的暫存檔、部署只限本機、Q-ING-1 若為 (C) 的限制、50 MB 上限 | DA（SPEC-DOC v3） | SPEC-DOC v3 |
| TI-ING-DELETE | 刪除已上傳的行程或 Profile 的介面（FR2 沒有要求；不做） | — | 揭露即可 |
| CL-B1-11 第 4 項殘餘 | 產品路徑由保存區的內容去重複涵蓋（ING-1、ING-2）；`python -m moto_copilot.ingest` 的重建指令維持原狀（FM-6），其殘餘照舊記為已知限制 | DA（SPEC-ING phase acceptance 確認） | SPEC-ING phase acceptance |
| 承接並在本 Spec 關閉的 tracked items | TI-APP-ING-1（DD-ING-8、DD-ING-12、ING-3）；TI-APP-ERR-2 的 ING 部分（DD-ING-12 (5)、ING-3 AC(7)）；TI-APP-PAGEDOC-1（ING-3 範圍 (3)）；TI-RTE-ING-1、TI-RTE-ING-2（DD-ING-10）；R-39-CONF-1 的 ING 部分（由建構保證，ING-3 AC(3)）；first-run G-ING (1)～(3)（DD-ING-2、DD-ING-8；(2) 的真實雜湊 → Q-ING-1） | DA | 本 Spec 的 SIA 核對 |

## 13. 是否改變 accepted 語義；escalation

**不改變。** FR2、CR-P1～CR-P6、SPEC-001 第 2 節 `trip_id` 列與 `DESIGN.md` §5 第 5、6 項的語義原樣實作；模組位置（`history/` 而不是 `ingest/`）是因 FM-6 而作的實作選擇；不列出檔名是 DELTA §3.4 已允許的較嚴格做法（`decision-20261118-issue12-ui0.md` §3.3）；50 MB 上限、批內依雜湊編號、配速表無法建立時取消更新都是 FR2 未規定的實作細節（治理 §5.3 第 2 類）。

**Escalation：沒有。** E-DA/D1 不成立：去重複的鍵有兩種合理做法（位元組或軌跡），本 DA 兩者並用，與只用其中一種相比沒有實質不同的後果（只多擋下同一趟以不同位元組重新匯出的情形），證據足以裁決；保存區的位置與保留行程雜湊的取得不是設計問題，而是 acceptor 的授權（Q-ING-1、Q-ING-2）。E-DA/D2 不成立：本 DA 對這些問題沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。

## 14. 受影響的 work items 與 evidence

- **Work items**：ING-1、ING-2、ING-3（Issues 待 Orchestrator 建立，OC-1 §4.1、D-3）；W-ING-SEED；SPEC-CONF（TI-ING-CONF）；W-LIVE-2（配速來源）；SPEC-DOC v3（TI-ING-DOC、TI-ING-E2-VERIFY）；W-OC1-JUDGE（AB-3）。
- **既有 evidence 的可用範圍**：SPEC-B1 的重建核心、SPEC-RTE 的 RTE-3、SPEC-APP 的 BE-4 與 PF-1～PF-3、PF-5 的 evidence 不受影響（本 Spec 只呼叫它們）；SPEC-APP 中斷言 PF-4 與 TX-APP-PROFILE-UPLOAD-PENDING 的測試由 ING-3 依本 Spec 修改，SPEC-APP 的 phase acceptance 不因此重開（PF-4 本來就標明由 G-ING 取代）。
- **Evidence**：本 record 讀過的程式：`ingest/__init__.py`、`gpx.py`、`segments.py`、`geometry.py`（前段）、`__main__.py`；`pace/__init__.py`、`table.py`（版本、建立與選取的部分）；`planner/profile.py`（前段）、`planner/types.py` 的 `PaceInputs`、`planner/run.py` 的 `PlanContext`、`planner/evaluate.py` 的 EV-4；`routes/coverage.py` 的 `compute_ridden_share`；`contracts/validate.py` 的 `validate_pace_table`；`app/main.py`、`app/mtc_app/backend.py`、`page.py`、`session.py`（部分）、`texts.py`（部分）、`app/mtc_demo/backend.py`（部分）、`app/ui0_texts.py`、`app/ui0_scenarios.py`、`app/ui0_mock_app.py`（上傳的部分）；`tests/app_support.py`（前段）、`tests/test_ui0_skeleton.py`（上傳的測試）、`tests/test_ingest_cli.py`（合成座標）；`experiments/freeze/FM-20261120-01.json` 與 `experiments/e2/freeze/E2FM-20261129-01.json` 的鍵（程式指紋的檔案清單、`holdout` 只有清單雜湊）。

## 15. 執行紀錄

讀過：Bindings m9（全文）；治理本文 §1.2、§2.1、§2.4、§2.5、§3.3～§3.6、§5.3；OC-1 全文；`decision-20261127-acceptor-authorizations.md` 全文；`derivation-oc1-remaining.md`、`derivation-spec-kb.md` 全文；`derivation-spec-wx.md` 的結構與第 1 節；first-run derivation 的 G-ING、A-4 與附近的列；`decision-20261118-issue9-qda1.md`、`decision-20261118-spec-b1-phase-acceptance.md`、`decision-20261118-spec-r1-phase-acceptance.md`、`decision-20261120-spec-rte-phase-acceptance.md`、`decision-20261119-issue26-qda-escalated.md`、`derivation-spec-rte.md` 中與 G-ING 有關的列；`decision-20261126-spec-app-phase-acceptance.md` 第 6 節；`derivation-spec-app.md` 的 BE-4、PF-1～PF-5、PG-5、ER-1、ER-2、CL-APP-1、CL-APP-13、CL-APP-20、G-ING 列；`decision-20261118-issue12-ui0.md` §3.3、§4；`decision-20261117-high-risk-categories.md` §3.2～§5；`decision-20261128-w-e1-run.md` 中對照表雜湊與路徑的列；`decision-20261119-issue18-qda1-escalated.md` 中 FG-8 的列；`DESIGN.md` §2.1～2.3、§5（資料來源表、資料處理流程、契約 1、契約 2 之後的說明）；`docs/ui/UI_CR01_DELTA.md` §3 與 CR-P 列；SPEC-001 中 `trip_id` 與上傳的列；run record 的末段。以 Grep 在 `docs/governance/records/`、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`app/`、`tests/`、`src/` 中搜尋（都指定路徑）；以 `git ls-files`、`git log`、`git diff --stat` 取得追蹤中的檔與基線。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`、`.gitignore`、GPX、保留行程或憑證；沒有執行 `experiments/` 下的腳本或任何測試；沒有網路、API 或 LLM 請求，沒有支出；沒有修改程式、測試、`DESIGN.md`、`README.md`、`docs/requirement/`、`docs/ui/`、`prototype/`、Issues 或其他 records；沒有派工任何 subagent。只 stage 本 record，在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-ING v1 derived — ING-1（`history/reading.py`、`ledger.py`：上傳位元組的讀取與四個原因代碼、以位元組或軌跡點的 SHA-256 去重複、保存區清單的封閉格式、保留既有代號並依雜湊順序接續編號、與保留行程或被排除行程相同的檔略過）、ING-2（`history/store.py`、`__main__.py`：重用 `ingest` 與 `pace` 重建 `user-` 配速表、排他寫入與原子取代、鎖與一致性核對 fail closed、提供配速表與裁切後的軌跡、由 E1 行程對照表建立保存區而不開啟非 `pace` 項目）、ING-3（Profile 區的多檔上傳與「更新 Profile」、不列出檔名、Profile 更新後舊結果標示過期、例外時清除結果）；不修改也不在 FM-6 的目錄新增檔，E1、E2 的凍結檔不變；W-ING-SEED 是 Lightweight（需 independent audit）；Q-ING-1、Q-ING-2 屬 RB-7，D-19 不適用，建議 (A)；SPEC-ING phase acceptance 預定 12/8，之後 AB-3 可以判定；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation。

## 16. Clarifications（2026-12-03，ING-1 #79 的 DA concern；`decision-20261203-issue79-qda.md`）

本節只新增，不修改上面的文字。

| ID | 補充的對象 | 內容 |
| --- | --- | --- |
| CL-ING-1 | DD-ING-5；ING-1 AC(6) | `plan_merge` 依 `content_sha256` 由小到大（相同時依輸入位置）處理同一批的檔；每個檔的判定依它的輸入位置回報。DD-ING-2 的「同一批中先處理的檔」「先被接受的檔」都指這個順序。因此同一批中軌跡相同、位元組不同的檔，`content_sha256` 最小的被接受，其他記為 `track`。**ING-1 AC(6) 增加**：「排列測試的批次至少包含一組批內軌跡重複（位元組不同）；所有排列得到相同的『雜湊 → 代號』對應、相同的被接受集合與相同的各類計數。另以一個測試確認被接受的是 `content_sha256` 最小的那一份。」`test_ac6_track_duplicates_inside_one_batch_keep_the_first_in_input_order` 改為核對這條規則 |
| CL-ING-2 | DD-ING-2、DD-ING-5；ING-1 AC(6) | 每個檔的判定先後：`reserved`（位元組等於清單中 `holdout` 或 `excluded` 的雜湊）→ `content`（位元組等於清單中其他項目或同批先處理的檔）→ 不可讀取（原因代碼）→ `track` → 接受。位元組的比對不需要解析，先於不可讀取的判定。**ING-1 AC(6) 增加**：「位元組等於保留項目而本身有原因代碼的檔，判定是 `reserved`、計入 `skipped_reserved`，不計入不可讀取；位元組等於清單中 `pace` 項目而有原因代碼的檔，判定是 `content`；同一批中位元組相同的兩個不可讀取的檔，處理順序在前的記原因代碼，另一個記 `content`。」 |
| CL-ING-3 | DD-ING-4、DD-ING-11；ING-2 | ING-1 不修改：非 `pace` 的 `content_sha256` 依 DD-ING-4 原文接受大小寫，唯一性與合併的比對一律不分大小寫。ING-2 的 `--reserved-hashes` 接受任一大小寫的 64 個十六進位字元，**轉為小寫後**才交給 `seed_state`，使 `seed` 寫出的 `store.json` 只有小寫。**ING-2 AC(10) 增加**：「`--reserved-hashes` 中大寫的雜湊（例如 PowerShell `Get-FileHash` 的輸出）被接受，寫出的 `store.json` 中是小寫；之後上傳與它位元組相同的檔被判為 `reserved`。」 |

## 17. Clarifications（2026-12-03，ING-2 #80 的 DA concern；`decision-20261203-issue80-qda.md`）

本節只新增，不修改上面的文字。

| ID | 補充的對象 | 內容 |
| --- | --- | --- |
| CL-ING-4 | DD-ING-7；ING-2 AC(5) | DD-ING-7「下一次成功的更新會建立更大的版本而恢復一致」**更正為**：中途失敗留下的檔不自動刪除，也不覆寫。以下兩種情形，下一次成功的更新會建立更大的版本而恢復一致：失敗發生在 `os.replace` 那一步；或者失敗沒有留下與下一版同名、位元組不同的檔。失敗發生在配速表那一步（`rows/<N>.json` 已寫、`pace/<N>.json` 沒寫）時，`current()` 仍回傳先前的表；以**同一組檔**重試會沿用位元組相同的列而成功，**不同的一批**則 `StoreInconsistent("rows")`，什麼都不寫。寫到一半的 `gpx/`、`rows/` 或 `pace/` 檔使相關的更新或讀取 fail closed。以上兩類情形都要依 CL-ING-5 手動處理。AC(5) 的「之後的一次更新成功並恢復一致」指以同一組檔重試。不刪除、不覆寫與 fail closed 的規則不變 |
| CL-ING-5 | TI-ING-DOC（README、`DESIGN.md` §10、§12） | **已知限制**（§12）：(1) 中途失敗後的情形，見 CL-ING-4；(2) 程序被強制結束時會留下 `store.lock`，之後每一個讀取與更新都是「Profile 正在更新」，程式不判斷鎖是否過期；(3) 系統時鐘倒退時，以較早的時刻建立的配速表使 `current()` 不一致（不回傳任何表）。之後在正確的時鐘下加入新檔的更新會恢復。**手動處理**（README，TX-ING-INCONSISTENT 所指的說明；§10 引用）：1. 確定沒有 app 或 `seed` 正在執行，才移除 `store.lock`。2. 更新失敗後，先以同一組檔再更新一次。3. 仍然不一致或更新一直失敗時：先校正系統時鐘；把整個保存區資料夾備份；然後只保留 `store.json`、`store.json` 中 `pace` 行程的雜湊所對應的 `gpx/` 檔，以及 `store.json` 的 `pace_version` 所對應的 `rows/` 與 `pace/` 檔，其他檔（含 `store.json.*.tmp` 暫存檔、其他版本的 `rows/` 與 `pace/` 檔）都移出保存區。4. 仍然不一致時，以新的空資料夾重新建立保存區（`seed` 或重新上傳）。文件中不得寫成程式會自動恢復；手動處理沒有以真實資料驗證 |
| CL-ING-6 | §6.0 第 9 項 | `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在 `tests/test_e2_runner.py`，不是 `tests/test_e2_groups.py`。§6.0 該項的要求（不修改且通過）照舊，只更正位置；依 §6.0 複製到 Issue 內文時使用正確的路徑 |

## 18. Clarifications（2026-12-03，ING-3 #81 的 DA concern；`decision-20261203-issue81-qda.md`）

本節只新增，不修改上面的文字。

| ID | 補充的對象 | 內容 |
| --- | --- | --- |
| CL-ING-7 | §6.3 ING-3 的「檔」；AC(11) | ING-3 的檔增加 `tests/test_app_backend.py` 與 `tests/test_app_results.py`，只限以下修改。(1) `_allowed`：`mtc_app/backend.py` 可以匯入 `moto_copilot.history` 與其子模組，但 `moto_copilot.history.__main__` 除外（DD-ING-1）；`test_e8_the_import_check_catches_what_it_must` 另加三項反例：`page.py` 匯入 `history.store`、`mtc_demo/backend.py` 匯入 `history`、`backend.py` 匯入 `history.__main__`。(2) `test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter`：`.gpx` 的斷言只豁免與 TX-ING-NONE-SELECTED 原文完全相等的字串；磁碟代號與路徑樣式的斷言仍適用於每一個字串。(3) `test_r41_1_…`：`AUTHORIZED_LINES` 加入 `tests/test_app_page.py` 在 APP-2 版本（`635b077`）第 321、511 行的原文與 ING-3 的新行；`APP2_PAGE_TEST_SHA256` 不重算；期望的起始行由修改後的測試算出，預期是 `[321, 511, 1045, 1160, 1448]`，不符時停止並回報。細節見該 decision record 第 2～4 節。SPEC-APP 的 phase acceptance 不因此重開（§14） |
| CL-ING-8 | DD-ING-13；DD-ING-9 的 `invalid_rows`；ING-3 AC(5) | TX-ING-INVALID-ROWS：`這次的檔案無法建立個人配速表，Profile 沒有變更。` `UpdateRefused("invalid_rows")` 與其他兩個拒絕相同：以 `st.warning` 顯示這段文字；`st.status` 的標題是「Profile 沒有更新」；保存區不變，不清除結果；不顯示 TX_APP_INTERNAL |
| CL-ING-9 | DD-ING-12 (4)、DD-ING-13；ING-3 AC(6) | TX-ING-CLARIFY-CANCELLED：`Profile 已更新或目前無法讀取，先前的追問已取消；請再按一次「規劃」。` 在待回覆的追問因摘要的 `pace_version` 與追問時不同而取消、且表單沒有修改時顯示。同一次執行中表單也已修改（SS-7）時，只顯示 TX-APP-CLARIFY-CANCELLED。取消的行為不變 |
| CL-ING-10 | DD-ING-12 (4)、DD-ING-13；ING-3 AC(6) | 摘要讀取不到（`StoreBusy`、`StoreInconsistent` 或其他例外）時，目前的版本視為未知、與存下的版本不同（fail closed），已有的結果標為過期。這時的過期理由是 TX-ING-STALE-UNREADABLE：`目前無法讀取 Profile，無法確認這個結果所用的配速表是否仍是目前的版本。` 版本可讀取而不同時，理由仍是 TX-ING-STALE-PROFILE。Profile 的理由在欄位變更的理由之前 |

## 19. Clarifications（2026-12-03，SING-AC2 的歸屬；`decision-20261203-spec-ing-sing-ac2.md`）

本節只新增，不修改上面的文字。

| ID | 補充的對象 | 內容 |
| --- | --- | --- |
| CL-ING-11 | §6（新增 Ticket ING-4）；§9 SING-AC1、SING-AC2、SING-AC3；§10 | **ING-4 SING-AC2 的整合測試**（Formal，SPEC-ING 的第四張 Ticket；§6.0 全文適用，含 CL-ING-6）。**範圍**：以一個測試函式實作 §9 SING-AC2 的 (a)～(f)，依序執行，不增減步驟；只寫測試，不修改產品程式。**檔**：只新增 `tests/test_ing_integration.py`；可以**匯入**（不修改）`tests/app_support.py`（含 `StoreBackend`）、`tests/history_synthetic.py` 與既有的測試輔助；缺少的輔助寫在新檔內。**AC**：(1) AppTest 執行 `page.render`，後端是 `StoreBackend`，保存區在 `tmp_path`；(a)～(d) 與 (f) 在**同一個**保存區、同一個 AppTest session 中依序執行，中間不重建狀態；(e) 以 `seed_store`（合成的行程對照表、`tmp_path` 的 GPX 資料夾、`reserved_hashes` 檔中含一個有雜湊的合成保留項目）另建保存區，以另一個 AppTest 上傳。(2) 各步驟的核對：(a) 空的保存區 → TX_U6_NO_GPX；(b) 上傳 3 個可讀取、互不重複的合成檔 → `store.json` 與摘要的版本是 `user-01`，畫面上的摘要數字與類別表等於以同樣的 3 個檔、預設 `IngestParams` 建立的公開列，直接呼叫 `pace.build_pace_table(..., min_segments=30)` 再經 `profile_summary_from` 得到的值（不得以 `store.current()` 的結果作為期望值）；(c) 同樣位元組、不同的 `synthetic-` 檔名重新上傳 → TX-ING-RESULT 新增 0 個、清單的 `trip_id` 與雜湊對應不變、版本仍是 `user-01`、`pace/` 沒有新檔；(d) 1 個新的合成檔 → `user-02`、新代號是既有最大號加 1、既有代號不變；(e) 上傳與保留項目位元組相同的檔 → 判定 `reserved`、TX-ING-RESULT 略過 1 個、版本不變，該代號不在配速表表頭的 `trip_ids`，摘要的趟數不含它；(f) 以測試後端完成一次規劃之後上傳 1 個新檔 → 過期提示含 TX-ING-STALE-PROFILE，舊結果仍顯示，`start_plan`、`continue_plan`、`new_context` 的呼叫次數不變。(3) 突變（在 repository 外的副本，只執行新檔）至少三個，都必須使新測試失敗：`plan_merge` 不判定 `content` 重複；不判定 `reserved`；存結果時不存 `pace_version`。(4) 完整 pytest 通過。**依賴**：ING-3 結案。**高風險類別**：不修改產品程式；測試涉及上傳與保留項目的路徑，只用合成資料（H-2、H-3 的測試面，判定同 ING-2、ING-3 的測試部分）。**結案**：依 orch-default §7，與 ING-1～3 相同（含 R1）；SIA 不取代 ING-4 的 R1，ING-4 的 R1 也不是 SIA。**SING-AC1** 改為 ING-1～ING-4 依 orch-default §7 結案。**SING-AC2** 的 evidence 是 ING-4 結案的 subject 中的這個測試。**SING-AC3** 的 `<SPEC-ING 基線>` 是 `b0e064c`（SPEC-ING v1 derive 的 commit），`<最終 subject>` 是 SIA 派工時的整合 subject（ING-4 結案之後） |

## 20. Clarifications（2026-12-04，W-ING-SEED 的 C-1、C-2；`decision-20261204-ing-seed-qda.md`）

本節只新增，不修改上面的文字。

| ID | 補充的對象 | 內容 |
| --- | --- | --- |
| CL-ING-12 | DD-ING-11 第三步；ING-2 AC(10) 的 `role_status` 項；ING-1 `seed_state` | DD-ING-11「任何項目有 `role_status` 且不是 `confirmed` → 拒絕」**更正為**：任何項目（`pace` 與非 `pace`）有 `role_status` 鍵，而且值不是字串，或 `value.strip().casefold() == "provisional"` → 拒絕（`seed_store`：`SeedRefused("role_status")`；`seed_state`：`StoreFormatError("role_status")`）。沒有這個鍵，或值是其他任何字串（含空字串、`confirmed`、說明文字），都不因此拒絕；`seed` 不把 `role_status` 當作角色已確認的證據。角色已確認是呼叫者的前提：以真實資料執行時，先以 `rule_b_file_sha256` 核對對照表等於角色已確認並經 R0 核對的檔（W-ING-SEED 步驟 1）。判定的位置與 DD-ING-11 的其他步驟不變。ING-2 AC(10) 的「`role_status` 不是 `confirmed` → 拒絕」依此讀。實作與測試由 Lightweight work item **W-ING-SEED-FIX** 進行（該 record 第 3 節；H-2、H-3，R1 必要，W-ING-SEED 重跑之前 closure）。#79、#80 與 SPEC-ING 的 phase acceptance 不重開 |
| CL-ING-13 | 第 7 節 W-ING-SEED (2)、(3) | W-ING-SEED 的 cycle 2（重跑）：步驟 1 重做（對照表雜湊 `9928eba0…cceb6`，不符就停止）；步驟 2 **不執行**，cycle 1 寫出的 `data/private/reserved_hashes.json` 沿用，不得重算、覆寫或以 `seed` 以外的方式開啟（D-46 是一次性讀取）；cycle 1 建立的空資料夾 `data/private/profile/` 沿用，不刪除、不重建，Executor 不檢查它，是否為空由 `seed` 自己核對。第 7 節 (3)「執行前必須不存在而由本項建立」只適用於 cycle 1。`seed` 以 `store_folder` 或 `reserved_hashes` 拒絕時停止並 route 至 DA；移除資料夾或重新讀取那 5 個檔需要 acceptor 的新授權（RB-7）。重跑在 D-46、D-47 的範圍內，不需要 acceptor 的新答案。派工契約見該 record 第 4 節 |

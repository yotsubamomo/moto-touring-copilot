# Decision record — CONF-2（#83）的 DA concern：出發錨點作為起點、公路代號的錨點、沿用的合成 fixture 的時刻

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue83-qda` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator：CONF-2（Issue #83）R1 之前的 DA 裁決請求 |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md`，`b8ced6e`）→ Issue #83（CONF-2） |
| 讀過的證據 | 實作 `29a9659`（`src/moto_copilot/product/resolver.py` 全部的類別與第 130～243 行；`product/__init__.py` 未另讀）；worklog `9ec82ce` 的 `docs/governance/records/worklog/issue-83.md`（blob SHA-256 `e01a9cfd…8ebd`，第 6、7、8.1、8.2、10、11 節）；`derivation-spec-conf.md` DD-CONF-3、DD-CONF-7、§6.0、§6.2、§6.5、§12；`src/moto_copilot/routing/request_key.py`（全文）；`src/moto_copilot/planner/understand.py`（第 235、310、384 行附近：UN-1 在騎士從出發錨點出發時產生 `kind = start_anchor` 的起點）、`planner/llm/prompts.py` 第 214～216 行（UNDERSTAND 的規則：「origin 是 start_anchor 或 kind 為 landmark 的代號」）、`planner/profile.py`（PD-PRO 的 `start_anchor`、`check_vocabulary_for_profile`）、`planner/types.py` 第 232～249 行；worklog `20261128-e2-route.md` 第 71 行（E2 的 `definitions` 形狀）。Executor 的「16582 passed」「12/12 KILLED」等是待驗證的主張，本 record 沒有重新執行 |
| **結論** | **C-1：derivation 的缺口，需要 CONF-2 的 targeted correction（R1 之前）。** DD-CONF-7 (2) 的字面規則使正式入口無法規劃從出發錨點出發的行程，與 SPEC-PLN 的 UN-1、UNDERSTAND 的規則與 DD-CONF-3「錨點檔可以含出發錨點的座標」矛盾；以 CL-CONF-1 補上，`ProductResolver` 另收 Profile 的 `start_anchor`。**C-2：確認，在契約內，揭露並寫入 CL-CONF-2；不需要 correction。** **C-3：在契約內，以 CL-CONF-3 釐清 §6.0；不需要 correction。** 搜尋規則的偏離：照實記錄，不需要 correction。另確認 worklog 的 D-1、D-3 在契約內。不改變 accepted 語義；沒有 escalation |

## 1. C-1：出發錨點作為起點

**問題。** DD-CONF-7 (2) 寫「`origin`、`destination`、`via` 的每一個 `ref_id` 與非 null 的 `entry_ref_id` 都必須在詞彙表中**且**在錨點檔中」。出發錨點是 Profile 的 `start_anchor`（PD-PRO），依 `check_vocabulary_for_profile`（CL-PLN-13 (3)）一定**不在**詞彙表中；`ProductResolver` 的參數沒有 Profile。照字面，UN-1 在騎士從出發錨點出發時產生的請求一律是 `routing_unavailable`。

**裁決：這是 derivation 的缺口，不是原意。**

1. SPEC-PLN 的契約明確允許出發錨點當起點：`planner/llm/prompts.py` 的 UNDERSTAND 規則「origin 是 start_anchor 或 kind 為 landmark 的代號」，`planner/understand.py` 以 `_place_ref("start_anchor", anchor.ref_id, anchor.name)` 產生起點。DD-CONF-7 是這個契約的下游，不能使它的合法輸出一律失敗。
2. DD-CONF-3 (2) 寫明錨點檔「可以含出發錨點的座標」，DD-CONF-3 (1) 的 Rider Profile 檔有 `start_anchor`；本 DA 寫 DD-CONF-7 (2) 時漏寫了它的例外。
3. Executor 照字面實作、以測試固定並回報，而沒有自行放寬，是正確的做法。

**修改（CL-CONF-1，附加在 `derivation-spec-conf.md` 第 16 節）：在 CONF-2 以 targeted correction 處理，R1 之前完成。** 理由：參數屬於 `ProductResolver` 的介面，CONF-1、CONF-5 都還沒有開始，CONF-5 的檔表也不含 `resolver.py`；現在改，R1 審查的就是最終的介面，CONF-5 只需要傳入值。

- **檔**：`src/moto_copilot/product/resolver.py`、`tests/test_product_resolver.py`、`docs/governance/records/worklog/issue-83.md`（只追加）。
- **介面**：`ProductResolver(store, anchors, vocabulary, gpx_holder, engine=None, *, start_anchor=None)`。`start_anchor` 是 `None`，或 `kind = start_anchor` 的 `planner.profile.PlaceOption`（Profile 的 `start_anchor`）。型別或種類不符 → 建構時固定訊息的 `TypeError`／`ValueError`；它的 `ref_id` 也是詞彙表中的代號 → 建構時固定訊息的 `ValueError`（CL-PLN-13 (3) 的同一條件，防止代號混淆）。`repr` 只多一個 `start_anchor=0|1`。
- **規則**：**只有起點**可以是出發錨點。起點的 `kind` 是 `start_anchor`、`ref_id` 等於建構時給的 `start_anchor.ref_id`、`entry_ref_id` 是 null，而且錨點檔有這個代號 → 接受；給 `request_key` 的地點是 `{"ref_id": …, "entry_ref_id": None}`，`definitions` 含它的錨點（與其他地點同樣原值放入）。名稱不比對（名稱不進 `request_key`）。其他情形照舊 `routing_unavailable`、不呼叫 `get_route`：建構時沒有給 `start_anchor`；代號不同；錨點檔沒有它；請求的 `kind` 不是 `start_anchor`（例如以 `landmark` 帶出發錨點的代號）；出發錨點出現在終點或 via。`waypoints` 照舊只來自 via（WP-1 不含起點）。
- **新增的 AC 文字（CONF-2 AC(10)）**：「(10) CL-CONF-1：以合成的 `start_anchor`（`kind = start_anchor`、代號不在詞彙表、錨點在 10°N、20°E 附近）建構的 resolver，起點是它的單向與來回請求各一，`ResolvedRoute.route` 等於 `get_route` 直接以同一個 `EngineRouteRequest`（`definitions` 含出發錨點的錨點）在 Snapshot Mode 的結果；建構時沒有給 `start_anchor`、請求的代號不同、錨點檔沒有它、請求的 `kind` 不是 `start_anchor`、它出現在終點或 via → `routing_unavailable`，`get_route` 的呼叫次數是 0；`start_anchor` 不是 `PlaceOption`、種類不是 `start_anchor`、代號在詞彙表中 → 建構時固定訊息的例外，訊息不含代號或座標。突變：拿掉代號的比對（任何 `kind = start_anchor` 的起點都接受）必須被殺死。」worklog 第 7 節的 D-2 改以追加的方式記為「由 CL-CONF-1 取代」；既有固定 D-2 行為的測試案例改為「建構時沒有給 `start_anchor`」的案例（保留）。
- **CONF-5 的接線**（不改 CONF-2）：CONF-5 建立 `ProductResolver` 時傳入 `start_anchor=<Rider Profile 檔的 start_anchor>`（DD-CONF-15 (2)）；CONF-5 的 Issue 加一條 AC：「(14) CL-CONF-1：正式入口以 Profile 的 `start_anchor` 建構 resolver；合成的 Profile 有出發錨點、錨點檔與合成快照也有它時，從它出發的合成行程得到 PlanResult；Profile 沒有出發錨點時，從出發錨點出發的請求不會被產生（UN-1），resolver 以 `start_anchor=None` 建構。」CONF-1 不受影響（`files.py` 的錨點檔格式本來就可以含任何代號）。
- **高風險**：H-2（判定 3.2 第 1 項：路線來源使用出發錨點的錨點）。在 Snapshot Mode 中出發錨點的座標只進入本機的 `definitions` 與 `request_key` 的指紋，不送往任何第三方；它的快照（若有）放在呼叫者設定的快照資料夾，依 RB-7 不進 git（W-LIVE-2 的明確路徑）。沒有 CONF-7 時，從出發錨點出發的行程只在已有對應快照時可以規劃，否則是 `snapshot_missing`（DD-CONF-9 的說明照舊）。W-LIVE-2 使用 D-23 的公開路線，不需要出發錨點。

## 2. C-2：公路代號的錨點與錨點值的一致性

**確認，在契約內；不需要 correction。** 讀 `routing/request_key.py`：`_place` 對 `ref_id` 與非 null 的 `entry_ref_id` **都**要求 `definitions` 中有定義，指紋是該定義的 canonical JSON 的 SHA-256 前 16 字元。因此：

- (a) 公路目的地的**公路代號本身**也必須在錨點檔中。它的值只是 `request_key` 用的定義（CL-R1-2「定義的內容由詞彙表的 Spec 決定」）；路線請求中公路的**位置**仍是進入端的錨點（DD-CONF-7 (6)、DD-CONF-17）。DD-CONF-3 (2) 的格式（任何 `ref_id` → `{lat, lon}`）已經涵蓋，不需要改格式。
- (b) 只有以**同一份定義**（相同的數值、相同的 JSON 型別、只有 `lat`、`lon` 兩個鍵）建立的快照，Snapshot Mode 才找得到。E2 的 W-E2-ROUTE 以 `{lat, lon}` 的形狀建立請求（`20261128-e2-route.md` 第 71 行，地標對地標，沒有公路目的地）；值是否與 W-LIVE-2 的錨點檔逐位相同，仍是 TI-CONF-E2KEY 的 NOT VERIFIED。

處置：CL-CONF-2 寫明 (a)、(b)，TI-CONF-E2KEY 與 TI-CONF-LIVE2-FILES 增列「錨點檔的值必須逐位等於建立快照時的定義，含公路代號本身」。Executor 的 D-4（錨點值原樣放入、不轉型）是正確的做法，予以確認。

## 3. C-3：AC(7) 沿用的合成世界是 2026 年

**在契約內；不需要 correction。** §6.0 的「時間使用 2030 年的合成時刻」的目的，是使 Ticket **新產生**的資料不可能與騎士真實的騎乘日期混淆。AC(7) 沿用的是追蹤中、已經過審查而確認為合成的 fixture（`tests/test_integration_pln.py` 的合成世界，座標在 0°N、0°E 的 1 度以內，DM-1 的範圍），沒有新產生任何帶日期的資料，也沒有私有內容。以 CL-CONF-3 釐清：2030 年的規則適用於 Ticket 新產生的合成資料；沿用追蹤中既有的合成 fixture 時保留它們原本的時刻，worklog 必須寫明沿用的 fixture 與理由（#83 的 D-9 已寫明）。Reviewer 不需要以此要求另建 2030 年的世界。

## 4. 搜尋規則的偏離

worklog 第 8.1 節：一次 Grep 以 repo 根目錄為路徑、以 glob `app/**/*.py` 過濾；結果只有 `app/mtc_demo/` 兩個追蹤中的檔的 5 行，沒有 `data/` 的內容；`app/` 也不在 CONF-2 派工列出的可讀路徑中。這違反 §6.0「每一次搜尋都指定明確的路徑」的程序規則，但沒有讀到私有資料或憑證，產出不依賴那 5 行（WP-1 的形式依 `routes/checkpoints.py`）。**不需要 correction**；Orchestrator 在 run record 照實記錄，R1 只需確認 worklog 已如實揭露。

## 5. 另外確認的 worklog 決定

- **D-1**（起點與 via 只接受 `landmark`、終點是 `landmark` 或帶自己進入端的 `road`、請求的 `kind` 必須等於詞彙表的種類）：比 DD-CONF-7 (2) 的字面嚴格，只拒絕 UN-1 不會產生的請求，屬 H-4 的 fail closed，**在契約內**。CL-CONF-1 在其上加一個例外（起點可以是建構時給的出發錨點）。
- **D-3**（有引擎時建構就拒絕）：在 CONF-7 之前是 fail closed，**在契約內**；CONF-7 依 DD-CONF-17 移除。

## 6. 是否改變 accepted 語義；escalation

**不改變。** CL-CONF-1 使 DD-CONF-7 符合 SPEC-PLN 已接受的 UN-1 與 DD-CONF-3 的原意；CL-CONF-2、CL-CONF-3 是釐清（治理 §5.3 第 2 類）。**Escalation：沒有。** E-DA/D1 不成立：出發錨點的處理只有「依 UN-1 接受」一種與上位契約一致的做法（另一個選項「收整個 `RiderProfile`」的後果相同，本 DA 選擇只收 `start_anchor` 以縮小 resolver 依賴的資料）；E-DA/D2 不成立：本 DA 先前的決定沒有被 FA ruling 或 Reviewer finding 推翻，這是本 DA 自己的 derivation 中的遺漏，由本 record 補正。

## 7. 受影響的 work items

- **CONF-2（#83）**：targeted correction（第 1 節），R1 在 correction 之後派工；R1 的範圍含 CL-CONF-1～CL-CONF-3 與 AC(10)。
- **CONF-5**：Issue 建立時加入 AC(14)（第 1 節）與 CL-CONF-1。
- **W-LIVE-2**：TI-CONF-E2KEY、TI-CONF-LIVE2-FILES 增列 CL-CONF-2 (b)。
- **CONF-7**：沒有影響（出發錨點作為位置送往路線服務時，照 H-2 判定 3.2 第 3 項「以出發錨點代替住家」）。

## 8. 執行紀錄

只用 Read、Grep（都指定明確的路徑）讀取上列證據；沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`，沒有對任何名為 `data` 或 `.env` 的路徑做任何操作；沒有執行測試或任何指令；沒有網路或 API 請求；沒有修改實作、測試、worklog 或其他人的檔；沒有派工 subagent。本 record 與 `derivation-spec-conf.md` 第 16 節由 Orchestrator 核對後 commit（本次環境的 Bash 不可用）。

Decision: #83 C-1 是 DD-CONF-7 (2) 的 derivation 缺口——以 CL-CONF-1 補正：`ProductResolver` 另收 Profile 的 `start_anchor`（keyword，預設 None），只有起點可以是它（代號相同、`kind = start_anchor`、錨點檔有它），由 CONF-2 在 R1 之前以 targeted correction 修改 `resolver.py` 與測試並新增 AC(10)，CONF-5 傳入值並新增 AC(14)；C-2 確認（公路代號本身也需要錨點；快照只在定義逐位相同時命中），寫入 CL-CONF-2 並增列到 TI-CONF-E2KEY、TI-CONF-LIVE2-FILES，不需要 correction；C-3 在契約內（§6.0 的 2030 年只適用於新產生的資料，CL-CONF-3），不需要 correction；搜尋規則的偏離照實記錄，不需要 correction；D-1、D-3 在契約內；不改變 accepted 語義；沒有 escalation。

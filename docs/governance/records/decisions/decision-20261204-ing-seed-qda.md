# Decision record — W-ING-SEED 的 C-1（`role_status` 拒絕）與 C-2（重跑的前提）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-ing-seed-qda`（v1） |
| 日期 | 2026-12-04 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator，run record `run-20261127-oc1-run7.md` 事件 374 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）AB-3、AB-1（間接）、AB-10 |
| 上位的 derived contract | SPEC-ING v1（`derivation-spec-ing.md`）DD-ING-11、ING-2 AC(10)、第 7 節 W-ING-SEED；phase acceptance `decision-20261203-spec-ing-phase-acceptance.md` |
| 受審狀態 | branch `oc1-run7-e2`，HEAD `858e576`；工作樹有 CONF-5 Executor 未提交的 `app/`、`src/moto_copilot/product/` 修改（不屬本 record） |
| 輸入 | W-ING-SEED worklog `worklog/20261204-ing-seed.md`（`858e576`）全文 |
| **結論** | (1) **C-1：DD-ING-11 的 `role_status` 判準是本 DA 的契約缺陷**，不是資料的問題：`confirmed` 這個值沒有任何寫出對照表的程式會產生，而且 E1 的對齊檔中 `role_status` 依構造就不描述目前的角色。**CL-ING-12** 把判準更正為「`role_status` 存在時，不是字串、或去掉前後空白並 casefold 後等於 `provisional` → 拒絕；其他一律不因此拒絕」，角色已確認改由呼叫者以對照表雜湊綁定證明。(2) 修正由新的 Lightweight work item **W-ING-SEED-FIX** 進行（`history/ledger.py`、`history/store.py` 與兩個測試檔），涉及 H-2、H-3，**R1 必要**，而且必須在 W-ING-SEED 重跑之前 closure。(3) **C-2：CL-ING-13**——重跑沿用 cycle 1 建立的空保存區資料夾與保留雜湊檔：不刪除、不重建、不重算；保存區是否為空由 `seed` 自己核對；保留雜湊檔**不得重算**（D-46 是一次性讀取）。(4) **不需要 acceptor 的新答案**：重跑的讀寫都在 D-46、D-47 的範圍內，沒有 RB-3、RB-4 的事項。(5) 不改變 Outcome Contract 的 accepted 語義；在 OC-1 boundary 內；沒有 escalation。W-ING-SEED 仍是 **BLOCKED**，保存區**沒有建立** |

## 1. 問題與事實

**問題。** W-ING-SEED 的 `seed` 以 exit 2 `refused: role_status` 拒絕（worklog 第 3.3 節）。DD-ING-11 與 `seed_store` 規定任何項目有 `role_status` 且不是 `confirmed` 就拒絕。E1 凍結使用的對齊檔 `data/private/e1_freeze/trip_manifest_e1.json` 的 21 個項目都有 `role_status`，共 2 種字串值，沒有一個等於 `confirmed`、`provisional` 或 `run_m1b.py` 第 70 行的文字（worklog 第 3.4 節的計數）。W-ING-SEED 要怎麼繼續。

**事實（只依原始碼與紀錄；本 DA 沒有讀取 `data/`，也沒有執行任何程式）。**

1. **`role_status` 是 Spike 時期的自由文字欄位。** `experiments/m1b_spike/run_m1b.py` 第 63～70 行寫出 Spike 的對照表：被排除的項目沒有 `role_status`；其他項目是一段說明文字（第 70 行）。整個 repo 對 `role_status` 只定義了一個有意義的值：`provisional`。`ingest/__main__.py` 第 253、270～271 行只在值**等於** `provisional` 時印出「Confirm roles before building a pace table」；`experiments/e1_prep/prefreeze_checks.py` 第 79、280～281 行的 R0 只**計數** `provisional`，不作判定（`decision-20261120-e1-freeze-preparation.md` 第 5.1 節第 146 行）。**沒有任何寫出對照表的程式會寫出 `confirmed`。** `confirmed` 第一次出現在 DD-ING-11，之後只出現在 ING-1、ING-2 與 ING-4 的合成測試中。
2. **現有的對照表不是現行 `run_m1b.py` 原樣寫出的版本。** 現行 `run_m1b.py` 不給被排除的項目 `role_status`，而對齊檔的 21 項都有；值也不是第 70 行的文字。產生這兩種值的程式或步驟在 repo 中找不到：**NOT VERIFIED**（要知道需要讀私有資料或 repo 外的紀錄，本 record 不需要知道）。
3. **對齊檔中的 `role_status` 依構造就不描述目前的角色。** `prefreeze_checks.py` 的 `align_roles`（第 334～343 行）只改 `trip_role`，其他欄位原樣複製（`decision-20261120-e1-freeze-r0-shape.md` CL-R0-2）。W-FREEZE 重跑時，`align-roles` 改了 7 項的 `trip_role`（6 趟角色交換、被排除那一趟由 `null` 改為 `excluded`；`worklog/20261120-e1-freeze.md` 第 156、200 行）。所以至少這 7 項的 `role_status` 描述的是 Spike 時期的角色（18／2），不是 16／4／1。即使它的值是 `confirmed`，也不能作為目前角色已確認的證據。
4. **目前的角色已經以 `role_status` 以外的方式確認。** (a) acceptor 2026-11-20 的裁決「16／4／1 維持預定分配」（freeze preparation record 第 0 節；第 146 行把它視為 C-19-3 所需的角色確認）；(b) W-FREEZE 以對齊檔重跑 R0 得到 PASS（D1～D3、M1～M5 全部 OK，保留清單雜湊 `17c33336…8c02`；`worklog/20261120-e1-freeze.md` 第 157 行），對齊檔的規則 B SHA-256 是 `9928eba0…cceb6`（同檔第 156、232 行）；(c) W-ING-SEED 步驟 1 核對同一個雜湊得到 `match`（worklog 第 3.1 節）。所以 `seed` 的輸入就是角色已確認並由 R0 核對過的那一個檔，以位元組雜湊綁定。
5. **拒絕發生在任何私有檔的開啟之前。** `store.py` 第 625～633 行：保存區資料夾的核對、`load_manifest`、`role_status` 判定依序進行，`_load_reserved_hashes`、`check_pace_entries`（列出 GPX 資料夾）、任何 GPX 的開啟與 `ProfileStore.create` 都在之後。這與 worklog 第 3.3 節的程式閱讀一致（本 DA 重讀確認；沒有以開檔紀錄觀測）。
6. **`seed_state`（ING-1，`ledger.py` 第 351～352 行）有同一條判準**，`seed_store` 第 655～656 行把 `role_status` 傳給它。兩處必須一起更正，否則 `seed_store` 的更正會在 `seed_state` 以 `manifest` 拒絕。

## 2. C-1 的裁決（CL-ING-12）

**判定：這是 DD-ING-11 的契約缺陷，由本 DA 更正（治理 §5.3 第 2 類：DA derive 的實作層細節）。** DD-ING-11 要求一個沒有任何來源會寫出的值，並把一個依構造就可能過時的欄位當作角色確認的證據。ING-1、ING-2 的實作與 audit 都忠於 DD-ING-11；缺口在契約，不在實作，不重開 #79、#80，也不重開 SPEC-ING 的 phase acceptance（SING-AC1～AC6 不受影響：SING-AC5 的「只開啟 `pace` 項目」與 `role_status` 無關）。

**CL-ING-12（更正 DD-ING-11 的第三步與 ING-2 AC(10) 的對應項）。**

1. `role_status` 的判定改為：對照表中**任何**項目（`pace` 與非 `pace` 都算）有 `role_status` 鍵，而且
   - 值不是字串（`null`、數字、布林、陣列、物件）→ 拒絕；或
   - 值是字串，且 `value.strip().casefold() == "provisional"` → 拒絕。
   
   拒絕的理由碼仍是 `role_status`（`seed_store` 的 `SeedRefused("role_status")`；`seed_state` 的 `StoreFormatError("role_status")`）。`SEED_REFUSALS` 不變。
2. 沒有 `role_status` 鍵，或值是其他任何字串（含空字串、`confirmed`、任何說明文字），都**不因此拒絕**。`seed` 不解讀自由文字，也不把 `role_status` 當作角色已確認的證據。
3. **角色已確認是呼叫者的前提**，不是 `seed` 的判定。以真實資料執行時，呼叫者必須先以 `contracts.freeze_manifest.rule_b_file_sha256` 核對對照表的雜湊等於角色已確認、並經 R0 核對的那一個檔（W-ING-SEED 的步驟 1：`9928eba0…cceb6`），不符就不執行。
4. 判定的位置與順序不變：`load_manifest` 之後，`_load_reserved_hashes`、`select_pace_trips`、`check_pace_entries` 與任何開檔之前。`seed_state` 對每一項套用同一條規則。
5. 不改變 DD-ING-11 的其他任何一步（保存區必須存在且為空、保留雜湊檔的規則、只開啟 `pace` 項目、非 `pace` 項目不開啟／不雜湊／不 stat、角色對應、`trip_id` 原樣保留、只印計數）。

**理由。**
- `provisional` 是 repo 中唯一被定義為「角色尚未確認」的值，`ingest` 與 R0 都以它為標記；`seed` 對它拒絕，與既有工具的語義一致，而且比 `ingest`（只印提示）更嚴格。去掉前後空白並 casefold 後比較，只是讓同一個標記的大小寫或空白變體也被擋下（fail closed）。
- 非字串的值無法判斷是否為上述標記，拒絕（fail closed）。
- 角色確認的真正證據是 acceptor 的裁決加上 R0 PASS，並以位元組雜湊綁定到輸入檔（第 1 節第 4 項）。這比任何自由文字欄位都強，而且已經是 W-ING-SEED 契約的一步。

**考慮過而不採用的做法。**

| 做法 | 不採用的理由 |
| --- | --- |
| (B) 由授權的步驟產生另一份 `role_status` 全為 `confirmed` 的私有對照表 | 多一份由私有資料導出的檔（RB-7(3) 的暴露面變大），需要新的一次性程式與新的 RB-7 授權（D-47 的明確路徑只有對齊檔）；新檔的雜湊不再等於 R0 核對過的 `9928eba0…`，角色確認的綁定反而斷掉；而寫入 `confirmed` 只是把結論抄進一個欄位，沒有增加任何證據 |
| (C) 完全拿掉 `role_status` 的判定 | 失去與 `ingest`、R0 一致的 `provisional` 標記檢查；同樣的修改量，(A) 嚴格較安全 |
| (D) 在 `seed` 加一個必填的 `--manifest-sha256`，由程式自己核對雜湊 | 改變 DD-ING-11 的介面與 `__main__.py`，增加測試面；所提供的保護與 W-ING-SEED 步驟 1 相同（期望值仍由呼叫者給定）。不必要 |

**採用 (A)＝CL-ING-12。** 以上做法的後果不同，但現有證據足以裁決：(A) 在私有資料的暴露面、需要的授權與修改量上都不比其他做法差，安全性不低於 (C)、(D)。

## 3. W-ING-SEED-FIX（Lightweight，新的 work item）的契約

| 項目 | 內容 |
| --- | --- |
| Lane | **Lightweight**。已結案工作（ING-1 #79、ING-2 #80，SPEC-ING phase acceptance 之後）的單點修正，作為新的 work item（Bindings 第 4 節；前例 `decision-20261120-e1-freeze-r0-shape.md` 第 3 節的 W-PREP-2）。一個 execution unit；不建立新的設計基線（治理 §3.6-A）。不是 #79、#80 的 targeted correction，不重開它們 |
| Contract reference | OC-1 AB-3、AB-10；SPEC-ING v1 DD-ING-11 經本 record **CL-ING-12** 更正（`derivation-spec-ing.md` 第 20 節）；本 record 第 2、3 節。不需要 acceptor 的新指示：修正只用合成資料，在已接受的 OC-1 與 SPEC-ING 範圍內 |
| 派工 | `gov-executor`（fresh context） |
| 基線 | 派工時的 HEAD（記入 worklog）；`history/` 在工作樹與 HEAD 相同（`git diff --quiet -- src/moto_copilot/history` exit 0），否則停止 |
| 可以修改的檔 | `src/moto_copilot/history/ledger.py`（只限 `seed_state` 的判定與其 docstring）、`src/moto_copilot/history/store.py`（只限 `seed_store` 的判定與其 docstring）、`tests/test_history_ledger.py`（只限 `test_seed_refuses_a_role_status_other_than_confirmed` 與新增的 seed 測試）、`tests/test_history_seed.py`（只限 `test_ac10_a_role_status_other_than_confirmed_refuses` 與新增的測試）；worklog `docs/governance/records/worklog/20261204-ing-seed-fix.md`（新）。修改的既有斷言在 worklog 逐項列出理由 |
| 不得修改 | `derivation-spec-ing.md` 第 6.0 節的全部禁止項照樣適用（含 CL-ING-6）：FM-6 的 16 個檔、`ingest/`、`pace/`、`contracts/`、`experiments/`（全部）、兩個 `prompts.py`、`budget.py`、`transport.py`（D-39）；`history/` 的其他檔與其他函式；`history/__main__.py`；其他測試（含 `tests/test_ing_integration.py`、`tests/test_history_store.py`、`tests/test_history_reading.py`、`tests/history_synthetic.py`）；`app/`、`src/moto_copilot/product/`（CONF-5 正在修改）；`DESIGN.md`、`README.md`、`docs/`（自己的 worklog 除外）；GitHub Issues |
| 私有資料 | 第 6.0 節的私有資料、合成資料、網路與費用規則照樣適用：不讀取、不列出、不搜尋 `data/` 與 `.env`，不對任何名為 `data` 或 `.env` 的路徑使用 `ls`、`test`、`find`、`cat`、`stat`；測試只用 `tmp_path` 與合成資料；合成的 `role_status` 文字必須以 `synthetic` 開頭，不得試圖重現真實對照表的值；不執行 `experiments/` 的任何腳本；`cd` 或 `git worktree add` 失敗就停止 |
| AC | (1) **`seed_state` 接受**：`role_status` 缺少、`"confirmed"`、`""`、`"proposed"`、`"Confirmed"`、兩種不同的 `synthetic…` 說明文字，在 `pace` 與非 `pace` 項目上都不拒絕，角色對應與排序同既有測試。(2) **`seed_state` 拒絕**（`StoreFormatError`，`rule == "role_status"`）：`"provisional"`、`"Provisional"`、`"PROVISIONAL"`、`" provisional\n"`，以及非字串 `None`、`0`、`True`、`[]`、`{}`；分別放在一個 `pace` 項目與一個非 `pace` 項目上。(3) **`seed_store` 接受真實形狀的合成對照表**：每一個項目（`pace`、`holdout`、其他角色）都有 `role_status`，共兩種不同的 `synthetic…` 字串值，沒有一個等於 `confirmed` 或 `provisional` → 成功，`pace_version` 是 `user-01`，`status()` 的各角色趟數與雜湊未知的趟數等於期望；非 `pace` 的合成 GPX 從未被開啟、stat 或查詢短檔名（既有的 `Touches`）；以 `main(...)` 執行 `seed` 時標準輸出只有計數（沿用既有的掃描：合成檔名、路徑、雜湊、代號都不出現）。(4) **`seed_store` 拒絕**：`provisional` 的變體分別在 `pace`、`holdout`、其他角色的項目上，以及一個非字串值 → `SeedRefused("role_status")`；任何 GPX 都沒有被開啟、stat 或查詢短檔名，GPX 資料夾沒有被列出，保留雜湊檔沒有被開啟（以 `Touches` 或 audit hook 核對其檔名），保存區資料夾仍是空的。(5) 判定的順序：保存區不是空的而且有 `provisional` 時，理由是 `store_folder`；對照表不合格而且有 `provisional` 時，理由是 `manifest`（判定位置不變）。(6) 既有的 seed、store、ledger、reading 與 `tests/test_ing_integration.py` 的測試不修改而通過（`confirmed` 仍被接受）。(7) **突變**（在 repository 外的副本，只執行修改的兩個測試檔），每一個都必須使至少一個新測試失敗：M-a 判準改回 `!= "confirmed"`；M-b 拿掉判定；M-c 只比較原值（沒有 `strip`、`casefold`）；M-d 接受非字串；M-e 只對 `pace` 項目判定；M-f 只改 `seed_store` 而 `seed_state` 維持原判準（AC(3) 必須以 `manifest` 拒絕而失敗）。(8) `git diff --name-only <基線>..HEAD` 只有上列 4 個檔與 worklog；`git diff --stat <基線>..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner` 是空的；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` 是 0。(9) `.venv/Scripts/python.exe -m pytest -q tests/test_history_ledger.py tests/test_history_seed.py tests/test_history_store.py tests/test_history_reading.py tests/test_ing_integration.py` 全數通過，輸出記入 worklog。(10) **完整 pytest** 全數通過才可結案；必須在工作樹沒有其他 work item 未提交的追蹤檔修改時執行（`git status --short` 只剩既知的未追蹤 `docs/review/ui-delta-review-20261120.zip`）。CONF-5 仍有未提交的修改時，Executor 先完成 AC(1)～(9) 並回報，由 Orchestrator 安排完整 pytest 的時點；不得以含他人未提交修改的結果作為本項的證據 |
| 用語 | docstring 寫明 `role_status` 不是角色已確認的證據；不寫「已驗證」之類超出證據的宣稱 |
| 高風險類別與 assurance | **H-2**（修改會讀取 `data/` 下檔案的程式的判定，判定 3.2 第 1 項）、**H-3**（保留行程隔離前的角色核對，判定 3.3 第 1 項）。依 Bindings 第 5 節觸發條件與 `decision-20261117-high-risk-categories.md` §5，**independent audit 必要，一次 R1**（`primary_reviewer`，Bindings 第 3.3、3.7 節）。審查範圍：本項的 diff、本 record 第 1～3 節、`derivation-spec-ing.md` 第 20 節；不重審 ING-1、ING-2 已 closure 的部分。R2 只在 R1 有 blocking finding 時進行 |
| 完成 | Self-verification＋R1 closure＋派工者的 binding 核對記入 worklog。**R1 closure 之前，W-ING-SEED 不得重跑** |
| Commit | 本機 commit，topic branch（SA-1）；只 stage 上列檔案；不 push（RB-1） |

**為什麼 R1 必須在重跑之前。** 修改的程式下一步就會以真實資料執行；H-2 的程式在第一次接觸真實資料之前完成 audit，是本專案的前例（W-PREP、W-PREP-2）。這次修改沒有建立開啟非 `pace` 項目的路徑（開檔只依 `trip_role`，與 `role_status` 無關），風險低，但前例與 H-3 的最低要求不因此放寬。

## 4. C-2 的處置與重跑的契約（CL-ING-13）

**事實。** cycle 1 建立了空的保存區資料夾 `data/private/profile/`（`mkdir`），寫入 `data/private/reserved_hashes.json`（5 項）；`seed` 在讀取保留雜湊檔與建立保存區之前拒絕（第 1 節第 5 項）。`derivation-spec-ing.md` 第 7 節 W-ING-SEED (3) 寫的是「執行前必須不存在而由本項建立為空資料夾」。

**CL-ING-13。**

1. **保存區資料夾：沿用。** 不刪除、不重建，Executor 也不檢查它（不 `test`、`ls`、`stat`、`mkdir`、`rmdir`）。「存在而且是空的」由 `seed` 自己的 `_require_empty_folder` 核對（DD-ING-11 第一步），不符就以 `store_folder` 拒絕、什麼都不寫。這一步的列出由 `seed` 程式在 D-47 授權的保存區路徑上進行。第 7 節 (3)「執行前必須不存在」只適用於 cycle 1；cycle 2 依本項。理由：移除資料夾不在 D-47 的「寫入保存區」之內（前例 CL-R0-4 把 `rmdir` 列為 acceptor 的請求）；沿用則不需要任何新的授權，也不需要 Executor 列出 `data/`。
2. **保留雜湊檔：沿用，不得重算。** D-46 授權的是「一次性的程式」只讀那 5 個檔的位元組；cycle 1 已經讀過一次。重跑**不得**再開啟那 5 個檔，也不得覆寫、改寫、讀出或以 `seed` 以外的方式開啟 `data/private/reserved_hashes.json`。它的格式與「恰好列出每個非 `pace` 項目一次」由 `seed` 的 `_load_reserved_hashes` 核對（cycle 1 沒有到這一步）。`seed` 以 `reserved_hashes` 拒絕時，停止並 route 至 DA；任何重算都需要 acceptor 的新授權（RB-7(2)），DA 不代行。
3. **對照表：步驟 1 重做。** 以程式重新核對規則 B SHA-256 等於 `9928eba069e2cc7baa658ac6655f986c3b7f52704c393b2c69d6d33a931cceb6`，只印 `match`／`mismatch`。這是 CL-ING-12 第 3 項的前提；`mismatch` 就停止。
4. **授權。** 重跑的讀寫（對照表、`data/bmw/` 的名稱清單、16 個 `pace` GPX、保存區的寫入、保留雜湊檔由 `seed` 讀取）都在 D-47 與 D-46 的範圍內。acceptor 的授權原文沒有「不得重試」的條件（cycle 1 的「不重試」是派工內容，不是授權的限制），所以**不需要 acceptor 的新答案**。

**W-ING-SEED cycle 2 的派工契約。**

| 項目 | 內容 |
| --- | --- |
| Work item | W-ING-SEED（同一個 Lightweight work item 的 cycle 2）；同一份 worklog `worklog/20261204-ing-seed.md`，保留 cycle 1 的全部文字，另起一節記錄 cycle 2 |
| 前提 | (a) W-ING-SEED-FIX 已 commit，R1 已 closure，binding 核對已記入其 worklog；(b) HEAD 包含 (a) 的 closure commit；(c) `git diff --quiet -- src/moto_copilot/history src/moto_copilot/ingest src/moto_copilot/contracts src/moto_copilot/pace` exit 0（工作樹中這些程式與 HEAD 相同）。任一不成立就停止 |
| 步驟 | **0.** `git check-ignore -v data/private/profile data/private/reserved_hashes.json` 兩者都由 `.gitignore` 的 `data/private/` 涵蓋；不對這兩個路徑使用 `test`、`ls`、`stat`、`mkdir`、`rmdir`。**1.** 以 repo 外的一次性程式呼叫 `contracts.freeze_manifest.rule_b_file_sha256("data/private/e1_freeze/trip_manifest_e1.json")`，與上列值比較，只印 `match`／`mismatch`。**2.** 不執行（CL-ING-13 第 2 項）。**3.** 以與 cycle 1 完全相同的命令執行 `seed`（worklog 第 3.3 節；`--trip-manifest data/private/e1_freeze/trip_manifest_e1.json --gpx-dir data/bmw --store data/private/profile --reserved-hashes data/private/reserved_hashes.json`）；標準錯誤導向 repo 外的暫存檔，只記錄位元組數，不讀出內容 |
| 結果的處理 | **exit 0**：把標準輸出全文記入 worklog（只有計數與 `pace_version`）。以下面的一致性條件核對：`pace` 16、`holdout` 4、其他（`excluded`）1、雜湊未知 0、`pace_version` 是 `user-01`。任一不符：照實記錄，不刪除、不修改保存區，停止並 route 至 DA。**exit 2**：只記錄理由碼，停止並 route 至 DA，不重試、不查看保存區或任何私有檔。`store_folder`：不檢查、不移除資料夾（移除需要 acceptor）；`reserved_hashes`：不重算（CL-ING-13 第 2 項）；`role_status`、`manifest`、`pace_entries`、`pace_unreadable`、`pace_duplicate`：同樣停止。**其他 exit code 或例外**：只記錄 exit code 與標準錯誤的位元組數，停止並 route 至 DA |
| 記錄與隱私 | 同 derivation 第 7 節 (4) 與 cycle 1 的第 8、9 節：worklog 只有計數、`match`、理由碼、exit code、`pace_version` 與明確路徑；不記檔名、雜湊、行程代號、由騎乘資料算出的數值（含類別門檻與配速）；成功後不列出保存區，不讀出 `store.json` 或配速表；`git status --short` 沒有 `data/` 路徑、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0。不連網、沒有 API 支出、不 push。只 commit worklog |
| Assurance | W-ING-SEED 的 independent audit（H-2、H-3，derivation 第 7 節）在 cycle 2 之後派一次，涵蓋 cycle 1 與 cycle 2 的全部紀錄，包含 cycle 1 的 D-3（派工步驟以外的兩次只計數的對照表讀取）是否在 D-47 範圍內的判斷。審查者沒有 `data/` 的授權；需要私有資料才能核對的項目記為 NOT VERIFIED，不擴大 RB-7 |

## 5. 給 acceptor 的問題

**沒有。** CL-ING-12 是 DA 對 derived contract 的更正，不改變 OC-1 的語義；W-ING-SEED-FIX 只用合成資料；重跑的讀寫都在 D-46、D-47 之內（第 4 節第 4 項）；沒有 RB-3（憑證）、RB-4（支出）的事項。

只有在下列情形才需要 acceptor（屆時由 DA 寫成問題，屬 RB-7，D-19 不適用）：`seed` 以 `store_folder` 拒絕而需要移除或改用其他保存區資料夾；以 `reserved_hashes` 拒絕而需要重新讀取那 5 個檔。

## 6. 是否改變 accepted 語義；escalation

- **Outcome Contract 的 accepted 語義：不改變。** OC-1 AB-3、AB-10 與 FR2 的語義不變；D-46、D-47 的範圍不變。CL-ING-12 更正的是本 DA 在 SPEC-ING 中 derive 的工具判準（治理 §5.3 第 2 類），而且使它與 `ingest`、R0 對 `role_status` 的既有語義一致。
- **Boundary**：在 OC-1 boundary 內（derivation 第 4 節不變）。
- **SPEC-ING phase acceptance**：不重開。CL-ING-12 的 evidence 是 W-ING-SEED-FIX 的 R1 closure；W-OC1-JUDGE 判定 AB-3 時以本 record 與該 R1 一併引用。AB-3 不依賴 W-ING-SEED（derivation 第 7 節末段）。
- **Escalation：沒有。**
  - E-DA/D1 不成立：第 2 節列出的做法後果不同，但以現有的原始碼與紀錄足以裁決（(A) 在暴露面、授權與修改量上都不劣於其他做法）。
  - E-DA/D2 不成立：DD-ING-11 的判準是本 DA 角色先前的決定，這次是由 Executor 的 concern 與原始碼證據指出的缺陷；沒有 FA ruling 或經 route 的 Reviewer finding 推翻或爭議它（ING-1、ING-2、SIA 的 audit 都判 PASS）。

## 7. 受影響的 work items 與 evidence

- **W-ING-SEED**：BLOCKED，等 W-ING-SEED-FIX 的 R1 closure；之後依第 4 節重跑（cycle 2）。時程：derivation 第 10 節「最晚 12/11，W-LIVE-2 之前」不變。
- **W-ING-SEED-FIX**：新增，可以立即派工（第 3 節）。與 CONF-5 並行的條件（Bindings 第 6 節：不改同一批檔）：W-ING-SEED-FIX 只改 `history/ledger.py`、`history/store.py`、`tests/test_history_ledger.py`、`tests/test_history_seed.py`；Orchestrator 確認 CONF-5 不修改這 4 個檔。完整 pytest 的時點見 AC(10)。
- **W-LIVE-2**：(b) 的配速來源仍等 W-ING-SEED。
- **SPEC-DOC v3（TI-ING-DOC）**：README 與 `DESIGN.md` §10 的 `seed` 說明寫明 CL-ING-12：`role_status` 為 `provisional`（或非字串）時拒絕；角色確認由使用者以對照表的雜湊自行核對，`seed` 不判斷角色是否已確認。
- **ING-1 #79、ING-2 #80、ING-4 #89**：不重開；Issue 本文不修改。DD-ING-11 與 ING-2 AC(10) 的讀法以 `derivation-spec-ing.md` 第 20 節為準。
- **既有 evidence**：cycle 1 的步驟 1（`match`）、步驟 2（保留雜湊檔 5 項）與 worklog 第 3.4 節的計數，是本 record 的輸入；它們是否在派工與授權範圍內，由 W-ING-SEED 的 audit 判斷，本 record 不替 audit 作判定。

## 8. 執行紀錄

讀過：Bindings m9（第 1～9 節）；`derivation-spec-ing.md` 全文；`decision-20261203-spec-ing-phase-acceptance.md` 中 seed 與 W-ING-SEED 的列；`decision-20261127-acceptor-authorizations.md` 的 D-4、D-19、D-39、D-46、D-47；`decision-20261120-e1-freeze-preparation.md` 第 0～6 節；`decision-20261120-e1-freeze-r0-shape.md` 全文；`worklog/20261204-ing-seed.md` 全文；`worklog/20261120-e1-freeze.md` 中 R0、`align-roles` 與對齊檔的列；`run-20261127-oc1-run7.md` 事件 370～374；原始碼（只讀）：`src/moto_copilot/history/store.py` 第 560～673 行、`history/ledger.py` 第 325～360 行、`src/moto_copilot/ingest/__main__.py` 第 60～276 行、`experiments/m1b_spike/run_m1b.py` 第 1～110 行、`experiments/e1_prep/prefreeze_checks.py` 第 320～359 行與 `role_status` 的各行；測試（只讀）：`tests/test_history_ledger.py` 第 460～494 行、`tests/test_history_seed.py` 第 1～110、255～280 行，以及 `tests/` 中 `role_status` 與 `confirmed` 的各行。以 Grep 搜尋 `experiments/`、`src/`、`tests/`、`docs/`、`docs/governance/records/`（都指定路徑）。

本 session 的 Bash 工具無法執行（harness 回報 Windows 命令長度的限制），所以沒有執行 `git` 指令，也沒有計算本 record 與 derivation 的 SHA-256；HEAD 與 branch 依派工內容與 run record 事件 374 記載，SHA-256 交 Orchestrator 計算並記入 run record。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行任何指令，沒有讀 `.env`、GPX 或憑證；沒有執行 `experiments/` 下的任何腳本或任何測試；沒有網路、API 或 LLM 請求，沒有支出；沒有修改程式、測試、Issues 或其他 records（`derivation-spec-ing.md` 只在末尾新增第 20 節）；沒有派工任何 subagent；沒有 commit（由 Orchestrator 核對後 commit）。

Decision: C-1 — DD-ING-11 的 `role_status` 判準是 DA 的契約缺陷（`confirmed` 沒有任何來源會寫出，且對齊檔中的 `role_status` 依構造不描述目前的角色）；CL-ING-12 更正為「`role_status` 存在而不是字串、或 strip＋casefold 後等於 `provisional` → 拒絕，其他不因此拒絕；角色確認由呼叫者以對照表雜湊 `9928eba0…cceb6` 綁定」；修正由新的 Lightweight work item W-ING-SEED-FIX（`history/ledger.py`、`history/store.py`、兩個測試檔；H-2、H-3，R1 必要，須在重跑前 closure）進行。C-2 — CL-ING-13：重跑沿用空的保存區資料夾與保留雜湊檔，不刪除、不重建、不重算，保存區是否為空由 `seed` 核對，步驟 1 重做、步驟 2 不執行。不需要 acceptor 的新答案；不改變 Outcome Contract 的 accepted 語義；在 OC-1 boundary 內；沒有 escalation；W-ING-SEED 仍為 BLOCKED。

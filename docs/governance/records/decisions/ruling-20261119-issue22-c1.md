# Final Adjudication ruling — Issue #22（SPEC-E1 E1-6 `experiments/e1_lite/holdout_eval.py`）cycle 1

| 欄位 | 內容 |
| --- | --- |
| Ruling ID | `ruling-20261119-issue22-c1` |
| 日期 | 2026-11-19（Asia/Taipei） |
| 角色 | `final_adjudicator`（`gov-final-adjudicator`），治理 §4.5 |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record §6 事件 46～54；事件 54：Alternate `VERDICT: UNRESOLVED (R2-22-01)`）。Branch `oc1-run3-e1-rte`，主 checkout HEAD `27683ef7046e84058eeaa5dbb559f3cc958a6414` |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`；§2.1 第 5 項、§4.2）→ SPEC-E1 v1（`derivation-spec-e1.md` 第 4.4 節 IS-1～IS-7、第 6.0 節、第 6.6 節 E1-6、第 13 節 CL-E1-1～CL-E1-22）＋ `decision-20261119-issue22-qda.md`（CL-E1-18～CL-E1-21、R-22-8～R-22-13、AR-22-1～AR-22-5）＋ `decision-20261119-issue22-qda2.md`（CL-E1-22、R-22-14～R-22-18）與其他 R-22-1～R-22-7 的 DA records → GitHub Issue #22 |
| 高風險類別 | E1-6 標示 **H-2、H-3**（`derivation-spec-e1.md` 第 6.6 節；`decision-20261117-high-risk-categories.md` 第 3.2、3.3、5 節）。R2-22-01 屬 H-3（保留行程已開啟的失敗狀態陳述） |
| 受審 subject（cycle 1） | `fdf027cc2d2d747be831dcdee3417ee45e187c61`（BASE `46524b60fb2f8a69082875f034e003ddc52abffa`）。實作 commits `f81e7be`、`ebf86b2`、correction `5bca3932def6bd9c278e83721e84567e81c9520d`；R1 subject `e622df732ed40b10c07d70d1436be59f1cedb225`。`git diff --stat 5bca393 HEAD -- experiments tests src` 無輸出；`git diff --name-only fdf027c 27683ef` 只有 R2 record、Alternate record、run record（record-only，Bindings §7） |
| 讀過的 records | R1 `audit/issue-22-c1-r1.md`（SHA-256 `612eb12f…aa58b7`）、R2 `issue-22-c1-r2.md`（`dfc32de5…31cf7be0`）、Alternate `issue-22-c1-alt.md`（`ecd3d856…07808874`）、`decision-20261119-issue22-qda2.md`（`a5d3deaa…3011227b`），本 FA 重算，與 run record 事件 49、53、54、51 相同；`decision-20261119-issue22-qda.md`（`015f8331…e0241f`）全文；worklog `worklog/issue-22.md` 第 1～4 節、第 11～12 節；run record 第 5 節、第 6 節事件 45～54、CP-2；前例 `ruling-20261119-issue18-c1.md`。三份 audit record 與 worklog 的結論都當成待驗證主張；本 ruling 採用的事實都另行重讀原始檔或重現 |
| 依據的條文 | 治理 §1.2（boundary 段）、§1.4、§2.4、§2.5、§4.2、§4.3、§4.4、§4.5、§4.6；orch-default v2.2 §5、§6（新 cycle）、§7（P3～P7）；Bindings m3 §2.5 SA-1、§2.6 RB-7、§3.1、§3.2（E-FA、E-DA、E-EX）、§3.6、§3.7、§5、§6（並行度 1）、§7；Profile default v2.5 §3.2 的 E-DA、E-EX、E-FA 列；高風險 decision 第 3.3、5 節 |

## Assurance

### (a) Context independence（治理 §2.3）

| Property | 滿足方式 |
| --- | --- |
| Independent context | Fresh 的 `gov-final-adjudicator` subagent，沒有繼承 Executor、Primary Reviewer（Codex）、Alternate Reviewer、Design Authority 或 Orchestrator 的對話。派工內容只有路徑、識別與爭議的指名；其中對各 record 的摘述都由本 FA 回到原始 record 與原始碼核對 |
| Verifiable binding | 有效 mapping 為 Opus 5.5／`xhigh`（F-FA；Bindings §3.1）。本 FA 無法自證全部 assistant 訊息的實際 (model, effort)；依 Bindings §3.6 由派工者在採用本 ruling 前核對 transcript，記入 run record §6 本次 FA 派工事件 |
| Autonomous access | 自行讀取契約、原始碼（主 checkout，程式與 `fdf027c` 相同）、`git show e622df7:experiments/e1_lite/holdout_eval.py`、`git diff e622df7 5bca393`、git 歷史；以主 checkout 的 `.venv` 執行 pytest 與一個只用標準函式庫與 `src/` 的記憶體內探測（第 2.3 節）。沒有讀取、列出或搜尋 `data/`，沒有執行或匯入 `experiments/` 下的任何模組，沒有讀 `.env`，沒有使用 `git status --ignored`，沒有網路請求，沒有從 repo root 搜尋 |
| Self-written record | 本 ruling 由本 FA 以 Write 工具寫入，是本 FA 唯一新建的檔案；沒有修改實作、測試、契約、gates 或其他紀錄。依派工指示，寫成後只 stage 本檔並在 topic branch 作本機 commit（Bindings §2.5 SA-1）；沒有 push |

### (b) 實際 model

| 角色 | Model（證據） |
| --- | --- |
| Executor | `claude-opus-5-5`／`high`（run record 事件 46、48、50、52，agentId `a8b81ab96546ec8aa`；派工者核對，事件 52 為 225 則） |
| Primary Reviewer（R1、R2） | Codex `gpt-6.1-sol`／`high`／`workspace-write`（事件 49、53 的 rollout `turn_context` 核對） |
| Alternate Reviewer | `claude-fable-5-2`／`high`（事件 54，agentId `ab404d5861586dce1`） |
| Final Adjudicator | 有效 mapping `claude-opus-5-5`／`xhigh`；實際觀測由派工者記入 run record |

Bindings §5 沒有宣告 diversity 關係；本 ruling 不主張 model diversity。FA 與 Executor 的有效 mapping 是同一個 model。

### Capability escalation

E-FA：Bindings §3.2 採用 (M2)、(D1)。(M2)「同一 root cause 在新 cycle 再次進入 Final Adjudication」不成立：本次是 #22 的 cycle 1，沒有 #22 先前的 FA record。(D1)：本 FA 沒有需要升級的具體爭議面向——R2 與 Alternate 對事實、原因、severity、blocking 與 owner 沒有分歧，兩者以不同做法獨立重現，本 FA 也以合成值重現了機制（第 2.3 節）；R2-22-01 所依據的條文文字明確（第 2.1 節）；剩下的 O-ALT-22-01 是契約語義，屬 Design Authority，不是 FA 能以較高能力裁決的事（治理 §2.5「能力不代替 routing」）。不提出 trigger，作出 ruling。

---

## 1. 爭議

Alternate Review 之後仍未解的是 **R2-22-01**（Alternate record 最後一行：`VERDICT: UNRESOLVED (R2-22-01)`）。另有 Alternate 提出、要求 routing 的 **O-ALT-22-01**。各 record 的立場：

| 項目 | R1 | R2 | Alternate |
| --- | --- | --- | --- |
| R1-22-01（封存寫入中途失敗留下部分 archive，CLI 卻說沒有寫出） | Medium／blocking；owner Executor；寫入方式若須超出 #22 或與 CL-E1-19 第 4 項衝突，required authority = DA | **RESOLVED**（CL-E1-22 的 staging＋`os.link` 發布；R-22-16、R-22-17 的測試經真正寫入路徑） | **RESOLVED**（對 `e622df7` 的 positive control 重現原問題，HEAD 已修正） |
| R2-22-01（correction 把兩個發布點的 `except (OSError, ValueError, TypeError)` 縮成 `except _PublishError`，使 `_json_text` 的序列化與 `text.encode("utf-8")` 的失敗在保留行程已開啟後失去 `stage`；CLI 只印 `failed (UnicodeEncodeError)`） | — | **新 finding**，Medium／blocking；違反 CL-E1-19 第 3 項、R-22-10 (c)、R-22-14／CL-E1-22 第 3 項；屬 R2 第 3 項「修正直接產生的 defect」；owner #22 Executor；required fix：恢復發布邊界對序列化／編碼失敗的安全包裝並補 regression test；「若選擇另定輸入字元限制而非修復既有錯誤回報……需要 DA 判定」 | **成立、Medium、blocking、implementation defect、未解**；owner #22 Executor，屬 CL-E1-22 §4.3 允許三個檔內的 HOW，不需 DA；缺口不限於地標名稱（注入非有限數時 `allow_nan=False` 的 `ValueError` 同樣只印 `failed (ValueError)`）；開封紀錄的發布點有同一結構缺口，屬同一 root cause；另定 `name` 字元限制不能取代修正，也不是必需 |
| C-R2-22-01（目錄沒有 fsync） | — | Low／non-blocking；tracked limitation，owner DA（W-E1-RUN／SIA 若須宣稱 crash envelope）與 acceptor | 未重審；維持 R2 的 disposition |
| O-ALT-22-01（依現行 CL-E1-18，`name` 以 JSON escape 寫成未配對代理字元的地標檔合格、通過 IS-2，卻在保留行程開啟之後才失敗） | — | — | non-blocking routing signal（治理 §4.2 契約是否足夠），required authority = DA；不是對 implementation 的 blocking finding |

要裁決的是：R2-22-01 的合法 disposition（dismiss、defer、rework／新 cycle、交 DA），新 cycle 的條件、範圍、允許修改的檔案與起點；以及 O-ALT-22-01 的 routing——DA 是否要在 rework 前裁決、rework 是否須等待。

## 2. 依據的證據（本 FA 自行取得）

### 2.1 契約條款

- **CL-E1-19 第 3 項**（`derivation-spec-e1.md` 第 13 節；`decision-20261119-issue22-qda.md` §2.3 第 3 項）：「E1-6 的每一個失敗都屬於下列三種之一，例外（屬性）與 CLI 的標準錯誤都必須明確區分，訊息不含任何值」；第三種「開啟了保留行程」涵蓋「自第一次嘗試開啟保留行程 GPX 起……之後的任何失敗（……封存檔寫入失敗等）。CLI 必須寫明保留行程已被開啟、沒有寫出封存檔、開封紀錄留在封存目錄」。第二種「只開啟了配速行程」包括開封紀錄寫入失敗，「CLI 必須寫明沒有保留行程被開啟」。
- **R-22-10 (c)**（同 record §2.5）：三種失敗階段在 `HoldoutRefused` 上可區分。
- **CL-E1-22 第 3、5 項**（`decision-20261119-issue22-qda2.md` §3.3、§3.5）：開封紀錄的任何發布失敗屬「只開啟了配速行程」；封存檔的發布失敗屬「開啟了保留行程」，CLI 如實寫明是否沒有寫出封存檔。第 5 項（§3.5 第 1 項）把 `allow_nan=False` 與 UTF-8 編碼寫成發布文字的要求。
- **CL-E1-22 §4.3**：#22 可以修改的檔案只有 `holdout_eval.py`、`tests/test_e1_holdout_eval.py` 與 worklog；不修改 E1-2。
- **CL-E1-18 第 3、5、7 項**：`name` 是非空字串、不重複；以 `parse_strict_json` 解析，CL-E1-6 全部適用（重複的鍵、非有限數、非 UTF-8、BOM）；不合格時 E1-6 在開啟任何 GPX 之前拒絕。條文沒有提到以 escape 寫成、無法以 UTF-8 編碼的字串。
- **R-22-5**：寫出的 JSON 只用 LF、`allow_nan=False`。

### 2.2 程式（subject `fdf027c`；程式與 `5bca393` 相同）

- `holdout_eval.py:486`～`:519` `_publish`：`:492`～`:493` 只檢查型別與 CR；`:494` `data = text.encode("utf-8")` 不在任何 `try` 內；之後的 `try` 只把 `OSError` 轉成 `_PublishError`。`:462`～`:467` `_PublishError` 的說明寫 kind `write` 涵蓋「or the text itself」。
- `:522`～`:525` `_json_text`：`ensure_ascii=False`、`allow_nan=False`。它在 `:578`（開封紀錄）與 `:606`（封存檔）作為 `_publish` 的引數求值，其例外不經 `_publish`。
- `:579`、`:607`：兩個發布點都只捕捉 `_PublishError`。`:679`～`:681`：`main` 對其他例外只印 `failed (<型別>)`、結束碼 1。
- `:70`～`:75` 模組說明：「Every failure belongs to one of three stages (CL-E1-19)」。
- `git show e622df7:experiments/e1_lite/holdout_eval.py` 第 462～463、485～486 行：R1 subject 在同兩處捕捉 `(OSError, ValueError, TypeError)`，轉成 `HoldoutRefused(stage=PACE_ONLY)`／`HoldoutRefused("write_failed", stage=HOLDOUT_OPENED)`。`git diff e622df7 5bca393 -- experiments/e1_lite/holdout_eval.py` 的第 257～258、285～290 行即為縮窄處。
- 地標名稱的流向（`experiments/e1_lite/geometry.py`，只讀）：`_check_landmarks`（`:266`～`:279`）只要求非空、不重複的字串；`landmark_passes`（`:284` 起）把名稱寫進 pass 的 `landmark`；`select_segments`（`:317` 起）把它寫成 segment 的 `from`／`to`；`_identity`（`:365`）保留這兩個鍵，經 `holdout_eval._segments` 進入封存內容 `trips[].segments[]`。地標清單本身不進封存檔。
- `tests/test_e1_holdout_eval.py`：`grep -n -i "UnicodeEncodeError\|surrogate\|d800\|allow_nan\|_json_text"` 無命中；沒有任何測試經過真正的序列化或編碼失敗。

### 2.3 本 FA 的獨立重現（合成值，記憶體內）

主 checkout（HEAD `27683ef`），`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/Scripts/python.exe -B -X utf8 -`（stdin）；`socket.socket`／`socket.create_connection` 換成拒絕函式；只匯入標準函式庫與 `src/moto_copilot/contracts/freeze_manifest.py`（輸出確認模組路徑在本 repo 的 `src/`）；沒有匯入或執行 `experiments/` 下的任何模組；沒有寫出任何檔案。

| 列 | 探測 | 結果 |
| --- | --- | --- |
| A1 | `fm.parse_strict_json` 解析純 ASCII 的地標位元組 `{"landmarks":[{"name":"Synthetic \ud800","lat":0.0,"lon":0.0,"source":"synthetic"}]}`（`\ud800` 是 JSON escape） | 接受；`name` 是非空字串，含未配對代理字元 |
| A2 | 以 `_json_text` 的同一組參數（`ensure_ascii=False`、`sort_keys=True`、緊湊分隔、`allow_nan=False`）序列化含該名稱的物件 | 成功，文字不含 CR（所以 `_publish:492` 的檢查放行） |
| A3 | 對 A2 的文字呼叫 `encode("utf-8")` | `UnicodeEncodeError`；是 `ValueError` 的子類，不是 `OSError` |
| A4 | `json.dumps({"x": float("nan")}, allow_nan=False)` | `ValueError`，不是 `OSError` |

結論：
1. R2 與 Alternate 所述的機制成立：A1～A3 的例外由 `_publish:494`（或 `_json_text` 本身，A4）拋出，既不是 `OSError`，也不在 `_PublishError` 的包裝內，所以穿過 `:607`（與 `:579`），在 `main` 落到 `:679`～`:681`。R1 subject 的 `(OSError, ValueError, TypeError)` 捕捉了同兩種例外。
2. 本 FA 沒有重跑 R2、Alternate 的端到端探測（那需要在記憶體中執行 `holdout_eval`）；端到端的觀測（保留行程 GPX 已讀 3 次、只有開封紀錄、API 沒有 `stage`、CLI 只印例外型別、同參數重跑在開啟任何 GPX 之前拒絕）以兩份 record 為依據。兩份 record 以不同做法（改寫清單雜湊／以 E1-3 重新凍結）得到相同結果，本 FA 的機制探測與原始碼閱讀與它們一致，沒有發現矛盾。

**事實的精確化（不改變任何結論）。** O-ALT-22-01 寫「必然在保留行程開啟之後才失敗」。依第 2.2 節的名稱流向，含這種名稱的地標檔只有在某趟保留行程選出的路段用到該地標、名稱因此進入封存內容時才使發布失敗；沒有進入時，執行可能成功。不論哪一種，現行 IS-2 與 CL-E1-18 的檢查都無法在開啟任何 GPX 之前判定，而一旦失敗，必定發生在保留行程開啟之後。這是交給 DA 的事實提示（第 3.3 節）。

### 2.4 Regression 基準（觀測，不是 gate 判定）

主 checkout（HEAD `27683ef`；`git diff --stat 5bca393 HEAD -- experiments tests src` 無輸出，程式與受審 subject 相同）：`PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs` → `3583 passed in 150.74s`，沒有 skipped／xfailed／xpassed 摘要；之後 `git status --short` 為空。與 R2、Alternate 的觀測相同。既有測試全數通過不涵蓋第 2.3 節的失敗路徑。E-1 是否成立由 Reviewer 判定，本 ruling 不作判定。

## 3. 裁決

### 3.1 R2-22-01：不 dismiss、不 defer、不交 DA 作為 design issue；要求 targeted rework，授權新的 bounded cycle（cycle 2，自 R1 起）

**不 dismiss。** Dismiss 需要推翻 finding 主張的證據。事實由 R2、Alternate 獨立重現，機制由本 FA 重現（第 2.3 節）；所依據的條文明寫「每一個失敗」與 CLI 必須寫明的內容（第 2.1 節）。沒有推翻的證據。

**不 defer。** 治理 §4.5 的四個條件須同時成立：

| # | 條件 | 本 finding |
| --- | --- | --- |
| 1 | 不主張違反 accepted contract 條款 | **不成立。** R2-22-01 主張違反 CL-E1-19 第 3 項、R-22-10 (c)、CL-E1-22 第 3 項（derived contract 的 invariant 與 AC 對應要求）。主張契約違反的 finding 只能 dismiss、要求 rework，或作為 contract change 交 DA 與 acceptor |
| 2～4 | 殘餘風險在 operating scope 內；owner 與 tracked item；理由且不標 PASS | 條件 1 已不成立，未評估 |

另外，R2-22-01 屬 H-3；依治理 §4.5 與高風險 decision 第 5 節，deferral 須另有 Design Authority 確認，FA 不得單獨 defer。三份 record 都沒有主張私有資料或憑證已外洩，本 FA 也沒有發現這種跡象（全部觸發是合成值；受審程式沒有以真實資料執行，真實執行 NOT RUN），所以高風險 decision 第 5 節「已實際外洩」的處理（只適用 H-1、H-2）不適用。Alternate 第 5.2 節記載未包裝的 `UnicodeEncodeError` 的 `object` 含整份封存文字、只有 `main` 只印型別所以沒有輸出；這是同一缺陷的影響，不是另一項 finding，也不是外洩的主張。

**不交 DA 作為 design／requirement issue。** 治理 §4.5 要求真正的 design issue 交 DA。這裡的契約對「這個失敗該如何回報」已寫定（第 2.1 節），修正不需要補任何語義：讓兩個發布點上「要寫的文字本身」的失敗回到 CL-E1-19／CL-E1-22 已規定的階段與陳述，是 CL-E1-22 §4.3 三個檔內的 HOW。R2 required fix 末句的 DA 分支，前件是「選擇另定輸入字元限制而非修復既有錯誤回報」；修正不採這條路就不觸發，Alternate 也說明它既不能取代修正（Probe C 的非有限數入口與地標名稱無關），也不是必需。O-ALT-22-01 另依第 3.3 節交 DA，它不是 R2-22-01 的前提。本 ruling 與 R2、Alternate 對分類與 owner 的結論一致，不覆寫任何一方。

**要求 targeted rework，並授權 cycle 2。** 理由：
1. Finding 成立、主張契約違反、修正在契約內且 closure 條件可以由既有條文定義（第 3.2 節）——這正是 rework 可解的 implementation defect。
2. Cycle 1 已用完 R1、R2 與唯一一次 Alternate Review（治理 §4.4），不得增加 R3；修正後的 subject 只能在新的 bounded cycle 中取得 closure（治理 §4.5、orch-default §6「新 cycle」）。
3. 這個 root cause 是 cycle 1 的 correction 引入的，尚未經過任何新 cycle，治理 §4.5 的進展限制還沒有觸及。

**Severity。** R2 評 Medium／blocking，Alternate 維持。本 ruling 不裁決、不覆寫 severity 或 blocking。

**本 ruling 的效果。** R2-22-01 的合法 disposition 是「cycle 2 的 targeted rework」（第 3.2 節）；它在 cycle 2 的 Reviewer closure（或 cycle 2 的 FA 處置）之前仍是未關閉的 blocking finding。orch-default §7 P3 的失敗或未驗證的 gate 不因本 ruling 而視為滿足；#22 在 cycle 2 closure 之前不得結案。

### 3.2 Cycle 2 的授權

**生效條件。** 本授權在第 3.4 節的分支 (a) 或 (b) 成立時生效；分支 (c)、(d) 依該節處理。

**相對 cycle 1 受審 subject（`fdf027c`；程式與測試 subject `5bca393`）的實質改變：**
1. `experiments/e1_lite/holdout_eval.py`：開封紀錄與封存檔的發布步驟中，「要寫的文字本身」的失敗——`_json_text` 的序列化（`json.dumps` 的 `ValueError`，含 `allow_nan=False`；`TypeError`）與 UTF-8 編碼（`UnicodeEncodeError`）——以 CL-E1-19／CL-E1-22 規定的階段與陳述離開 `evaluate`（下文結果 1、2）。第 3.4 節分支 (b) 時，另加 DA record 對 #22 的要求。
2. `tests/test_e1_holdout_eval.py`：下文 closure 證據第 1～3 項的合成 regression 測試（分支 (b) 時另加 DA record 要求的測試）。
3. 陳述更正：模組說明第 70～75 行「Every failure belongs to one of three stages」與 `_PublishError` 說明「or the text itself」對修正後的程式成立；worklog 新增一節記載本次修正。

只有 record-only 的 delta（`docs/governance/records/**`），或只有第 3 項而沒有第 1、2 項的程式與測試 delta 時，不構成實質改變，**不得**開始 cycle 2。

**要達成的結果（不是做法；做法由 Executor 在契約內決定）：**
1. **封存檔的發布點**：保留行程已被嘗試開啟之後，上述任一種文字失敗都使 `evaluate` 拋出 `HoldoutRefused`，`stage` 為 `holdout_opened`；本次執行沒有建立最終封存檔名稱；本次執行沒有留下暫存名稱（若已建立而無法移除，依 CL-E1-22 §3.3 第 3 項陳述）；開封紀錄存在且位元組不變；CLI 的標準錯誤依 CL-E1-19 第 3 項寫明保留行程已被開啟、沒有寫出封存檔、開封紀錄留在封存目錄。例外的訊息與屬性、CLI 的輸出都不含任何值、路徑、檔名或 `trip_id`。
2. **開封紀錄的發布點**：同一類失敗使 `evaluate` 拋出 `HoldoutRefused`，`stage` 為 `pace_only`；沒有任何保留行程 GPX 被開啟或嘗試開啟；沒有最終開封紀錄；CLI 依 CL-E1-22 §3.3 第 1 項寫明沒有保留行程被開啟、沒有寫出開封紀錄。不回顯值。
3. **不改變其他行為**：CL-E1-22 的發布流程（`"xb"` 暫存名稱 → write、flush、`os.fsync`、close → `os.link` → 移除暫存名稱 → 規則 B 讀回核對）、四個名稱的 IS-2、R1-22-01 的修正、R-22-1～R-22-18 與 AC(1)～(7) 的行為與測試保留並通過；不修改 E1-2（`src/moto_copilot/contracts/freeze_manifest.py`）或 E1-5（`geometry.py`）；不自動重試；不刪除、不改寫兩個最終名稱。只讓 `main` 的通用分支印出較多文字、而例外仍不是帶階段的 `HoldoutRefused`，不滿足結果 1、2（R2 required fix：「不能……直接轉成 generic CLI failure」）。本 ruling 不要求、也不授權為地標 `name` 另訂字元限制；那只在第 3.4 節分支 (b) 依 DA record 進行。
4. Executor 在同一個 `evaluate` 中發現其他使失敗不帶 CL-E1-19 階段而離開的路徑時，同一條款下的修正屬契約內 HOW，可在下列封閉清單內一併處理，並在 worklog 逐項列出與測試；它不因此成為新的 finding，是否充分由 cycle 2 的 R1 判定。超出封閉清單或需要補語義時，停止並依治理 §2.4 route 至 DA。

**可以修改的檔案（封閉清單）：** `experiments/e1_lite/holdout_eval.py`；`tests/test_e1_holdout_eval.py`；`docs/governance/records/worklog/issue-22.md`（與 CL-E1-22 §4.3 相同）。第 3.4 節分支 (b) 的 DA record 明文要求 #22 修改其他檔案時，依該 record；否則需要改動其他檔案即停止，依治理 §2.4 route 至 DA，不自行擴大。不加入 xfail／skip；測試不發出網路請求；不讀 `data/`、不以真實資料執行（第 6.0 節禁令、RB-7、IS-7）。C-R2-22-01（目錄 fsync）不在本次 rework 範圍內（治理 §4.4 targeted correction 不夾帶無關範圍）。

**Closure 證據（cycle 2 的 Reviewer 據此判定，本 ruling 不預判結果）：** 每一項的失敗都必須由模組自己呼叫的 `json.dumps` 或 `str.encode` 實際拋出——以把不可編碼的字串或非有限數放進要寫的內容來觸發（放進內容的方式由 Executor 決定，例如以合成輸入或替換上游的計算結果／`VerifiedFreeze` 替身）；不得在 `_publish` 或 `_json_text` 的呼叫點直接拋出替身例外（與 R-22-16「故障必須經過真正的寫入路徑」同一原則）。
1. **封存檔的發布點，地標名稱入口**：合成地標檔的某個 `name` 以 JSON escape 寫成未配對代理字元，地標檔依現行 CL-E1-18 被接受並由 E1-3 凍結（或清單的地標雜湊依既有 helper 更新），至少一趟合成保留行程選出的路段用到該地標，使名稱進入封存內容 → 結果 1；接著以同一組參數再執行 API 與 CLI，在開啟任何 GPX 之前拒絕（`read_gpx` 計數與 audit hook 的 GPX open 都是 0），開封紀錄位元組不變。第 3.4 節分支 (b) 使這類地標檔在開啟任何 GPX 之前就不合格時，本項改為該拒絕的測試（依 DA record），結果 1 的證據由第 2 項承擔。
2. **封存檔的發布點，`allow_nan=False` 入口**：一個非有限數進入封存內容 → 結果 1，以及同樣的同參數重跑證據。
3. **開封紀錄的發布點**：一個不可編碼的字串或非有限數進入開封紀錄的內容 → 結果 2；audit hook 與計數器證明只開啟了配速行程，沒有任何保留行程 GPX 被開啟。
4. 既有測試全數保留並通過；修改既有測試時依 E-5 逐項列理由，不弱化任何斷言。
5. 突變（E-6）：至少下列突變各被新測試抓到——封存檔發布點恢復為只捕捉 `_PublishError`；開封紀錄發布點恢復為只捕捉 `_PublishError`；封存檔發布點的文字失敗被標成 `pace_only`。原始碼的還原以 SHA-256 核對，方式與 worklog 第 12.5 節相同。
6. E-1～E-7：E-1 在 cycle 2 的最終 subject 重跑全套 pytest，完整輸出記在 worklog；E-2 的對照表加入新測試並引用 R2-22-01、本 ruling（與分支 (b) 的 DA record）；E-3 合成資料的產生方式（代理字元名稱是捏造的合成值）；E-4 沒有網路請求；E-6 依高風險 decision 第 5 節更新 H-2、H-3 的 self-verification；E-7 用語。
7. 陳述與程式相符（實質改變第 3 項）。
8. Commit：一個與 record commits 分開的 implementation commit，只含封閉清單中的程式與測試檔，message 註明 R2-22-01 與本 ruling（分支 (b) 時加 DA record）；worklog 另以 record-only commit（SA-1）。

**起點與流程。** Cycle 2 從 **R1** 開始，是完整的 independent audit（治理 §4.4：#22 的 accepted work scope——E1-6 的範圍與 AC(1)～(7)、IS-1～IS-7、FM-8、適用的 CL-E1-1～CL-E1-22、R-22-1～R-22-18、第 3.4 節的 DA record 與其對 #22 的要求、E-1～E-7、H-2 與 H-3 的最低核對範圍——不限於本 ruling 的 finding），之後依 R2、exactly one Alternate、FA 的順序。`primary_reviewer` 依 Bindings O-6／§3.3 的當次可用性解析，fresh context。R1 的 bounded pack 加入本 ruling、第 3.4 節的 DA record，以及 cycle 1 的 R1、R2、Alternate records 的路徑。Cycle 2 的 R1 不兼作 SPEC-E1 的 Spec Integration Audit（SPEC-E1 有七張 Ticket，Bindings §5 的單 Ticket fast path 不適用）。

**前置條件與派工時點（依序）：**
1. 派工者依 Bindings §3.6 核對本 FA 的 binding 並記入 run record §6；在那之前，本 ruling 不作為任何派工的依據。
2. 依第 3.3 節派 Design Authority 處理 Q-DA-22-3，**取得 decision record 之後**，依第 3.4 節機械選擇分支並記錄。**#22 Executor 的 rework 在這一步完成之前不派工。**
3. 分支 (a)／(b)：派 #22 Executor 作本節的 rework（`gov-executor`，同一 worklog identity `docs/governance/records/worklog/issue-22.md`；派工內容引用本 ruling，分支 (b) 時加 DA record）。Bindings §3.2 宣告 E-EX 不適用（O-1），mapping 仍是 `claude-opus-5-5`／`high`（提醒，不是本 ruling 的決定）。
4. 實質改變第 1、2 項的 delta（implementation commit）存在之後，派 cycle 2 的 R1。

**進展限制（治理 §4.5）。** 本 ruling 為進展限制界定的 root cause 是：「E1-6 的開封紀錄或封存檔的發布步驟（自求出要寫的文字起，含序列化、UTF-8 編碼、暫存檔的寫入、link 與讀回核對）中發生的失敗，沒有以 CL-E1-19／CL-E1-22 規定的階段與陳述離開 `evaluate`」（cycle 1 已知的機制：`_json_text` 與 `text.encode("utf-8")` 在 `_PublishError` 的包裝之外，`5bca393` 把捕捉縮成 `_PublishError`）。若這個 root cause 的 blocking finding 在 cycle 2 的 R2 之後仍未解，它不再視為 rework 可解的 implementation defect：之後的 FA 必須把它作為 design／requirement issue 交 DA，或在 disposition 邊界內處置，**不得**再以 rework 授權 cycle 3；因為它主張違反契約條款並屬 H-3，屆時 deferral 的條件 1 同樣不成立。同一 root cause 在新 cycle 再次進入 FA，構成 E-FA (M2)，由派工者機械套用（Bindings §3.2）。Cycle 2 的 findings 是否屬此 root cause，由 cycle 2 的 Reviewer 判斷。R1-22-01（最終名稱下的部分位元組）、C-R2-22-01（目錄 fsync）與 O-ALT-22-01（CL-E1-18 的語義）不屬此 root cause。

### 3.3 O-ALT-22-01：routing 至 Design Authority（Q-DA-22-3），在 rework 之前取得

**地位。** O-ALT-22-01 不是 cycle 1 的 finding：它是 Alternate 依治理 §4.2 提出的契約是否足夠的 routing signal，non-blocking，不延長 cycle 1；Alternate 已指明 required authority = DA，與治理 §2.4、orch-default §5（Reviewer 提出 material ambiguity → DA）一致。本 FA 只釐清 routing 與先後，不取得實質決定權，也不評價、不爭議 CL-E1-18。

**要 DA 以 decision record 回答（Q-DA-22-3）：**
1. CL-E1-18 第 3 項的「非空字串」與第 5 項的嚴格解析，是否把無法以 UTF-8 編碼的字串（例如以 JSON escape 寫成的未配對代理字元）列為不合格；若是，判定的範圍（哪些字元、只對 `name` 還是也對 `source`），以及 E1-6 是否依 CL-E1-18 第 7 項在開啟任何 GPX 之前拒絕。
2. 若同一問題也存在於 E1-6 其他經嚴格 JSON 解析、之後會進入開封紀錄或封存檔的字串，是否同樣適用（本 FA 沒有窮舉；第 2.2 節只核對了地標名稱的流向）。
3. E1-6 與 E1-7 的一致性（R-23-15、R-23-16；`decision-20261119-issue22-qda.md` §5.3 的 SE1-AC4 補充：兩者對同一組地標檔案例的接受與拒絕一致），以及 G-10 產生地標檔時在凍結前的核對（同 record §5.2）。
4. **明確寫出 #22 的實作是否需要因此修改**（需要時寫明要求，例如 R-22-19 起，以及可以修改的檔案），以及 #23 是否有新要求，使第 3.4 節的分支可以由紀錄機械判定。
5. 是否改變 accepted 語義、是否在 OC-1 boundary 內——DA 依治理 §1.2 自行確立；無法確立時，受影響路徑 fail-closed 至 acceptor。

**事實提示（不是本 FA 的設計意見）。** 第 2.3 節 A1～A3 與其末段的精確化；觸發輸入的位元組是純 ASCII，E1-3 依 R-19-9 只雜湊、不解析，所以可以被凍結；CL-E1-18 第 8 項規定凍結後才發現不合格時只能在讀取任何保留行程之前重新凍結。R2-22-01 依現行 CL-E1-19 第 3 項、CL-E1-22 第 3 項成立，本問題不需要 DA 處理那兩項。

**E-DA。** Q-DA-22-3 涉及同一 DA 在 `decision-20261119-issue22-qda.md` 寫定的 CL-E1-18。Profile §3.2 E-DA (D1)／(D2) 的提出者是 DA 自己；是否提出，由被派工的 DA 依 Bindings §3.2 判斷並記錄。本 ruling 沒有以證據推翻或爭議 CL-E1-18，只轉交 Alternate 的 sufficiency signal。

**為什麼 rework 須等 DA record。** R2-22-01 的 closure 條件不依賴 Q-DA-22-3 的答案（第 3.2 節的結果 1～3 在任何答案下都成立），所以 DA record 不是本授權**內容**的前提；它是**派工時點**的條件，理由：
1. **一個 subject、一次 R1。** Q-DA-22-3 的答案可能要求修改 #22 的 `_landmarks` 與測試——與 R2-22-01 的修正是同兩個檔。先取得答案，cycle 2 的 rework 可以一次涵蓋兩者，由一次完整 R1 審查。若 cycle 2 先開始、DA 之後才要求 #22 修改，那是使 cycle 2 subject 失效的 contract change，必須再開一個 cycle（治理 §4.5 第二個起點），白白耗掉一次完整 R1；cycle 2 的 R1 也可能為同一 signal 再停下來 route。前例 `ruling-20261119-issue18-c1.md` 第 3.6 節以同一理由在 rework 前一併取得 Q-DA-18-2。
2. **H-3。** 這個 signal 關係到保留行程是否可能在 IS-2 全部通過之後才因輸入而失敗、白白用掉唯一一次讀取；cycle 2 的完整 R1 要以確定的 CL-E1-18 判定 IS-2 與 AC(2) 的範圍。
3. **不是停止條件。** 治理 §1.4：DA decision 本身不是等待 operator 的理由；Bindings §6 的並行度是 1，這只是先後順序，不需要 acceptor。

Tracking owner：Orchestrator。依 orch-default §7 P6，#22 結案前 Q-DA-22-3 須有對應的 decision record。

### 3.4 DA 對 Q-DA-22-3 的 decision record 存在之後

Orchestrator 依該 record 的明文，按 **(c)、(d)、(b)、(a)** 的順序取第一個成立的分支，並在 run record 記錄所用的分支：

| 分支 | DA record 的結論 | 之後的路徑 |
| --- | --- | --- |
| **(c)** | DA 無法確立在 OC-1 boundary 內，或判定需要改變 accepted 語義而交 acceptor | DA record 所指的受影響路徑 fail-closed 至 acceptor（治理 §1.2、§1.5），Orchestrator 寫 stop report；其他路徑繼續。DA record **明文**表示 #22 依現行 CL-E1-18 不受影響時，#22 依分支 (a) 繼續；DA record 沒有明文、或表示 #22 受影響時，#22 的 rework 不派工，#22 路徑一併停止 |
| **(d)** | DA record 改變 CL-E1-19 第 3 項或 CL-E1-22 第 3 項（R2-22-01 所依據的條文），或明文表示 R2-22-01 的契約前提不再成立 | **不派 rework**。R2-22-01 回到 Final Adjudication：派 fresh `gov-final-adjudicator`（F-FA，有效 mapping；這仍是 cycle 1，E-FA (M2) 不成立），pack 引用本 ruling 與該 DA record。本 ruling 不預先決定該次處置 |
| **(b)** | 要求 #22 的實作因 Q-DA-22-3 修改 | **Cycle 2**，依第 3.2 節（本 ruling 的授權），rework 範圍＝R2-22-01＋DA record 對 #22 的要求；實質改變、可修改的檔案與 closure 證據依第 3.2 節加上 DA record 的要求。若 DA record 本身也以「contract change 使受審 subject 失效」開始新 cycle（治理 §4.5 第二個起點），那與本授權是**同一個 cycle 2**，Orchestrator 記錄 cycle 起點時兩者並引 |
| **(a)** | 不要求 #22 因 Q-DA-22-3 修改（CL-E1-18 不變，或寫定的規則已由現行程式滿足，或保證分配給其他 Ticket／G-10） | **Cycle 2**，依第 3.2 節，rework 範圍＝R2-22-01。DA record 對 #23 或 G-10 的要求由 Orchestrator 轉入各自的 pack，不併入 #22 的 rework |

### 3.5 R1-22-01

R2 記為 RESOLVED，Alternate 以 positive control 獨立確認 RESOLVED。沒有爭議，本 FA 不作處置，不覆寫。Cycle 2 中，它的修正與 R-22-16、R-22-17 的回歸測試必須保留並通過（第 3.2 節結果 3）。

### 3.6 C-R2-22-01（目錄 fsync）

Non-blocking，R2 已記錄 disposition 與 owner（R2 record 第 7 節：tracked operational limitation；DA 在 W-E1-RUN／SIA 承接時釐清是否需要宣稱 crash operating envelope；真實封存目錄與故障後處置屬 acceptor），Alternate 維持。它不在本次爭議內，本 FA 不另作處置。依治理 §1.2 它只是 tracked item，不是已接受的新工作；不併入 cycle 2 的 rework。Tracking owner：Orchestrator（SPEC-E1 SIA 的 pack 與 W-E1-RUN 的紀錄）。

## 4. 每條未解 blocking finding 的處置

| Finding | 處置 | Owner | 依據 | 後續 authority |
| --- | --- | --- | --- | --- |
| R2-22-01（發布步驟的序列化／UTF-8 編碼失敗在保留行程開啟後失去階段；H-3） | **要求 targeted rework，授權 cycle 2（自 R1 起，第 3.2 節）**；派工時點在 Q-DA-22-3 的 DA record 存在、依第 3.4 節選定分支之後。不 dismiss（無推翻主張的證據）；不 defer（條件 1 不成立；H-3 需 DA 確認）；不交 DA 作為 design issue（契約已寫定回報方式） | #22 Executor（rework）；Orchestrator（派工、分支判定與 tracking） | 第 2 節證據；第 3.1～3.4 節 | cycle 2 的 Primary Reviewer（R1 完整 audit）；分支 (c) acceptor；分支 (d) fresh FA |

不屬 blocking finding、但在本 ruling 中 route 或確認的項目：

| 項目 | 去向 | Tracking owner |
| --- | --- | --- |
| O-ALT-22-01 → **Q-DA-22-3**（CL-E1-18 是否排除無法以 UTF-8 編碼的字串；E1-6／E1-7 一致；G-10；#22 是否修改） | Design Authority，**在 #22 rework 派工之前**（第 3.3 節）；結果依第 3.4 節 | Orchestrator |
| R1-22-01 | RESOLVED（R2、Alternate），不處置；回歸測試在 cycle 2 保留 | — |
| C-R2-22-01 | 維持 R2 的 non-blocking disposition；不併入 rework | Orchestrator |

## 5. 需要 acceptor 的事項（fail closed）

- **本 ruling 沒有需要 acceptor 決定的事項。** 新 cycle 的授權、targeted rework 與 Q-DA-22-3 的 routing 都在 OC-1 boundary 內（§2.1 第 5 項的 E1 Lite 程式，合成資料），由 FA 與 DA 的權限涵蓋；本機 commit 由 SA-1 涵蓋。
- **保留給 acceptor、本 ruling 不觸及：** AR-22-1～AR-22-5（`decision-20261119-issue22-qda.md` §2.4）——任何真實執行與再次執行、保留行程開啟之後的第二次讀取、讀取之後修改 FM-6 範圍的程式或發布新的凍結清單、刪除或移動兩個最終名稱或殘留的暫存名稱、改用另一個封存目錄、沒有封存檔時報告的處置；W-E1-RUN（真實封存目錄的版控外位置、hard link／fsync 行為）；G-10、G-13；RB-1（push、PR、合併）；RB-7（私有資料）。
- **條件性：** 第 3.4 節分支 (c) 成立時，受影響路徑 fail-closed 至 acceptor，由 Orchestrator 寫 stop report。

## 6. 本 ruling 沒有做的事

- 沒有把任何 gate 標為 PASS；沒有判定 E-1～E-7、AC(1)～(7)、IS-1～IS-7 或 H-2／H-3 的核對結果。第 2.4 節的 pytest 只是重現的基準。
- 沒有修改或隱性放寬任何 requirement、AC、invariant 或 gate：CL-E1-18、CL-E1-19、CL-E1-22 照原文；第 3.2 節的結果與 closure 證據都以既有條款為準；沒有替 CL-E1-18 選擇讀法。
- 沒有覆寫任何 Reviewer 的結論：R2 與 Alternate 對 R2-22-01 的事實、severity、blocking、分類與 owner 照舊；R1-22-01 的 RESOLVED 與 C-R2-22-01 的 disposition 不動；O-ALT-22-01 照原文轉交。
- 沒有裁決 Outcome Contract boundary，沒有取得 Design Authority 或 acceptor 保留的權限；沒有判斷 E-DA 是否成立（提出者是 DA）。
- 沒有指定修正的做法，也沒有重新設計；沒有修改受審物。

## 7. NOT VERIFIED

| # | 項目 | Required authority |
| --- | --- | --- |
| NV-1 | 真實地標檔、真實 GPX、真實行程對照表、真實凍結清單與封存目錄的行為；真實地標名稱是否可能含無法編碼的字串、真實資料是否可能使非有限數進入封存內容。真實執行 **NOT RUN**，G-10 **BLOCKED**。本 run 沒有 RB-7 的路徑授權，沒有嘗試取得；本 ruling 不需要 | acceptor（RB-7、OC-1 §4.2、G-10） |
| NV-2 | 本 FA 全部 assistant 訊息的實際 (model, effort) | 派工者（Bindings §3.6），記入 run record |
| NV-3 | Executor、Codex、Alternate 的 binding 證據（transcript、rollout）。本 FA 沒有獨立讀取，第 (b) 欄引用 run record 的核對紀錄 | — |
| NV-4 | 端到端的 R2-22-01 重現（`holdout_eval.evaluate`／`main` 在合成工作區的執行）：本 FA 沒有重跑，依 R2 第 5 節與 Alternate 第 5.1 節；本 FA 只重現機制（第 2.3 節） | — |
| NV-5 | Executor 的 67 種突變（worklog 第 12.5 節）：腳本與輸出在 Executor 的 scratchpad，不在受審 subject 內，本 FA 沒有重跑。本 ruling 不依賴它們 | Executor 的 self-verification 紀錄 |
| NV-6 | 只在 Python 3.11.2 執行；`json.dumps`／`str.encode` 對未配對代理字元的行為在其他版本沒有實測 | — |

本 ruling 不依賴任何私有資料；沒有證據顯示真實資料已被開啟或外洩。

## 8. 下一步

1. **Orchestrator**：核對本 FA 的 binding（Bindings §3.6），記入 run record §6 本次 FA 派工事件。
2. **Orchestrator → Design Authority**：派 Q-DA-22-3（第 3.3 節）。Pack：本 ruling、`issue-22-c1-alt.md`（第 6 節 O-ALT-22-01）、`issue-22-c1-r2.md`、`decision-20261119-issue22-qda.md`、`decision-20261119-issue22-qda2.md`、`derivation-spec-e1.md`、受審 subject `fdf027c`。DA 依 Bindings §3.2 自行決定是否提出 E-DA (D1)／(D2)。
3. **Orchestrator**：DA record 存在後，依第 3.4 節的表機械選擇分支並記錄：
   - (a)／(b) → 派 #22 Executor 作第 3.2 節的 rework（同一 worklog identity；派工內容引用本 ruling，(b) 時加 DA record）→ implementation commit 存在後派 cycle 2 R1（fresh，完整 audit，pack 依第 3.2 節「起點與流程」）。
   - (c) → 為受影響路徑寫 stop report，route 至 acceptor；#22 依該列的明文繼續或停止。
   - (d) → 派 fresh `gov-final-adjudicator` 處置 R2-22-01，pack 引用本 ruling 與 DA record。
4. #22 結案仍依 orch-default §7：P3（失敗或未驗證的 gate 不因本 ruling 而視為滿足）、P4、P5（R2-22-01 須有 cycle 2 的 closure 或合法處置）、P6（Q-DA-22-3 須有 decision record）、P7（cycle 2 最終 subject 的 coverage）。#23 依賴 E1-6，維持未開始；Q-DA-22-3 對 #23 的要求由 Orchestrator 轉入 #23 的 pack。C-R2-22-01 與 Q-DA-22-3 的結果列入 SPEC-E1 SIA 的 pack。

## 9. 執行紀錄

| 指令／動作 | 結果 |
| --- | --- |
| 主 checkout：`git rev-parse HEAD fdf027c e622df7 5bca393 46524b6`；`git log --oneline -8`；`git worktree list`；`git diff --name-only fdf027c HEAD`；`git diff --stat e622df7 HEAD -- experiments tests src`；`git diff --stat 5bca393 HEAD -- experiments tests src`；`git status --short` | 如檔首；`fdf027c..HEAD` 只有三個 record 檔；`5bca393..HEAD` 程式無差異；status 空 |
| `sha256sum` R1、R2、Alternate records、`decision-20261119-issue22-qda.md`、`decision-20261119-issue22-qda2.md` | 與 run record 事件 49、53、54、51 所記相同 |
| `git show e622df7:experiments/e1_lite/holdout_eval.py`（`grep -n` 定位與開封紀錄至 `return HoldoutResult` 一段）；`git diff e622df7 5bca393 -- experiments/e1_lite/holdout_eval.py`（`grep` 例外與寫入的行） | 第 2.2 節 |
| 閱讀 `experiments/e1_lite/holdout_eval.py`（全文）；`experiments/e1_lite/geometry.py` 第 265～283、300～378、416～440 行；`tests/test_e1_holdout_eval.py` 的 `grep -n`（編碼／序列化關鍵字、R-22-10～R-22-17 的測試名稱） | 第 2.2 節 |
| 主 checkout：`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/Scripts/python.exe -B -X utf8 -`（stdin，網路封鎖，只用標準函式庫與 `freeze_manifest`） | 第 2.3 節，exit 0 |
| 主 checkout：`PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rxXs`；之後 `git status --short` | `3583 passed in 150.74s`；status 空 |
| 閱讀 | 本 definition；Bindings m3（全文）；治理本文 §1.1～§1.5、§2.1～§2.5、§4.1～§4.7；orch-default v2.2 §5～§7；Profile default v2.5 §3.2 的 E-DA、E-EX、E-FA 列；`derivation-spec-e1.md` 第 4.4 節、第 6.0 節、第 6.6 節、第 5 節 G-10／G-11 列、第 13 節 CL-E1-6、CL-E1-18、CL-E1-19、CL-E1-22；`decision-20261119-issue22-qda.md`、`decision-20261119-issue22-qda2.md` 全文；`decision-20261117-high-risk-categories.md` 第 3.3～5 節；OC-1 §2.1、§4.2 與章節標題；R1、R2、Alternate records 全文；worklog 第 1～4、11～12 節；run record 第 5 節、第 6 節事件 45～54、CP-2；前例 `ruling-20261119-issue18-c1.md` 全文；`docs/conventions/git-commit-rules.md` |

沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行或匯入 `experiments/` 下的任何模組；沒有使用 `git status --ignored`；沒有網路請求；沒有修改受審檔案、契約或其他紀錄；沒有派工任何 subagent。

Ruling: R2-22-01 — 不 dismiss、不 defer（條件 1 不成立；H-3 需 DA 確認）、不交 DA 作為 design issue；要求 targeted rework，授權 cycle 2（自 R1 起的完整 fresh audit；只改 `holdout_eval.py`、`tests/test_e1_holdout_eval.py`、worklog；實質改變與 closure 證據見第 3.2 節），派工時點在 Q-DA-22-3 的 DA record 存在並依第 3.4 節選定分支之後。O-ALT-22-01 不是 finding，作為 Q-DA-22-3 route 至 Design Authority，須在 rework 派工之前取得。R1-22-01 已解決、C-R2-22-01 維持 non-blocking，不處置。沒有需要 acceptor 的新事項；AR-22-1～AR-22-5 不變。

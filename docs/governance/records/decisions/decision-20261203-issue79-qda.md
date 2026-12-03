# Decision record — ING-1（#79）的 DA concern C-1～C-3

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue79-qda`（2026-12-03） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 328）：ING-1 Executor 回報 DONE_WITH_CONCERNS，C-1～C-3 交 DA（orch-default P6） |
| Work item | ING-1（Issue #79），SPEC-ING v1（`derivation-spec-ing.md`，`b0e064c`） |
| 受審的實作 | `583f894`（只新增 `src/moto_copilot/history/__init__.py`、`reading.py`、`ledger.py`、`tests/history_synthetic.py`、`tests/test_history_reading.py`、`tests/test_history_ledger.py`）；worklog `docs/governance/records/worklog/issue-79.md`（`cb78288`）第 7 節 D-1、D-2 與第 10 節 C-1～C-3 |
| **結論** | 三項都在 OC-1 boundary 與 SPEC-ING 的契約內，都不改變 accepted 語義。**C-1、C-2 需要修改**：以 R1 之前的 targeted correction 在 ING-1 cycle 1 內完成（`plan_merge` 的處理順序與判定先後，加測試；CL-ING-1、CL-ING-2）。**C-3 不修改 ING-1**：目前的做法（非 `pace` 的雜湊接受大小寫、一律以小寫比對）在契約內；ING-2 的 `--reserved-hashes` 讀入時轉為小寫（CL-ING-3）。沒有 escalation |

## 1. 讀過的證據

`derivation-spec-ing.md` DD-ING-2、DD-ING-4、DD-ING-5、§6.1 的 AC(5)(6)；`src/moto_copilot/history/ledger.py` 的 `StoreState`、`TripEntry`、`plan_merge`（第 280～323 行）、`seed_state`；`tests/test_history_ledger.py` 的測試名稱（第 252～399 行）；worklog `issue-79.md` 第 1、7、10 節；`DESIGN.md` §5「資料處理流程（GPX）」第 5 項。沒有執行測試。

## 2. C-1：同一批中軌跡相同、位元組不同的兩個檔

**事實。** `plan_merge` 依輸入位置逐一判定；`track` 重複以「同批中先被接受的檔」比對。同一趟以兩種位元組匯出的兩個檔一起上傳時，先輸入的被接受。兩者的 `content_sha256` 不同，所以被接受的雜湊與編號隨輸入順序改變。ING-1 AC(6)「同一批的所有排列得到相同的『雜湊 → 代號』對應」在這個情形不成立；5040 種排列的測試沒有包含它。

**裁決：以排列不變為準（AC(6) 與 DD-ING-5 末句），修改。** DD-ING-5 的「依輸入的順序判定每個檔」是指**判定依輸入位置回報**，不是指先後勝負由輸入順序決定；DD-ING-5 同一段明定「同一批的不同排列得到相同的對應」，CR-P2 也要求改變上傳順序不影響結果。這是只有一種合理解讀的契約文字尚未寫清楚之處（治理 §3.6-A），由 CL-ING-1 寫定。理由還有一項：被接受的是哪一份位元組，決定保存區中留下的原始檔；它不應取決於檔案選取元件回傳的順序。

## 3. C-2：位元組等於保留項目、但本身不可讀取的檔

**事實。** 實作的先後是：不可讀取 → `reserved` → `content` → `track` → 接受（worklog D-1）。與 `holdout` 或 `excluded` 項目位元組相同、但 `read_upload` 回報原因代碼（例如太短）的檔，記為不可讀取，不計入 `skipped_reserved`。兩種計法都不會使它成為 `pace`。

**裁決：位元組的比對先於不可讀取的判定，修改。** DD-ING-2 對「重複」的定義只看雜湊，與檔案是否可讀取無關；`DESIGN.md` §5 第 5 項要求與保留行程或被排除行程內容相同的檔「以內容去重複略過」。被排除的那一趟正可能是因為資料不良而被排除，所以這個情形在真實使用中會出現；照目前的先後，畫面會告訴騎士研究用的行程「無法讀取」，與 §5 的語義不符。位元組的比對不需要解析，放在前面也最直接。新的先後由 CL-ING-2 寫定。這只改變判定的分類與計數，不改變哪些檔被加入。

## 4. C-3：非 `pace` 項目的雜湊大小寫

**事實。** DD-ING-4 對 `pace` 的兩個雜湊寫「64 個小寫十六進位字元」，對 `holdout`、`excluded` 的 `content_sha256` 只寫「64 個十六進位字元」。實作接受大寫，輸出保留原樣，唯一性與合併的比對一律轉小寫（worklog D-2；`ledger.py` 第 287 行與 `StoreState` 的唯一性核對）。

**裁決：在契約內，ING-1 不修改。** 實作照 DD-ING-4 的原文接受，並以小寫比對避免大寫的保留雜湊靜默地比對不到（H-3）；這是正確的 fail-safe。為了讓程式寫出的保存區一律是小寫、而且 Q-ING-1 (B)（acceptor 以 PowerShell `Get-FileHash` 計算，輸出大寫）可以直接使用，**ING-2** 的 `--reserved-hashes` 讀入時接受任一大小寫並轉為小寫後才交給 `seed_state`（CL-ING-3）。以最小的修改處理：ING-1 的樣式與比對不動。

## 5. 對 ING-1 R1 與 ING-2 的指示

1. **ING-1**：Executor 在 R1 之前，於 cycle 1 內完成 CL-ING-1、CL-ING-2 的 targeted correction（只改 `src/moto_copilot/history/ledger.py` 與 `tests/test_history_ledger.py`），把新的 subject、測試名稱與完整 pytest 的結果記入 worklog（C-1、C-2 標為依本 record 處理，worklog D-1 依 CL-ING-2 更新）。之後才派 R1；**R1 的 subject 是修正後的 commit**。
2. **R1 的範圍**另外核對：CL-ING-1、CL-ING-2 的 AC 文字；C-3 依本 record 判為在契約內（R1 核對非 `pace` 雜湊的每一個比對與唯一性核對都不分大小寫）；C-4（NaN、無窮的座標與無法換算的時間記為 `not_gpx`）由 R1 依 DD-ING-3 自行判定；C-5 是 NOT VERIFIED，屬 RB-7，不是 finding 的依據。
3. **ING-2**：Issue 內文加入 CL-ING-3 的 AC。ING-2 依賴的 `plan_merge` 介面不變（只改內部的先後），不影響 ING-2 的開始時點。
4. **時程**：C-1、C-2 的修改是 `plan_merge` 中兩處順序的調整與三組測試，不改變 12/5 開始 ING-2 的排程。

## 6. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** CL-ING-1 把 DD-ING-5 已寫的排列不變寫清楚；CL-ING-2 依 DD-ING-2 的定義與 `DESIGN.md` §5 第 5 項決定判定的先後；CL-ING-3 是 ING-2 讀入的正規化。三者都是 derived contract 的 clarification（治理 §5.3 第 2 類）。
- **Boundary**：在 OC-1 boundary 內；不碰 FM-6、E2 凍結的檔或私有資料。
- **對既有 evidence 的影響**：`583f894` 的 AC(6) 結論在 C-1 的情形不成立，其他 AC 的測試不受影響；修正後重跑完整 pytest。
- **Escalation：沒有。** E-DA/D1 不成立：C-1 由 AC(6) 與 CR-P2 的文字裁決，C-2 由 DD-ING-2 與 `DESIGN.md` §5 裁決，C-3 由 DD-ING-4 的原文與 H-3 裁決，證據足夠。E-DA/D2 不成立：本 DA 先前的決定沒有被 FA ruling 或 Reviewer finding 推翻；這三項是 Executor 提出的 concern。

沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有執行任何測試或 `experiments/` 下的腳本；沒有網路請求；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-ing.md` 的追加段落，本機 commit，不 push。

Decision: ING-1 的 C-1、C-2 在契約內但需要 R1 之前的 targeted correction — C-1 依 CL-ING-1 改為依 `content_sha256` 由小到大（相同時依輸入位置）處理同一批、判定依輸入位置回報，使所有排列得到相同的對應；C-2 依 CL-ING-2 改為 `reserved` → `content` → 不可讀取 → `track` → 接受的先後；C-3 在契約內、ING-1 不修改，ING-2 的 `--reserved-hashes` 讀入時轉小寫（CL-ING-3）；R1 的 subject 是修正後的 commit；不改變 accepted 語義；沒有 escalation。

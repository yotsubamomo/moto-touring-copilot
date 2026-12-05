# Decision record — Issue #30（VAL-1）的 routing signal QDA-30-01：`rank_key` 的時間元素

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue30-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`），轉交 Issue #30 R1 audit 的 routing signal |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-VAL v1（`derivation-spec-val.md` §4.4 ST-2、ST-3） |
| 讀過的證據 | `docs/governance/records/audit/issue-30-c1-r1.md` 第 2 節「QDA-30-01」與第 7 節 C-1～C-7（R1 `Verdict: PASS`，commit `b5c6778`）；`docs/governance/records/worklog/issue-30.md` D-9 與 C-1；`src/moto_copilot/validator/status.py` 的 `_departure`、`rank_key`、`recommend`、`representative_failure`（第 90～187 行）；`src/moto_copilot/plan/validate.py` 的 `_whole_seconds`、`_instant`、`_floor_seconds_between`（#29 R1-29-01 的修正）；`derivation-spec-val.md` §4.4；`derivation-spec-con.md` SC-1、V-12；`decision-20261120-issue29-qda.md`；`git show 0d8ea9e --stat` |
| **結論** | ST-2 的「比較前先解析為 `datetime`」寫的是**比較的語義**（依時刻比較，不依字串），不是對公開回傳型別的要求。`rank_key` 的時間元素是一個**精確、全序、與時刻順序一致**的值即可；現在的 `(整秒的有時區 datetime, 去掉結尾 0 的小數位數字)` 合乎契約。**產物不需要修改。** 不改變 accepted 語義；沒有 escalation |

## 1. 問題

SPEC-VAL §4.4 ST-2 寫 `rank_key(candidate) = (狀態等級, departure_time)`，同節末句寫「`departure_time` 以 SC-1 的字串比較前先解析為 `datetime`」。VAL-1 的實作（`status.py:104`、`:133`）把第二個元素表示成 `(整秒的有時區 datetime, 去掉結尾 0 的小數位數字字串)`，因為 SC-1 允許任意位數的小數秒，而 Python 的 `datetime` 只保留 6 位。這個表示是否合乎 ST-2？還是 ST-2 要求公開回傳的第二個元素必須是單一的 `datetime`？若是後者，怎麼同時保留 SC-1 允許的 6 位以上小數並與 V-12 一致？

## 2. 裁決

**合乎契約；不需要修改。** 依據：

1. **那一句的用意。** ST-2 的依據是 SPEC-001 7.3（狀態相同取 `departure_time` 最晚的）與 D1～D6；要防止的是以字串比較時刻（例如不同的寫法造成錯誤的先後）。「解析為 `datetime`」是本 DA 寫的達成方式，當時沒有考慮 SC-1 的 6 位以上小數。它規定的是**依時刻比較**，沒有規定 `rank_key` 對外的 Python 型別。SPEC-VAL 沒有任何 AC 要求 `rank_key` 的元素是 `datetime`；ST-2 的 AC 是排序的結果（D1～D6、順序無關、重複是錯誤）。
2. **單一 `datetime` 與已裁決的內容衝突。** 只用 `datetime` 會把第 7 位以後才不同的兩個出發時間變成相同的鍵，ST-2 會因此報錯，ST-3 也一樣；或者需要截斷小數或收窄 SC-1，而 #29 的 R1-29-01 已經裁定不得截斷、不得收窄 SC-1（V-12 的精確比較）。所以「必須是單一 `datetime`」這個讀法沒有一個合乎既有契約的實作，不是合理的讀法。
3. **實作的表示是正確的。** 整秒部分以 `datetime` 解析（保留不存在的日期時間的檢查）；SC-1 固定 `+08:00`，所以整秒的 `datetime` 依時刻排序。小數部分去掉結尾的 0 之後，兩個數字字串的字典順序等於它們所寫的小數的大小順序（左對齊、範圍在 [0, 1)），所以 `(整秒, 小數字串)` 的字典順序就是時刻的順序，`08:00:00.1` 與 `08:00:00.10` 是同一個時刻（平手）。這與 `plan/validate.py` 的 `_instant`（V-12、V-15、V-16 使用）是同一個做法。Reviewer 以 1,849 組有理數比對、30 位小數的 V-12 整合探測與 7 位小數的回歸測試證明排序與 V-12 一致。

**Clarification（CL-VAL-1，追加在 `derivation-spec-val.md` 第 13 節）：**

- ST-2、ST-3 中的 `departure_time` 以**時刻**比較：任何能精確表示 SC-1 允許的全部小數位數、其順序等於時刻順序、而且相同時刻相等的表示都合乎契約。「先解析為 `datetime`」指的是依時刻比較，不是公開型別的要求；不得截斷小數，也不得因為小數位數多而拒絕合法的 SC-1 時間。
- `rank_key` 的回傳值是**只供比較的鍵**：呼叫者只能比較兩個 `rank_key`（或使用 `recommend`、`representative_failure`），不得依賴第二個元素的內部形狀，也不得把它當成出發時間使用。需要出發時間的程式自己讀候選的 `departure_time`。

## 3. 必要的 deltas

- **#30（VAL-1）：沒有。** `status.py`、測試與 worklog D-9 都不需要修改；C-1 依本 record 結案。Ticket completion 依 orch-default §7 核對 P6 時引用本 record。
- **之後的 Tickets：**

| ID | Ticket | Requirement |
| --- | --- | --- |
| R-30-PLN3-1 | PLN-3 | 選出推薦候選只用 `validator.recommend`；需要排序時只比較 `rank_key` 的回傳值（CL-VAL-1 第 2 點），不拆開或重新組成它。`plan_id`（EV-6）由候選的出發 `datetime` 產生，不由 `rank_key` 取得 |
| R-30-PLN4-1 | PLN-4 | `best_status`、`found` 的判定與 RP-1 的結束只用 `validator.best_status`、`recommend`；不自行實作排序 |
| R-30-PLN6-1 | PLN-6 | `representative` 只用 `validator.representative_failure`；固定模板中的出發時間以 DF-1 由 `departure_time` 格式化，不由 `rank_key` 取得 |

這三項與 SPEC-PLN 原本的做法一致（EV-6、RP-6、AS-5 已指定呼叫 VAL 的函式），只是明寫不得依賴 `rank_key` 的內部形狀。

## 4. C-2～C-7

同意 reviewer 的處置，都在契約內，本 record 不另作裁決：C-2、C-3、C-7 不需要修改；C-4（分鐘顯示相同而實際已超期）是 DF-1 的已知顯示結果，判定用完整時刻，維持現狀；C-5（延後載入）由 Orchestrator 在 VAL-2／VAL-3 派工時傳遞；C-6（`eta_safe_end` 取最後一段）由 PLN-3 的整合測試核對（EV-6）。

## 5. 是否改變 accepted 語義；boundary；escalation

**否。** CL-VAL-1 只把本 DA 在 ST-2 寫的達成方式改寫成它要表達的比較語義；SPEC-001 7.3、7.5、D1～D6、SC-1 與 V-12 都不變，排序的結果不變，沒有放寬任何檢查。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（E-DA/D1：「必須是單一 `datetime`」的讀法沒有合乎 R1-29-01 的實作，現有證據足以裁決；E-DA/D2：沒有 FA ruling 或 finding 爭議本 DA 的先前決定，reviewer 只要求確認）。

## 6. 執行紀錄

只讀了「讀過的證據」列的檔案與 `git show 0d8ea9e --stat`；搜尋都限定在上列路徑。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision (QDA-30-01): ST-2 的「解析為 `datetime`」是依時刻比較的語義，不是公開型別的要求；`rank_key` 的時間元素 `(整秒的 aware datetime, 去掉結尾 0 的小數位數字)` 合乎契約，產物不需要修改；`rank_key` 只供比較（CL-VAL-1）；不改變 accepted 語義；沒有 escalation。

# Decision record — R4（兩個縣市）的題目：改出在 R1～R3，E2D-4 取消

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261129-e2d4-qda`（v1） |
| 日期 | 2026-11-29 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 289，HEAD `329ca0e`） |
| 依據 | E2D-4 的 worklog `docs/governance/records/worklog/20261129-e2d4-multi-county.md`（`f937b33`）§2：`ForecastSnapshot.__post_init__`（`src/moto_copilot/sources/forecast.py`，EF-6）只接受 1 個來源，或「3 小時後接 12 小時」的 2 個來源；兩個縣市的聯集被拒絕；`snapshot_from_json` 用同一個型別。W-E2-BANK worklog 第 14 節：R4 的題是 Q04、Q05、Q08（`control`，`RE-002`）、Q14，bundles DB-10、DB-11、DB-12。SPEC-001 4.8、SPEC-WX DD-WX-5（規則 3 的範圍：來回行程是整段回程）；第一階段紀錄 R-S2；D-23 |
| **結論** | 選 (ii)：R4 的四題改出在 R1～R3；E2D-4 取消；R4 不在 E2 中使用（Q-E2D4-2，D-19 適用，建議 (A)）；產品的限制記為 TI-SRC-MULTICOUNTY 並揭露。不改變 accepted 語義；沒有 escalation |

## 1. 三個選項

- **(i) 只用一個縣市的快照**：不成立。R4 是嘉義車站（嘉義市）↔ 阿里山車站（嘉義縣）的來回行程；規則 3 的範圍（方案 A 是整段回程，方案 B 是最後 20%）都以回到嘉義市作結，範圍內有嘉義市的路段——只用嘉義縣的快照會使它們是 `AREA_UNMAPPED`、規則 3 是 UNKNOWN，與題目的設計（真實預報、`OK`）不符；只用嘉義市的快照則大部分的路段對不到。A2 的 T7 也會對另一個縣市的路段回傳 `null`。
- **(iii) 修改 `sources.forecast`**：它在 EF-6 中；第二階段之前的修改需要錯誤修正的 decision record、獨立的 Ticket 與 audit，而且會牽動 SPEC-SRC 與 SPEC-WX 已接受的快照格式與讀取。以剩下的用量（約 9% 的每週額度）與第二階段的時程，不在第二階段之前做。
- **(ii) 改出在 R1～R3**：可行，不需要任何程式的修改，題目的總數與必備題都可以維持。**採用。**

## 2. 裁決與指示

**W-E2-BANK（第二個 session，回到第一段的做法，然後進行 (c)）：**

1. 以 R1～R3 的題取代 Q04、Q05、Q08、Q14（`question_id` 可以沿用）：每題維持原設計的目的（預期的狀態與情境）——Q08 的 `control` 情境改到 R1～R3 中的一條路線，新的模擬情境檔（例如 `road-events-E2-RE-003.json`，SRC-3 的格式，`simulated`，日期 2026-12-01），`RE-002` 的檔刪除（它還沒有 commit）。
2. 計數維持 `N_total` 15、`N_weather_real` 13、`N_weather_sim` 2；預期可行與 `INFEASIBLE` 照原設計的數目（各至少一題，BK-3）；來回行程的兩種規則 3 必備題（Q11、Q12，模擬）不受影響。
3. DB-10、DB-11、DB-12 改為新題的 bundles（路線改為 R1～R3；`bundle_id` 可以沿用），或取消並新增；`E2-BANK-v1.json` 更新後記錄新的 SHA-256。
4. 新題照第一個 session 與 (a) 的全部規則：`hand_values`（D-25、D-30 的兩個路徑與四個值）、CL-SRC-30 的 `pop_for`（`OK`）、CL-S2-1（R1～R3 的鄉鎮紀錄都一致）、CL-E2-21～24。
5. `ATTRIBUTION.md` 與 worklog 的設計表依新的題更新；記錄 R4 不在 E2 中使用的原因（引用本 record）。

**W-E2-DATA-RUN 的 B 部分：**

1. R1、R2（南投縣）與 R3（臺中市）的 bundles 照 `decision-20261129-e2-bundles-qda.md` 第 3 節建立；新題的 bundles 在 W-E2-BANK 更新 `E2-BANK-v1.json` 之後建立（以新的 SHA-256）。
2. 不建立任何 R4 的 bundle；R4 的路線目錄與鄉鎮紀錄留在 repo 外、不進凍結清單（凍結清單的 `route_snapshots`、`route_catalogs` 只列題目用到的路線）。
3. 其他照 `decision-20261129-e2-bundles-qda.md` 第 3 節（不需要 E2D-4）。

**E2D-4**：取消；不修改任何程式；worklog 以「取消（本 record）」結束，不需要 audit。

## 3. 產品的限制與揭露

產品的規則 3 只接受一個預報快照，而快照只能是一個縣市的資料（`ForecastSnapshot` 的來源規則）；所以**經過兩個以上縣市的路線，另一個縣市的路段沒有降雨機率（`AREA_UNMAPPED`），規則 3 在範圍內有這種路段時是 UNKNOWN**（fail closed，不是錯誤的 PASS）。記為 **TI-SRC-MULTICOUNTY**（owner DA）：第二階段之後，若要支援跨縣市的路線，以 SPEC-SRC 與 SPEC-WX 的新版本修改快照的格式與讀取（含 R-S9 以外的影響核對）。DOC-8 在 `DESIGN.md` 的 Limitations 與 E2 的報告寫明：E2 的路線都只經過一個縣市；跨縣市的路線目前的規則 3 是 UNKNOWN。

## 4. 給 acceptor 的問題

**問題 Q-E2D4-2（D-19 適用）：E2 不使用 R4**

> D-23 的四條路線中，R4（嘉義車站 ↔ 阿里山車站）經過嘉義縣與嘉義市兩個縣市；目前的產品只能用一個縣市的預報判定規則 3，所以 R4 的題目無法以真實預報得到規則 3 的結果。要怎麼處理？
> - (A) E2 只使用 R1～R3；R4 的四題改出在 R1～R3，題數與必備題不變；跨縣市路線的限制在報告中揭露 (Recommended)
> - (B) 先修改產品使它支援跨縣市的預報，再出 R4 的題（修改已凍結的程式，第二階段會延後）

## 5. 是否改變 accepted 語義；escalation

不改變：SPEC-E2 的格式與檢查、EF-6、已接受的 Spec 都不變；只是在 D-23 允許的路線中少用一條，並揭露產品已有的限制。**Escalation：沒有。**

Decision: 選 (ii)——R4 的四題（Q04、Q05、Q08、Q14）改出在 R1～R3，題數 15／13／2 與必備題不變，`control` 情境改到 R1～R3 的新情境檔；E2D-4 取消；B 部分不建立 R4 的 bundle；跨縣市的路線的規則 3 是 UNKNOWN，記為 TI-SRC-MULTICOUNTY 並揭露；Q-E2D4-2（D-19，建議 (A)）；沒有 escalation。

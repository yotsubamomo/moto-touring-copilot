# Decision record — W-DOC-LIC 的 C-1～C-9：外部服務的使用條款與出處

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-doc-lic-qda`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 265，HEAD `e6263bb`） |
| 依據 | W-DOC-LIC 的 worklog `docs/governance/records/worklog/20261128-doc-lic.md`（`0efce61`，SHA-256 `25d1ea08…30a0`）；`decision-20261128-issue73-qda.md` §3；D-21、D-22、D-26、D-27；`derivation-e2-stage2-data.md` 第 2 節（凍結資料在 repo 外，A-10 的預設）；`src/moto_copilot/planner/assemble.py` 第 429 行（`EV-ROUTE` 的 `source`：「路線引擎 {engine_name}（OpenStreetMap 圖資）」）；root `CLAUDE.md`（送往外部服務的內容不得含使用者或專案的個人資訊） |
| **結論** | 不改變 accepted 語義。過去的 Valhalla 請求頻率超過 FOSSGIS 的限制，照實揭露，凍結的路線快照仍可使用。新的 work items：W-SRC-ATTR（Lightweight，現在）、W-DOC-LIC-2（Lightweight，Q-DOC-2 之後、DOC-8 之前）、W-DOC-LIC 的 independent audit（DOC-8 之前）；新的 tracked items：TI-RTE-THROTTLE、TI-OSM-ATTR、TI-LIC-UA、TI-LIC-PUBLIC。給 acceptor：Q-LIC-1（acceptor 才能回答，附建議）、Q-DOC-2（D-19 適用）；C-1 另向 acceptor 報告（不需要回覆） |

## 1. 裁決

| # | 裁決 |
| --- | --- |
| **C-1** Valhalla 的請求頻率（過去） | (1) **揭露**：本 record 是 DA 的紀錄；Orchestrator 在 run record 記錄事實（W-E2-ROUTE 中 R3、R4 的請求有兩次在同一秒內送出 2 個，15 個請求在 14 秒內），並在 W-E2-ROUTE 的 worklog 加一節引用本 record（只追加）。E2 的報告（DOC-8 與 E2-5 的報告）在資料取得的方法中寫一句事實：「取得路線快照時，請求的頻率曾超過公開伺服器每秒 1 個請求的使用條件；之後沒有再送出請求」，不淡化也不誇大。(2) **凍結的快照仍可使用**：使用條件約束的是服務的使用方式，不是回應資料的正確性或授權；資料本身依 ODbL 使用（C-6）。不重新取得（D-26 的額度已用完，重新請求也只會增加使用量）。(3) **之後的使用**：任何新的 Valhalla 請求之前，產品的路線程式必須有節流（同一個 transport 的連續請求間隔至少 1 秒、依序送出）——記為 **TI-RTE-THROTTLE**；它修改 `routing/`（EF-6），所以在第二階段之前不做，第二階段之後以自己的 work item（Ticket，H-1，independent audit）實作，並且在它完成之前不送出任何新的 Valhalla 請求（Live Mode 的路線請求也包括在內）。(4) **告知 acceptor**：是。由 Orchestrator 在下一次向 acceptor 的報告中明確寫出（這是 acceptor 授權的網路使用中發生的偏離），不需要 acceptor 回覆 |
| **C-2** 氣象署的顯名聲明 | **適用，保守處理。** 三個結構摘要由氣象署的回應導出（鍵的結構、元素名稱、縣市名稱、日期範圍），而使用規範把未標示視為未取得授權；不論它們是否算「衍生物」，補上聲明沒有成本，也不改變任何紀錄。做法：**不修改**已審查、已記錄雜湊的三個 JSON；新增 **W-SRC-ATTR**（Lightweight，現在，沒有網路）：在 `experiments/cwa_probe/results/ATTRIBUTION.md` 寫出附件要求的三項：「提供機關／交通部中央氣象署　資料名稱：鄉鎮天氣預報（F-D0047-021、F-D0047-023、F-D0047-089、F-D0047-091）、日出日沒時刻（A-B0062-001）」、「依政府資料開放授權條款－第1版釋出」、條款連結 `https://data.gov.tw/license`；並說明本目錄的摘要由這些資料的回應導出。README 與 `DESIGN.md` 的出處由 DOC-8 依同一文字寫（W-SRC-ATTR 只寫這一個新檔與 worklog） |
| **C-3** 通用的 User-Agent | **記錄為已知的偏離，不再送出請求。** Nominatim 與 FOSSGIS 要求可識別應用程式的 User-Agent；本專案依 root `CLAUDE.md`（送往外部服務的內容不得含使用者或專案的個人資訊）送出通用的名稱，兩者衝突。過去的請求（D-21：實際 6 個；D-22／D-26：18 個）已結束，照實揭露（與 C-1 同一句的方法說明中提到）。之後若需要再對 Nominatim 或 FOSSGIS 送出請求，識別資訊的內容（應用名稱、是否含 repo 網址或聯絡方式）屬 acceptor 才能決定的事（個人或專案資訊的公開），屆時以問題提出——記為 **TI-LIC-UA** |
| **C-4** 沒有 Referer | **在條件之內。** FOSSGIS 的要求是「技術上可行時」；本專案的請求不是由網頁發出，沒有可以合理填入的 Referer。記錄即可，不需要修改 |
| **C-5** OSM 的出處寫法 | (1) **文件**：DOC-8 依 W-DOC-LIC worklog 的寫法（標示 OpenStreetMap 與其貢獻者、表明 ODbL 並連到 `https://www.openstreetmap.org/copyright`；經 FOSSGIS 的 Valhalla 另加 `https://www.openstreetmap.org/fixthemap`），W-DOC-LIC-2 取得的 OSMF Attribution Guidelines 若有更明確的寫法，以它為準。(2) **產品**：`planner/assemble.py` 第 429 行的 `EV-ROUTE` 文字與介面的顯示不足以滿足顯示的要求——記為 **TI-OSM-ATTR**，併入 W-APP-WX 的 derivation（第二階段之後）：Evidence 的 `source` 文字與介面的路線結果旁的標示與連結。它修改 `planner/assemble.py`（EF-6），所以第二階段之前不改；E2 的 A3 輸出只在凍結的實驗中使用，不對外顯示，所以第二階段之前沒有顯示上的義務。Owner：DA（W-APP-WX 的 derivation） |
| **C-6** ODbL 的 share-alike | (1) **在 repo 外的資料**（路線快照、地標座標、路線目錄、`SegmentTowns`、鄉鎮紀錄）維持在 repo 外、不公開（A-10 的預設）；在 acceptor 另外決定之前不進 git、不散布——記為 **TI-LIC-PUBLIC**。(2) **進 git 的檔中由 OSM 導出的內容**（例如題庫的 `route_text` 中的道路名稱與里程、標準答案的 `rule3_table` 中各路段的累計距離）屬由 OSM 資料產生的內容；它們公開（push）時要有 OSM 的 attribution，是否同時以 ODbL 提供這些部分屬 acceptor 的決定（Q-LIC-1）。(3) **W-E2-BANK 的增加的責任**：依 Q-LIC-1 的回答，在 `experiments/e2/bank/` 加一份出處說明（`ATTRIBUTION.md`，OSM、氣象署、加油站資料、鄉鎮界線），列出哪些檔含由它們導出的內容。(4) W-E2-FREEZE 的凍結清單只有雜湊與識別碼，不含 OSM 的內容，不受影響 |
| **C-7** 聯絡 email、寫死的服務網址 | **只記錄。** 聯絡 email 的要求針對使用該服務的公開網站；本專案的介面在本機執行，沒有公開部署。若之後要公開部署，聯絡資訊屬 acceptor 的決定（TI-LIC-UA 的同一類）。服務網址寫成常數是 SPEC-R1 的設計（CL-R1-9，H-1：防止連到其他主機），FOSSGIS 的建議是給一般使用者的；不修改 |
| **C-8** 沒有取得的頁面（NOT VERIFIED） | 以 **W-DOC-LIC-2** 補齊（Q-DOC-2）：OSMF 的 Attribution Guidelines、OSMF 的 Terms of Use、氣象署的使用說明頁，最多 3 個 GET，規則與 W-DOC-LIC 相同；在 DOC-8 之前。Q-DOC-2 沒有被採用時，DOC-8 以 FOSSGIS 頁的範例寫，並標明逐字的指引沒有取得 |
| **C-9** 是否需要 audit | **需要。** W-DOC-LIC 的紀錄含遵循與否的判斷（包括 C-1 的違反），而它會成為公開文件中出處與使用條件陳述的依據（H-3）。Orchestrator 派一次 independent audit（範圍：worklog 第 3～5 節的表與結論，依它記錄的原始頁的雜湊與既有的 worklog、run record 的請求紀錄核對；不送出任何網路請求），在 DOC-8 之前結案。`decision-20261128-issue73-qda.md` §3 的「不需要另外的 audit」由本條取代 |
| **C-10** D-21 的「14」 | 記錄即可：D-21 的 14 是上限，實際送出 6 個；本 record 與之後的陳述都以實際的 6 個為準 |

## 2. 新的 work items

| ID | Lane | 內容 | 時點 |
| --- | --- | --- | --- |
| **W-SRC-ATTR** | Lightweight（沒有網路；不需要 audit，DOC-8 的 R1 與 SPEC-DOC 的 SIA 核對文字） | 新增 `experiments/cwa_probe/results/ATTRIBUTION.md`（C-2 的文字）與 worklog；不修改任何既有檔 | 現在（不與 DOC-7 的 `DESIGN.md` 重疊） |
| **W-DOC-LIC-2** | Lightweight（網路：Q-DOC-2） | C-8 的三個頁面，最多 3 個 GET；worklog 補 W-DOC-LIC 的表 | Q-DOC-2 之後、DOC-8 之前 |
| **W-DOC-LIC 的 audit** | independent audit | C-9 | DOC-8 之前（可以等 W-DOC-LIC-2 完成後一起審） |

新的 tracked items：TI-RTE-THROTTLE（C-1 (3)；第二階段之後，在任何新的 Valhalla 請求之前）；TI-OSM-ATTR（C-5 (2)；W-APP-WX）；TI-LIC-UA（C-3、C-7；需要再對 Nominatim／FOSSGIS 送出請求或公開部署時）；TI-LIC-PUBLIC（C-6 (1)；repo 外的資料的公開需要 acceptor 的決定）。

## 3. 給 acceptor 的問題

**問題 Q-LIC-1（acceptor 才能回答：涉及公開 repo 中內容的授權；D-19 不代答）**

> 題庫與標準答案（`experiments/e2/bank/`，會進 git）含由 OpenStreetMap 資料導出的內容：道路名稱、路線的里程與各路段的累計距離。OpenStreetMap 的資料以 ODbL 提供；公開由它產生的內容時必須標示出處，而由它導出的資料庫若公開，要以同樣的條款提供。要怎麼處理？
> - (A) 這些檔照常進 git；在 `experiments/e2/bank/ATTRIBUTION.md` 標示 OpenStreetMap 的出處（© OpenStreetMap 貢獻者，ODbL，連到 copyright 頁），並寫明這些檔中由 OpenStreetMap 導出的部分依 ODbL 提供；路線快照與路線目錄等原始資料維持在 repo 外、不公開 (Recommended)
> - (B) 這些檔進 git 但只標示出處，不對導出的部分作授權聲明
> - (C) 這些檔不進 git（改放在 repo 外、只記雜湊；與 BK-1 不同，需要 DA 再 derive）

push 與 PR #71 的合併仍屬 RB-1，由 acceptor 自己進行，不在本題。

**問題 Q-DOC-2（D-19 適用）：W-DOC-LIC-2 的網路請求**

> W-DOC-LIC 的 6 個 GET 用完之前，OSMF 的 Attribution Guidelines、OSMF 的 Terms of Use 與氣象署的使用說明頁沒有取得，所以出處的逐字寫法與氣象署是否有請求上限仍是 NOT VERIFIED。要補取嗎？
> - (A) 補取這三頁各一次（最多 3 個 GET、不重試、通用 User-Agent、不送任何專案資料；只記錄條款的名稱、網址、出處的要求與使用限制，原始網頁放在 repo 外）(Recommended)
> - (B) 不補取：文件以已取得的範例寫，並標明逐字的指引沒有取得

都不涉及支出、憑證或 Bindings 的修改。

## 4. 是否改變 accepted 語義；escalation

不改變。凍結的路線快照、已審查的紀錄與第一階段的凍結都不受影響；產品的修改（TI-RTE-THROTTLE、TI-OSM-ATTR）都在第二階段之後、經自己的 work item 與 audit。**Escalation：沒有。**

Decision: C-1 照實揭露、快照仍可使用、之後的請求前必須有節流（TI-RTE-THROTTLE）、告知 acceptor；C-2 適用，以新的 `ATTRIBUTION.md` 補聲明（W-SRC-ATTR）；C-3 已知的偏離，之後的識別屬 acceptor（TI-LIC-UA）；C-4 在條件之內；C-5 文件依 worklog、產品屬 W-APP-WX（TI-OSM-ATTR）；C-6 repo 外的資料不公開、進 git 的導出內容依 Q-LIC-1；C-7 只記錄；C-8 以 W-DOC-LIC-2 補（Q-DOC-2）；C-9 需要 audit；問題 Q-LIC-1（acceptor）與 Q-DOC-2（D-19）；沒有 escalation。

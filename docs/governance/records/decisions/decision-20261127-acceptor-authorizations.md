# Acceptor decision：API 額度、氣象署授權碼、私有騎乘資料、地名詞彙、E2 的兩個待決問題與並行度

| 欄位 | 內容 |
| --- | --- |
| 決定者 | **acceptor**（專題負責人），2026-11-27 在主 session（`4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以選項提問回答。本檔由主 session 轉錄（Bindings §3.5），轉錄者不取得任何 authority |
| 起因 | 主 session 回答「還有 3～4 週來得及嗎」時指出：剩下的工作幾乎都卡在 acceptor 保留的授權上（RB-4、RB-3、A-4、RB-7）。acceptor 回覆原文：「先決定授權」 |
| 所在 run | OC-1 Run 7（`docs/governance/records/run/run-20261127-oc1-run7.md`） |

## 1. 提問與回答（回答為原文的選項標籤）

| # | 主題 | 提問摘要 | acceptor 的回答 |
| --- | --- | --- | --- |
| D-1 | RB-4 API 支出 | 開發、Demo 與 E2 的 Anthropic API 額度要授權多少（目前只授權了 C3 的 US$3，已用完；`DESIGN.md` §9.1 暫列整體上限 US$30） | 「US$30 全部 (Recommended)」：依 `DESIGN.md` §9.1，涵蓋 Planner 開發與 Demo、E2 Pilot 與正式 E2；累計 US$24 提醒、US$30 停止；之後再分配到各 work item |
| D-2 | Q-ACC-37-1（DA 要求逐字轉達） | 原文：「程式對一份支出授權的上限，是以估計的費用（依 token 數上界與 2026-11-03 的價格表）在同一次程式執行中累計並在超出前停止；它不讀帳單，重新啟動之後不記得先前的支出。請在授權時決定：(a) 是否接受以估計值執行上限，以及要不要在授權金額內預留差額；(b) 這份授權涵蓋一次執行還是多次執行——若是多次，跨次的總支出由執行的 session 在 worklog 或 run record 累計，超過時停止，是否接受這種做法？」 | 「接受，預留 20%，多次累計 (Recommended)」：(a) 以估計值執行上限，程式的上限設為授權額度的 80%；(b) 授權涵蓋多次執行，跨次總支出由 session 在 run record 累計，超過即停 |
| D-3 | RB-3 中央氣象署授權碼 | 目前狀態 | 「已有，會自己填 .env (Recommended)」：acceptor 親自填入未追蹤的本機 `.env`；Agents 依指示在授權的 work item 中使用它取得預報，網路請求只到氣象署；Agents 不讀出、不印出、不複製其值 |
| D-4 | RB-7 私有騎乘資料 | G-ING 與 E1 Lite 正式執行要授權到哪一步 | 「G-ING＋E1 Lite 正式執行 (Recommended)」：授權 G-ING 讀非保留行程（以明確路徑），並授權依 `FM-20261120-01` 執行 E1 Lite，保留行程依計畫最後讀一次；結果不含座標 |
| D-5 | A-4 地名詞彙 | 公開地標與公路清單怎麼產生 | 「Agents 草擬，我審核 (Recommended)」：DA 依公開知識草擬常見重機路線的公路與公開地標清單，acceptor 逐項刪改後接受；座標由授權的網路查詢取得 |
| D-6 | AQ-E2-1 真實行程題 | (A) 不出／(B) 重新凍結 E1／(C) 保留行程讀兩次 | 「(A) 不出真實行程題 (Recommended)」 |
| D-7 | AQ-E2-2 12/5 的 E2 凍結 | (A) 整體延後／(B) 12/5 先凍結程式／(C) 縮小 E2 | 「(B) 12/5 先凍結程式 (Recommended)」：12/5 只凍結 E2 的程式、提示與設定；題庫與資料快照在相關工作完成後再凍結（約 12/9），正式 E2 壓縮到 12/10–12/12 |
| D-8 | 並行度 | 維持 1、改成 2 或 3 | 「改成 2 (Recommended)」：只讓互不相依、不碰同一批檔案的工作同時跑；每張票仍各自審查 |

## 2. 這些決定的效果與還沒有生效的部分

1. **D-1、D-2（RB-4）**：授權的是**額度**（整體 US$30，含 C3 已用的 US$3 之外的新支出），不是任何一次具體的執行。每一個會花錢的 work item 由 DA 在 derivation 中分配它的子額度並寫明（W-PLN-LIVE、W-E2-PILOT、W-E2-RUN 等）；執行時一份 `SpendAuthorization` 的程式上限設為該子額度的 80%，跨次的累計由執行的 session 記在 run record，累計達到子額度或整體 US$30 時停止。OBS-ALT-4、R-37-LIVE-1 由 W-PLN-LIVE 的 derivation 處理。Bindings §2.6 的 RB-4 列描述「目前已授權的只有 C3」，要改成反映本決定，須經 Bindings m9（第 3 項）。
2. **D-3（RB-3）**：授權碼由 acceptor 填入 `.env`；`.env` 仍不得進 git，Agents 不讀出其值。需要真實預報的 work item（W-VAL-R3、W-CON-WX、G-SRC 的預報部分、E2 的凍結資料）在 derivation 中寫明網路請求的對象與範圍。
3. **D-4（RB-7）**：RB-7(1) 要求「只限 acceptor 針對該 work item 以明確路徑授權的檔案」。本決定授權了範圍（G-ING 的非保留行程；E1 Lite 依凍結計畫的正式執行，含最後一次讀保留行程）；**每個 work item 讀取的明確路徑由 DA 在 derivation 中列出，經 acceptor 確認後才可讀**。私有資料與由它導出的位置資訊仍不得進 git、log、文件、evidence 或送往外部服務（RB-7(3)）。
4. **D-5（A-4）**：DA 草擬的清單只含公開地標與公路，不含 acceptor 的出發錨點或私人地點；acceptor 接受之前不得用於路線請求。地名轉座標的網路查詢服務由 DA 在 derivation 中提出，acceptor 接受後才可發出請求。
5. **D-6（AQ-E2-1 → A）**：E2 v1 沒有真實行程題；抵達時間誤差記為不適用；封存資料中 E2 的部分定為「無」，E1 的解封不再等待 E2（G-13 依此結束）。
6. **D-7（AQ-E2-2 → B）**：改變 `DESIGN.md` §9.3 已接受時程中「12/5 凍結題庫、路線快照與 Oracle」的定義，屬 contract change，本決定即 acceptor 的接受。DA 依此更新 SPEC-E2 的凍結條件；`DESIGN.md` 的文字同步由之後的文件工作處理。
7. **D-8（並行度 2）**：須以 Bindings m9 落實（第 320 行「並行度 1」與 OC-1 §116 引用的 Bindings 第 6 節）；m9 經 acceptor 針對其 commit 接受後才生效。生效前維持 1。
8. **AQ-E2-3**（凍結時沒有知識庫的處理）本次沒有提問；A-4 已授權，知識庫可能在題庫凍結前完成，屆時再問。

Decision (acceptor): RB-4 授權整體 US$30（程式上限為子額度的 80%，跨次累計記於 run record）；RB-3 由 acceptor 填入 `.env`；RB-7 授權 G-ING 的非保留行程與 E1 Lite 的正式執行（明確路徑逐一確認）；A-4 由 Agents 草擬、acceptor 審核；AQ-E2-1 選 (A)；AQ-E2-2 選 (B)；並行度改為 2（待 Bindings m9 接受）。

## 3. 追加：AQ-E2-4（2026-11-27，同一 session）

DA 在 CL-E2-15（`decision-20261127-e2-aq-answers-qda.md`）依 D-7 提出新問題 AQ-E2-4，預設為 fail closed（相關產品程式須在 12/5 前完成）。主 session 以選項提問。

| # | 主題 | 提問摘要 | acceptor 的回答 |
| --- | --- | --- | --- |
| D-9 | AQ-E2-4 | D-7 的「相關工作」是否包含 12/5 之後才完成的產品程式：規則 3 的產品判定（W-VAL-R3）、天氣工具（W-CON-WX）、G-SRC 的工具、A2 的天氣工具，可能還有知識庫 | 「包含，可在 12/9 前完成 (Recommended)」：這些產品程式可以在 12/5 之後、第二階段凍結（約 12/9）之前完成；E2 的提示與設定仍在 12/5 凍結不改 |

效果：取代 CL-E2-15 對 AQ-E2-4 的 fail-closed 預設；第一階段（12/5）凍結的範圍限於 E2 的程式、提示與設定，D-9 所列的產品程式不在第一階段「12/5 之後不加功能」的範圍內，須在第二階段凍結前完成並經各自的 audit。DA 依此在 SPEC-E2 §14 寫定。

Decision (acceptor, 追加): AQ-E2-4 選「包含」——W-VAL-R3、W-CON-WX、G-SRC 的工具、A2 的天氣工具與知識庫可在 12/9 的第二階段凍結前完成。

## 4. 追加：W-E1-RUN 的明確路徑與結果進 git（2026-11-28，同一 session）

DA 在 `decision-20261128-w-e1-run.md`（commit `ce475e9`）第 7 節依 D-4 提出兩個問題。主 session 以選項提問（問題文字為該節的英文轉述，路徑、指令與步驟逐項相同）。

| # | 主題 | 提問摘要 | acceptor 的回答 |
| --- | --- | --- | --- |
| D-10 | W-E1-RUN 的明確路徑與執行者（RB-7(1)、(2)） | 讀取：`experiments/freeze/FM-20261120-01.json`；`data/private/e1_freeze/frozen/research-01.json`、`derived-public-01.json`；`data/private/e1_freeze/trip_manifest_e1.json`（先核對雜湊 `9928eba0…cceb6`）；`data/bmw/` 的檔名清單與對照表指定的 16 趟配速行程、4 趟保留行程的 GPX（排除的 1 趟不開啟）。寫入：`data/private/e1_run/` 與其下 `geometry/`、`pace_only/{public,private}/`、`archive/`、`final/{public,private}/`（S6 失敗時另用 `final-2/`）。順序 S3 → S4 → Orchestrator 核對 → S5（解封，只一次）→ S6；不連網、沒有 API 支出 | 「Confirm; Agent runs all (Recommended)」：確認，Agent 依序執行全部步驟（對應第 7 節問題 1 的 (A)） |
| D-11 | 結果的彙總數字進 git（RB-7(3)） | S4、S6 的公開結果表（JSON、Markdown，只有彙總，不含行程代號、座標、日期時間或檔名）是否進 git；repo 公開，push 即公開 | 「Copy into git (Recommended)」：複製到 `experiments/e1_lite/results/`，與 worklog 一起在本機 commit，不 push（對應問題 2 的 (B)） |

Decision (acceptor, 追加): W-E1-RUN 依 `decision-20261128-w-e1-run.md` 第 3 節的明確路徑由 Agent 執行全部步驟；S4、S6 的公開結果表複製到 `experiments/e1_lite/results/` 並在本機 commit（push 仍保留給 acceptor）。

## 5. 追加：W-PLN-LIVE-1、氣象署的結構探測、授權碼的變數名稱與加油站資料（2026-11-28，同一 session）

DA 在 `decision-20261128-w-pln-live.md`（commit `7e6ad63`）與 `derivation-spec-src.md`（commit `e991642`）提出三個問題。主 session 以選項提問（問題文字為 DA 原文的英文轉述，條件逐項相同），並另問授權碼在 `.env` 中的變數名稱（只問名稱，不問值）。

| # | 主題 | 提問摘要 | acceptor 的回答 |
| --- | --- | --- | --- |
| D-12 | W-PLN-LIVE-1（RB-4） | 12/5 凍結 Planner 提示之前，以真實 API 對 17 個合成示範案例各執行一次 Planner 的三個 LLM 步驟（技術檢查，不是 E2 的結果）；子額度 US$3.00（整體 US$30 之內），每次執行的程式上限 min(US$2.40, US$3.00−累計)，跨次累計（估計值）記於 run record；使用 `.env` 中 C3 用過的金鑰，只讀 `ANTHROPIC_API_KEY`、不印出；網路只連 `api.anthropic.com`；報告（只有合成內容與估計費用）進 git：`experiments/pln_live/results/` | 「Confirm (Recommended)」 |
| D-13 | W-SRC-PROBE（RB-3、D-3） | 網路只連 `opendata.cwa.gov.tw`；最多 6 個請求、各一次、不重試；鄉鎮天氣預報逐 3 小時與逐 12 小時、日出日沒時刻（代號為候選，由請求核對）；只查一個縣市；授權碼從 `.env` 讀取，不印出、不寫檔、不放進 URL；原始回應存在 repo 之外，只有結構摘要進 git | 「Confirm, Nantou (Recommended)」：縣市為南投縣 |
| D-14 | 氣象署授權碼的變數名稱 | 只問名稱，不問值；程式只讀這一個變數 | 「CWA_API_KEY」 |
| D-15 | 中油加油站資料（dataset 6065） | D-3 只授權到氣象署；如何取得 | 「Agent downloads once (Recommended)」：Agent 下載一次，網路只連 `data.gov.tw` 與該資料集指向的下載主機；原檔存在 repo 之外；轉換後的站點快照（公開資料，附出處與快照日期）之後放進 git |

Decision (acceptor, 追加): W-PLN-LIVE-1 以子額度 US$3.00 依 `decision-20261128-w-pln-live.md` 執行；W-SRC-PROBE 以南投縣、授權碼變數 `CWA_API_KEY` 執行；dataset 6065 由 Agent 下載一次，轉換後的站點快照之後放進 git。push 仍保留給 acceptor。

## 6. 追加：E1 公開結果表中的凍結清單建立時間（2026-11-28，同一 session）

W-E1-RUN 的 S7 發現四份公開結果複本都含凍結清單本身的 `created_at`（`2026-11-20T12:51:35+08:00`，已在 git 中 `experiments/freeze/FM-20261120-01.json` 第 30 行；不是行程日期，不由騎乘資料導出；FM-6 內的 `run_e1.py` 刻意寫入），與 D-11 提問中「不含日期時間」的描述不符。主 session 以選項提問。

| # | 主題 | acceptor 的回答 |
| --- | --- | --- |
| D-16 | 含凍結清單 `created_at` 的公開結果表是否照樣進 git | 「Commit as they are (Recommended)」：`created_at` 不屬「不含日期時間」的範圍；四份複本與 worklog 一起在本機 commit，不 push |

Decision (acceptor, 追加): E1 的四份公開結果表照原樣（含凍結清單的 `created_at`）在本機 commit。

## 7. 追加：W-SRC-PROBE 的日出日沒請求（2026-11-28，同一 session）

DA 在 `derivation-spec-src.md` §11 CL-SRC-11（commit `c142c4f`）提出問題。主 session 以選項提問（問題文字為 DA 原文的英文轉述，條件逐項相同）。

| # | 主題 | 提問摘要 | acceptor 的回答 |
| --- | --- | --- | --- |
| D-17 | 日出日沒請求（氣象署 `A-B0062-001`） | 程式只能以 `locationName=南投縣` 限定縣市，該資料集是否接受此參數沒有驗證；若無效，回應可能涵蓋全台各縣市（公開資料；原始檔留在 repo 之外、不進 git；摘要最多列 5 個地點名稱）；只送一次、不重試，是 D-13 之外的第二次執行（同一授權碼，網路仍只到 `opendata.cwa.gov.tw`） | 「Yes, send once (Recommended)」：送一次，接受回應可能涵蓋全台各縣市（對應 CL-SRC-11 問題的 (A)） |

Decision (acceptor, 追加): W-SRC-PROBE 的第二次執行送出 `A-B0062-001;locationName=南投縣` 一次，接受回應可能涵蓋全台各縣市。

## 8. 追加：氣象署原始回應的保存（2026-11-28，同一 session）

DA 在 `derivation-spec-src.md` §11 CL-SRC-12（commit `2448c7e`）提出問題，並要求告知 acceptor：第一次執行的兩個預報請求中 `locationName=南投縣,仁愛鄉` 沒有作用，回應涵蓋全台 22 個縣市，超出先前確認的「只查南投縣」；日出日沒的回應也涵蓋全部縣市（D-17 已事先接受）。主 session 以選項提問並告知上述情形。

| # | 主題 | acceptor 的回答 |
| --- | --- | --- |
| D-18 | 原始回應（三個，公開資料）的保存方式 | 「../cwa-probe-raw/ (Recommended)」：保存在 repo 之外、與 repo 同一層的資料夾 `../cwa-probe-raw/`（不進 git；日出日沒的回應也放這裡）。acceptor 已被告知預報回應涵蓋全部縣市 |

Decision (acceptor, 追加): 氣象署探測的原始回應保存在 `../cwa-probe-raw/`，不進 git。

## 9. 追加：常設的委任——之後的 acceptor 問題採建議選項（2026-11-28，同一 session）

acceptor 原文：「don't ask me , all use your recommends.」

| # | 主題 | acceptor 的指示 |
| --- | --- | --- |
| D-19 | 之後 DA 或主 session 向 acceptor 提出、且標有建議選項的問題 | 不再提問；一律採建議（Recommended）的選項 |

**範圍與記錄（主 session 轉錄時寫明的適用方式，不擴大授權）。**
1. 適用於 DA 在 derivation 或 decision record 中寫出、標有 (Recommended) 的 acceptor 問題，以及主 session 依同一方式整理、標有建議選項的問題。每一次採用都在 run record 記一個事件，並在本檔追加一列（問題原文的出處、採用的選項），與先前由 acceptor 親自回答的列區分（標為「D-19 委任」）。
2. 不因本指示而改變的事項：push、PR、merge 與 Issue 的關閉（RB-1）；超出 D-1 整體 US$30 或各子額度的支出；Bindings 或治理本身的修改；憑證的取得與輸入（由 acceptor 親自進行）；刪除資料。這些若出現在問題中，仍向 acceptor 確認。
3. 沒有標出建議選項、或建議選項本身需要 acceptor 才能提供的內容（例如路徑、金額、名稱）時，主 session 仍向 acceptor 確認。
4. acceptor 可隨時撤回本指示。

Decision (acceptor, 追加): 之後標有建議選項的 acceptor 問題一律採建議選項，不再提問；第 2、3 項的事項除外。

## 10. D-19 委任的採用紀錄

| # | 問題的出處 | 採用的選項（D-19 委任） | 日期與事件 |
| --- | --- | --- | --- |
| D-20 | `derivation-spec-src.md` §12.6 S2-1（B-E2-5，鄉鎮界線檔） | (A) Agent 下載一次：網路只連到 `data.gov.tw` 與該資料集指向的下載主機；原檔存在 repo 之外、與 repo 同一層的 `../src-boundary-raw/`；不進 git；授權依資料集的條款記錄 | 2026-11-28，Run 7 事件 160 |
| D-21 | `derivation-e2-stage2-data.md` §5 Q-S2-4（W-E2-GEO 的地名查詢） | (A) Agent 向 Nominatim 每個名稱查一次：最多 14 個 GET，只送公開的地標名稱、通用 User-Agent，結果放在 repo 外 | 2026-11-28，Run 7 事件 223 |
| D-22 | `derivation-e2-stage2-data.md` §5 Q-S2-5（W-E2-ROUTE 的真實路線請求，B-E2-8、SPEC-R1 NV-1） | (A) 授權：只連 `valhalla1.openstreetmap.de`；每條路線最多 4 個請求、不重試；只送公開地標的座標；快照放在 repo 外 | 2026-11-28，Run 7 事件 223 |
| D-26 | `derivation-e2-stage2-data.md` §11 Q-S2-6（W-E2-ROUTE 每條路線的請求數；取代 D-22 的「每條路線最多 4 個」） | (A) 單向每條最多 3 個、來回每條最多 5 個，合計最多 18 個（已用 3 個）；D-22 的其他條件不變：只連 `valhalla1.openstreetmap.de`、不重試、只送公開地標的座標、快照放在 repo 外 | 2026-11-28，Run 7 事件 233 |
| D-27 | `decision-20261128-issue73-qda.md` Q-DOC-1（W-DOC-LIC 的網路請求；DOC-6 C-3） | (A) Agent 取得氣象署開放資料、OpenStreetMap（經 Valhalla 與 Nominatim 使用）的公開說明頁各一次：最多 6 個 GET、不重試、不送任何專案資料、座標或憑證；只連該紀錄列出的主機；只記錄條款的名稱、網址、attribution 的要求與使用限制，並核對本專案已有的請求是否符合；原始網頁放在 repo 外 | 2026-11-28，Run 7 事件 262 |
| D-28 | `decision-20261128-doc-lic-qda.md` Q-DOC-2（W-DOC-LIC-2 的網路請求；W-DOC-LIC C-8） | (A) 補取 OSMF 的 Attribution Guidelines、OSMF 的 Terms of Use、氣象署的使用說明頁各一次：最多 3 個 GET、不重試、通用 User-Agent、不送任何專案資料；只記錄條款的名稱、網址、出處的要求與使用限制；原始網頁放在 repo 外 | 2026-11-28，Run 7 事件 267 |
| D-32 | `decision-20261129-e2-freeze-readiness.md` Q-FRZ-1（W-E2-FREEZE 第二階段的執行方式） | (A) 授權 Agent 以真實輸入執行凍結腳本；該紀錄第 2 節的核對（CL-S2-8 (4)、R-S7、R-S9、`freeze_e2.py` 本身的檢查、資料處理）全部成立之後才寫出 E2 的凍結清單並本機 commit（SA-1）；私有檔只讀 D-25 的兩個明確路徑並先核對雜湊；push 仍屬 acceptor（RB-1）。前提：W-E2-WX＋TOWN-RUN＋DATA-RUN 與 W-E2-BANK 的 audit 都 PASS | 2026-11-29，Run 7 事件 295 |
| D-36 | AQ-E2-3（`derivation-spec-e2.md` G2-17、CL-E2-17 (2)：凍結時知識庫不存在的處理）；DA 在 `derivation-spec-doc.md` §16 CL-DOC-9（`8ff3e59`）指出這一題在第二階段凍結之前就應提出而沒有提出 | (A) 在沒有知識庫的情況下凍結與執行 E2，並在報告與文件中揭露（A2 沒有知識庫工具，A3 的說明沒有知識庫的出處）。**本列在正式 E2 執行之後才記錄**（2026-12-03，事件 312）；這是程序上的缺口，照實記錄；E2 不需要重跑 | 2026-12-03，Run 7 事件 312 |
| D-39 | `derivation-oc1-remaining.md` §5 Q-REM-1（時程與 12/5 之後的功能；前例 Q-WX-1） | (A) 12/5 之後可以為 OC-1 剩餘的 Must 加功能，新的功能截止是 12/12，12/13～12/15 只做文件、修錯與判定，12/16 交付；E1 的凍結檔（FM-6、`experiments/freeze/`、E1 的分析計畫）與 E2 的凍結檔（兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`experiments/e2/` 的程式與凍結清單）一律不修改，E2 的重現以凍結 commit 為準 | 2026-12-03，Run 7 事件 324 |
| D-40 | `derivation-spec-kb.md` §11 Q-KB-2（W-KB-CONTENT 的網路請求；前例 D-27、D-28） | (A) Agent 取得公開說明頁各一次：最多 15 個 GET、不重試、通用 User-Agent、不送任何專案資料、座標或憑證；只連 `www.cwa.gov.tw`、`www.thb.gov.tw`、`www.cpc.com.tw`、`data.gov.tw`；原始網頁放在 repo 外 | 2026-12-03，Run 7 事件 324 |
| D-41 | `derivation-spec-kb.md` §11 Q-KB-3（車款規格；揭露型處理，前例 D-36） | (A) 不放特定車款的規格；油箱與油耗以 Rider Profile 的值為準，知識庫只放油量與續航的一般知識，文件揭露最小集合少了這一類 | 2026-12-03，Run 7 事件 324 |
| D-42 | `derivation-spec-conf.md` §11 Q-CONF-3（天氣表的列；介面呈現的選擇，前例 DELTA §10） | (A) 依規則 3 的範圍分兩組（來回：去程／回程；單向：範圍以外／最後 20%），相鄰而且預報時段、降雨機率、分類都相同的路段合成一列；每一格都是原始的值，不取平均或最大值 | 2026-12-03，Run 7 事件 334 |

S2-2（條件式：只在 W-SRC-APIDOC 查無鄉鎮層級的預報時才適用）尚未觸發。

## 11. 追加：E2 第二階段資料的路線、Rider Profile 與研究用配速表（2026-11-28，同一 session）

DA 在 `derivation-e2-stage2-data.md` §5（commit `7a23887`）提出 Q-S2-1～Q-S2-3；三題是 acceptor 才能回答的（D-5 的審核、acceptor 提供的值、RB-7 的私有資料），D-19 不適用，主 session 以選項提問（Run 7 事件 224）。回答為原文的選項標籤：

| # | 主題 | acceptor 的回答 |
| --- | --- | --- |
| D-23 | Q-S2-1：E2 的路線與地標（D-5／B-E2-7／G2-5） | 「Four routes (A) (Recommended)」：埔里酒廠 ↔ 武嶺（來回）、埔里酒廠 → 武嶺（單向）、東勢區公所 ↔ 谷關（來回）、嘉義車站 ↔ 阿里山車站（來回）；地標名稱照列；都是 CR-01 時寫定的公開路線與地標，不是 acceptor 的出發錨點 |
| D-24 | Q-S2-2：E2 的 Rider Profile（B-E2-11／G2-13） | 「Generic values (A) (Recommended)」：`tank_capacity_l` 17、`consumption_l_per_100km` 5.5、`reserve_pct` 20、`refuel_duration_min` 10、`default_break_interval_min` 90、`default_break_duration_min` 10（一般的重型機車，不是 acceptor 的車） |
| D-25 | Q-S2-3：研究用配速表的讀取與人工驗算值（RB-7／B-E2-9／G2-12） | 「Authorize; values in git (A) (Recommended)」：授權 W-E2-BANK、W-E2-FREEZE 與之後的正式 E2 讀 `data/private/e1_freeze/frozen/research-01.json` 與 `data/private/e1_freeze/frozen/derived-public-01.json`（先核對 `FM-20261120-01` 記錄的雜湊）；人工驗算值（每題兩個秒數，沒有行程代號、座標或日期）隨標準答案進 git |

Decision (acceptor, 追加): E2 用 D-23 的四條公開路線與 D-24 的一般 Profile；D-25 只授權上列兩個檔、只用於上列三個 work item，其他私有資料（GPX、保留行程、其他 `data/` 下的檔）仍不得讀取。

## 12. 追加：E2 題庫中由 OpenStreetMap 導出的內容的授權（2026-11-28，同一 session）

DA 在 `decision-20261128-doc-lic-qda.md`（commit `5b6b0df`）提出 Q-LIC-1；它涉及公開 repo 中內容的授權，只有 acceptor 能回答，D-19 不適用，主 session 以選項提問（Run 7 事件 269）。回答為原文的選項標籤：

| 編號 | 問題 | 回答與效果 | 時間 |
| --- | --- | --- | --- |
| D-29 | Q-LIC-1：題庫與標準答案（`experiments/e2/bank/`，進 git）中由 OpenStreetMap 導出的內容（道路名稱、路線里程、各路段的累計距離）的處理 | 「Commit + ODbL notice (A) (Recommended)」：這些檔照常進 git；W-E2-BANK 在 `experiments/e2/bank/ATTRIBUTION.md` 標示 © OpenStreetMap 貢獻者（ODbL，連到 copyright 頁），並寫明這些檔中由 OpenStreetMap 導出的部分依 ODbL 提供；路線快照與路線目錄等原始資料維持在 repo 外、不公開（TI-LIC-PUBLIC 不變）。push 與 PR #71 的合併仍屬 RB-1 | 2026-11-28，Run 7 事件 269 |
| D-30 | Q-S2-7（`decision-20261128-e2-bank-s1-qda.md`，`befe03f`）：標準答案的 `hand_values` 另需 CL-E2-4 的兩個不含休息的秒數（`safe_duration_norest_s`、`typ_duration_norest_s`）；D-25 原文只寫「兩個秒數」 | 「Authorize four values (A) (Recommended)」：每題四個秒數（保守、典型，以及兩者不含休息的值）都可以進 git（`E2-KEY-v1.json`）；研究用配速表的任何其他值、行程代號、座標或日期仍不進 git。D-25 的其他條件不變 | 2026-11-28，Run 7 事件 279 |
| D-31 | Q-E2D4-2（`decision-20261129-e2d4-qda.md`，`5ad3902`）：R4（嘉義車站 ↔ 阿里山車站）經過嘉義縣與嘉義市，產品的規則 3 一次只能讀一個縣市的預報；D-23 的四條路線中 E2 是否只用 R1～R3（改變 acceptor 在 D-23 選定的內容，所以由 acceptor 回答，不以 D-19 代答） | 「Use R1–R3 only (A) (Recommended)」：E2 只用 R1～R3；R4 的四題（Q04、Q05、Q08、Q14）移到 R1～R3，維持 15／13／2 與必備題；DOC-8 揭露規則 3 每條路線只支援一個縣市、E2 的每條路線都在一個縣市之內；R4 的資料留在 git 外 | 2026-11-29，Run 7 事件 290 |
| D-33 | Q-RUN-1（`derivation-e2-run.md`，`bec550c`）：E2 Pilot（3 題 × 3 個 arm）的支出與私有檔的讀取（RB-4、RB-7；D-19 不適用） | 「授權 US$3.00 (A) (Recommended)」：Pilot 子額度 US$3.00（D-1 的 US$30 之內），每次執行的程式上限 US$2.40；授權 Pilot 讀 `data/private/e1_freeze/frozen/research-01.json` 與 `derived-public-01.json`（先核對雜湊；只讀這兩個路徑）；Pilot 的凍結清單放在 `experiments/e2/pilot/`、本機 commit。Pilot 不是 E2 的結果 | 2026-12-03，Run 7 事件 302 |
| D-34 | Q-RUN-2（同上）：正式 E2（15 題 × 3 個 arm × 1 次）的支出（RB-4；D-19 不適用） | 「授權 US$15.00 (A) (Recommended)」：正式 E2 子額度 US$15.00（D-1 的 US$30 之內），每次執行的程式上限 US$12.00；只在 Pilot 達到通過條件之後執行；Pilot 實測的每題平均 × 15 × 1.5 超過程式上限時不執行並再問 acceptor；D-1 的 US$24 警告與 US$30 停止不變 | 2026-12-03，Run 7 事件 302 |
| D-35 | Q-RUN-KEY（`derivation-e2-run.md` §7 CL-RUN-1，`c5958b6`）：E2 Pilot 與正式 E2 的 Anthropic 金鑰如何提供（RB-3；D-19 不適用） | 「照 W-PLN-LIVE-1 (A) (Recommended)」：Agent 以 repo 外的一次性啟動程式呼叫已審查的 `experiments/pln_live/live_check.py` 的 `load_api_key`，只從 acceptor 填的 `.env` 讀 `ANTHROPIC_API_KEY` 到該次執行的記憶體，再在同一個程序呼叫 `run_e2.main`；金鑰不讀出、不印出、不寫入任何檔、保留的輸出或 worklog；Agent 本身不讀 `.env`。Pilot 與之後的正式 E2 都用這個方式 | 2026-12-03，Run 7 事件 304 |
| D-37 | Run 7 事件 322 之後、主 session 的提問（wrap-up）：在 Final Handover 之前把 OC-1 仍未完成的項目（AB-1、AB-3、AB-5 的端到端、AB-8 的天氣部分、AB-9、AB-13）做完，或揭露後以目前範圍交出 | 「Continue the items」：繼續做 OC-1 的未完成項目；下一步由 DA 排定其餘 Specs（W-APP-WX、W-PLN-ACQ、W-APP-CONF、G-ING、G-KB、G-RREQ、W-TGPX-TURN 等）的 derive 順序與範圍。push、PR #71 的合併與 Issues 的關閉仍屬 RB-1；新的支出、憑證與私有資料的範圍仍須另外詢問 | 2026-12-03，Run 7 事件 323 |
| D-38 | `derivation-oc1-remaining.md` §5 Q-REM-2（12/16 期限的轉錄；不是選項題） | acceptor 在 2026-12-03 的對話中口頭告知，原文：「照進度是16號前要完成」，之後補充「所以16號前做完是必須的」。效果：OC-1 剩餘工作以 **2026-12-16 之前完成 Final Handover** 為排程終點（比 OC-1 §5 的 12/20 早，是 acceptor 自己的時程決定，不改變任何 AB 的 PASS 條件）；`derivation-oc1-remaining.md` 的時程以本列為依據 | 2026-12-03，Run 7 事件 324 |
| D-43 | `derivation-spec-conf.md` §11 Q-CONF-1（正式入口如何取得 Anthropic 金鑰；RB-3，D-19 不適用：憑證） | 「(A) 讀你填的 .env (Recommended)」：產品啟動時，若環境中沒有 `ANTHROPIC_API_KEY`，就從 repo 根目錄、acceptor 自己填的未追蹤 `.env` 只讀這一行到該行程的記憶體（與 C3、E2 已使用的 `load_api_key` 相同的規則）；金鑰任何時候都不顯示、不印出、不寫入檔或紀錄；氣象署授權碼產品不讀；W-LIVE-2 由 Agent 啟動時也照這個方式，Agent 本身不讀 `.env`。CONF-5 的測試只用合成值，不需要真金鑰 | 2026-12-03，Run 7 事件 370 |
| D-44 | `derivation-oc1-remaining.md` Q-REM-3（時間不足時以揭露處理的範圍；D-19 不適用：放掉 Must 的一部分，OC-1 §4.2） | 「(A) All three may go (Recommended)」：若 12/11 結束時還沒做完，R-1（W-PLN-ACQ：Planner 規劃工具呼叫、產品中的即時取得、第一次規劃的加油）、R-2（W-TGPX-TURN：目標 GPX 的折返位置 CLI）、R-3（產品中為新路線發出的路線請求，只用既有快照）可以依序放掉並揭露；放掉的項目不寫成完成，`DESIGN.md` §9.7 與 §12 寫明。在期限內仍照原計畫做；Q-CONF-2 只在決定做 R-3 時才提問 | 2026-12-04，Run 7 事件 371 |
| D-45 | `derivation-oc1-remaining.md` Q-REM-4（W-LIVE-2 的支出；RB-4，D-19 不適用） | 「(A) US$3.00 sub-budget (Recommended)」：W-LIVE-2 以真實 API 執行 (a) AB-9 的合成示範情境（最多 3 個情境）與 (b) AB-1 的 Streamlit 一條來回行程（最多 3 次規劃）；子額度 US$3.00，在 D-1 的 US$30 之內；每次執行的程式上限 US$2.40，跨次累計記於 run record；金鑰依 D-35／D-43 的方式由 acceptor 的 `.env` 提供，Agent 本身不讀 `.env` | 2026-12-04，Run 7 事件 371 |
| D-46 | `derivation-spec-ing.md` Q-ING-1（保留行程與被排除行程的內容雜湊；RB-7(2)、D-4） | 「(A) One-time program reads bytes (Recommended)」：授權 W-ING-SEED 以一次性的程式只讀這 5 個檔（保留 4、被排除 1）的位元組計算 SHA-256，不解析、不讀時間或座標；檔案由 E1 行程對照表（先核對雜湊 `9928eba0…cceb6`）的非 `pace` 項目指定；雜湊只寫入 `data/private/` 之下的私有檔，不進 git、不印出、不寫入 worklog | 2026-12-04，Run 7 事件 371 |
| D-47 | `derivation-spec-ing.md` Q-ING-2（W-ING-SEED 的明確路徑與保存區的位置；RB-7(1)、(3)；D-4） | 「(A) Confirm; data/private/profile/ (Recommended)」：W-ING-SEED 讀取 `data/private/e1_freeze/trip_manifest_e1.json`（先核對雜湊）、`data/bmw/` 的檔名清單（只取名稱）、對照表 16 個 `pace` 項目所指的 GPX；寫入保存區 `data/private/profile/`（`.gitignore` 涵蓋，仍在 RB-7(1) 的 `data/` 保護之下），正式入口之後也使用這個位置；只有計數進 git，不連網，沒有 API 支出 | 2026-12-04，Run 7 事件 371 |
| D-48 | `derivation-spec-kb.md` §11 Q-KB-1（詞彙表的審核；D-19 不適用：D-5 規定 acceptor 逐項審核，前例 D-23） | 「(A) D-23 list + 2–5 DA-drafted (Recommended)」：產品詞彙表 v1 包含 D-23 已接受的三條公路與六個地標，加上 DA 草擬的 2～5 條公開公路；L2 產出後送 acceptor 逐項刪改，未經 acceptor 逐項接受的項目不進詞彙表 | 2026-12-04，Run 7 事件 372 |
| D-49 | `derivation-spec-conf.md` §11 Q-CONF-2（新路線請求的識別資訊與網路範圍；TI-LIC-UA、C-3；D-19 不適用：識別資訊屬 acceptor，網路請求範圍是 D-21 的形式） | 「(A) Project name + public repo URL (Recommended)」：產品為新行程向公開的 Valhalla 路線服務取得路線、為新地標向 Nominatim 查詢座標時，User-Agent 用專案名稱與公開 repo 的網址（不含個人姓名或 email）；每秒最多 1 個請求、依序送出；新地標的座標查詢最多 10 個請求，只查 W-KB-VOCAB 經 acceptor 審核過的公開地標。依 D-44，R-3 仍在計畫內（CONF-7），12/11 結束時未完成才放掉並揭露 | 2026-12-04，Run 7 事件 379 |
| D-50 | `decision-20261204-kb-vocab-draft.md` Q-VOC-1（產品詞彙表 v1 的新增公路，逐項審核；D-19 不適用：D-5） | acceptor 以逐項勾選回答，**V-1～V-5 全部接受，沒有修改**：V-1 北部橫貫公路（北橫、台7；入口 大溪區公所）、V-2 新中橫公路（台21；入口 水里車站）、V-3 南部橫貫公路（南橫、台20；入口 甲仙區公所）、V-4 花東海岸公路（台11；入口 花蓮大橋）、V-5 南迴公路（南迴；入口 楓港）。與 D-23 合計 8 條公路，達到 FR1「先 5–8 條」。名稱與地標位置的查證依 D-51 | 2026-12-04，Run 7 事件 385 |
| D-51 | `decision-20261204-kb-vocab-draft.md` Q-VOC-2（詞彙表 `sources` 的出處；形式同 Q-KB-2／D-40） | **主 session 依 D-19 代答 (A)（Recommended）**：W-KB-VOCAB 的 Executor 只連 `www.thb.gov.tw`（D-40 已列的主機），最多 5 個 GET、不重試、通用 User-Agent、不送任何專案資料、座標或憑證；核對被接受的每一條公路（含 D-23 的三條）的名稱與路線編號；`sources` 只寫實際取得的頁面與實際取得日期；原始網頁放在 repo 外；某條公路的名稱或編號在取得的頁面中找不到時，該項不寫入、Executor 停止並回報，由 acceptor 決定 | 2026-12-04，Run 7 事件 385 |
| D-52 | W-KB-VOCAB 的停止回報（`worklog/20261204-kb-vocab.md`，`91b4e92`）：`www.thb.gov.tw` 對程式只回傳防機器人的挑戰頁，D-51 的核對方式做不到；繞過挑戰不允許 | acceptor 選「Check against zh.wikipedia.org」：W-KB-VOCAB 的 Executor 改以 `zh.wikipedia.org` 核對被接受的 8 條公路（D-23 的三條與 V-1～V-5）的名稱與路線編號：只連這個主機，最多 8 個 GET（每條公路的路線頁一個），不重試，通用 User-Agent，不送任何專案資料、座標或憑證；`sources` 只寫實際取得、內容支持該項的頁面與實際取得日期；原始網頁放在 repo 外；某條公路的頁面取不到或不支持該項時，該項不寫入、Executor 停止並回報。取代 D-51 的主機與額度，D-51 其他條件照舊 | 2026-12-04，Run 7 事件 387 |
| D-53 | SPEC-KB phase acceptance（`decision-20261204-spec-kb-phase-acceptance.md` 第 6 節指示 4）：TI-KB-DEPTH 的缺口 G-1～G-3（公路局的山區道路與管制資訊、休息、油量與續航的一般知識）要另外授權網路請求補齊，還是維持 KB-v1 並揭露；DA 建議揭露（D-41、D-36 的前例） | 依 D-19 採 DA 的建議：**維持 KB-v1**，缺口由 SPEC-DOC v3 如實揭露，知識庫深度是否足夠由 acceptor 向老師確認（OC-1 §5）；本決定不授權任何新的網路請求。acceptor 之後可以推翻本決定、另行授權補齊（新的 work item 與網路範圍另行決定） | 2026-12-04，Run 7 事件 398（D-19 代答） |
| D-54 | W-LIVE-2 Q-LIVE-2（`derivation-w-live-2.md` 第 13 節）：正式入口的 Rider Profile 用哪一組值 | 依 D-19 採建議 **(A)**：D-24 的一般值（油箱 17 L、油耗 5.5 L／100 km、預留 20%、加油 10 分、每 90 分休息 10 分），出發錨點 null；紀錄寫明「一般的重型機車，不是騎士的車」。acceptor 可以推翻 | 2026-12-04，Run 7 事件 399（D-19 代答） |
| D-55 | W-LIVE-2 Q-LIVE-3（同上第 13 節）：氣象署請求 | 依 D-19 採建議 **(A)**：Phase B 當天以已審查的 `probe.py` 執行一次、3 個請求（南投縣 `F-D0047-021`、`F-D0047-023`，`A-B0062-001` 日期 F+1）；授權碼只由程式讀 `CWA_API_KEY`、只放 header；只連 `opendata.cwa.gov.tw`；每個請求一次、不重試；原始回應在 repo 外 `../cwa-probe-raw/live2/`；只有結構摘要進 git。不涉及憑證的取得或輸入。acceptor 可以推翻 | 2026-12-04，Run 7 事件 399（D-19 代答） |
| D-56 | W-LIVE-2 親自事項 A-1（`derivation-w-live-2.md` 第 13 節；RB-3）：repo 根目錄未追蹤的 `.env` 是否仍有 `ANTHROPIC_API_KEY` 與 `CWA_API_KEY`，Phase B 當天有效 | acceptor 回答 **「是，兩行都在」**（只回答是／否，沒有提供值）。Agents 不讀、不檢查 `.env`；Phase B 由產品的 `load_api_key`（D-43）與 `probe.py` 的 `load_key`（D-14）各讀自己的一行 | 2026-12-04，Run 7 事件 401（acceptor 親自回答） |
| D-57 | W-LIVE-2 Q-LIVE-1（同上第 13 節；RB-7(1)、(3)；D-4）：產品程式讀取 `data/private/profile/` 與 evidence 的去處 | acceptor 選 **(A)**：確認產品程式在 Phase A 的就緒核對與 Phase B 的規劃中讀取 `data/private/profile/`（`store.json` 與它列出的配速表、路段表與 16 趟配速行程的 GPX；Agent 不列出、不開啟、不寫入、不上傳、不按「更新 Profile」；`data/` 的其他路徑一律不讀）；PlanResult、畫面擷取、頁面文字與伺服器輸出都留在 repo 外的 `../live2-data/evidence/`（不進 git），Reviewer 可以唯讀該資料夾；git 只收 worklog（計數、狀態、規則結果、來源類別、出處的 `doc_id` 與公開網址、token 數與估計金額、檔案雜湊）與氣象署的結構摘要 | 2026-12-04，Run 7 事件 401（acceptor 親自回答） |
| D-58 | SPEC-DOC v3 Q-DOC3-1（`derivation-spec-doc-v3.md` 第 10 節）：已實作的介面決定（例如 D-42 的天氣表）記在哪裡 | 依 D-19 採建議 **(A)**：在 `docs/ui/UI_CR01_DELTA.md` 檔尾只新增一節實作紀錄，不改既有段落與狀態列，並寫明不是對提案的確認；由 DOC-12 執行。acceptor 可以推翻 | 2026-12-04，Run 7 事件 409（D-19 代答） |
| D-59 | W-LIVE-2 Q-LIVE-4（`decision-20261205-live2-phaseb-resume.md` 第 5 節）：Phase B 在 2026-12-04 第 3 步之後暫停、跨日後如何續接與第二次氣象署請求 | 依 D-19 採建議 **(A)**：在新的一天 F'（不晚於 12/12）重新開始 Phase B，以已審查的 `probe.py` 再送一次 D-55 形式的 3 個請求（南投縣 `F-D0047-021`、`F-D0047-023`，`A-B0062-001` 日期 F'+1；只連 `opendata.cwa.gov.tw`；每個一次、不重試）；原始回應放 `../cwa-probe-raw/live2-<F'>/`，只有結構摘要 `probe-<F'>-live2.json` 進 git；12-04 的取得保留為未使用、被取代的嘗試（摘要進 git，repo 外的檔不刪除）。支出仍依 D-45。acceptor 可以推翻 | 2026-12-04，Run 7 事件 428（D-19 代答） |
| D-60 | W-LIVE-2 independent audit F-1（`audit/20261205-live2-c1-r1.md`；RB-7(3)、RB-6）：本機 commit `cb5bda7` 的 worklog §15.3 寫入了由騎士配速導出的時刻與時間餘裕，契約 §10 與 D-57 不允許進 git；`cb5bda7` 與 `502a49c` 都未 push | acceptor 親自回答「改寫本機兩個 commit (Recommended)」：只改寫未 push 的這兩個 commit，把該列的時刻與餘裕換成 NOT RECORDED（值只留在 `../live2-data/evidence/b/`），再重建事件 430 的 commit；之後派 R2 只核對 F-1 | 2026-12-05，Run 7 事件 431 |
| D-61 | `decision-20261205-r1-disposition.md` Q-R1-1（R-1 是否現在放掉；D-19 不適用：放掉 Must 的一部分，OC-1 §4.2） | acceptor 親自回答「現在放掉並揭露 (Recommended)」：R-1（W-PLN-ACQ：Algorithm 1 第 08 行的規劃工具呼叫、產品中預報與暮光終的即時取得、第一次規劃的加油）現在依 D-44 放掉，不寫成完成；揭露文字依該 record 第 5 節由 DOC-12、DOC-13 寫入；`derivation-spec-doc-v3.md` DD-DOC3-1 (d) 成立 | 2026-12-05，Run 7 事件 431 |
| D-62 | `decision-20261205-oc1-judgement.md` Q-J0（C-J1：agy 自 1.5.18 自動更新到 1.5.19、1.5.22、1.5.23、1.5.24，期間沒有依 Bindings §3.3 重做 probe 就完成的 audit 如何處理；D-19 不適用：Bindings 的適用例外） | acceptor 親自回答「一次性例外 (Recommended)」：Run 7 中以未 probe 的版本完成的 agy audit 接受為合格的 audit。條件：目前版本的 re-probe 通過（`binding-verification.md` 第 24 列，agy 1.5.24，事件 441）；受影響的每一次 audit 都有 session 層級證據（`init` 的 model、log 的 model 與 override 行、單一 conversation）與存取核對，沒有不符（保留的 61 份 log 已核對，事件 441）。一次性的例外，不改變 Bindings 的規則；在 Bindings 第 9 節留下紀錄。之後每次以 agy 派工前先比對 `agy --version` 與最後通過的版本，不同時先 probe（TI-AGY-VERSION） | 2026-12-05，Run 7 事件 442 |
| D-63 | `decision-20261205-oc1-judgement.md` Q-J1（W-LIVE-3：AB-9 的重跑；RB-4、RB-7；D-19 不適用：支出與私有資料的明確路徑） | acceptor 親自回答「授權 W-LIVE-3 (Recommended)」：(a) 最多 3 個合成示範情境、(b) 最多 1 次 Streamlit 規劃；不修改程式；支出只用 W-LIVE-2 子額度的剩餘 US$0.555834（不增加金額；計入方法同 `derivation-w-live-2.md` §8）；產品依 D-43 讀金鑰；產品再次讀取 `data/private/profile/`，路徑與處理同 D-57（Agent 不列出、不開啟；PlanResult、畫面與輸出留在 repo 外；git 只收計數、狀態、出處的 `doc_id` 與公開網址、金額與雜湊；不寫入由配速導出的值）。氣象署的新請求由 W-LIVE-3 的 derivation 提出（D-55／D-59 的形式，D-19 適用） | 2026-12-05，Run 7 事件 442 |
| D-64 | `derivation-w-live-3.md` §16 Q-LIVE3-1（W-LIVE-3 的氣象署請求；網路範圍，形式同 D-55、D-59） | **D-19 委任**（主 session 依 §9 採建議選項；acceptor 可以推翻）：(A) 在 Phase B' 的當天 G（不晚於 12/11）以已審查的 `probe.py` 執行一次、3 個請求（南投縣鄉鎮預報 3 小時 `F-D0047-021`、1 週 `F-D0047-023`、日出日沒 `A-B0062-001` 日期 G+1）；授權碼只由程式從環境或 `.env` 讀、只放 header；只連 `opendata.cwa.gov.tw`；每個請求一次、不重試；原始回應放 repo 外 `../cwa-probe-raw/live3-<G>/`，只有不含授權碼與預報值的結構摘要 `probe-<G>-live3.json` 進 git；第 1 步之後、付費規劃開始之前中斷時，可以在之後的一天 G'（不晚於 12/11）再執行一次同樣的 3 個請求，先前的取得保留、不刪除；合計最多兩次、6 個請求 | 2026-12-05，Run 7 事件 443 |
| D-65 | `decision-20261205-ti-j-rb.md` 第 6 節 Q-RB-1（AB-9 的處理；D-19 不適用：子額度以外的新支出（RB-4）、RB-7 的明確路徑、以未完成的 Must 交付（RB-2）） | acceptor 親自回答「改提示並重跑 (Recommended)」，即 (A)：DA derive SPEC-KB v1.1，只在 `src/moto_copilot/planner/llm/explain_kb.py` 加一條「說明 UNKNOWN 規則時，與該規則相關的摘要要使用並引用」的規則（保留「沒有使用就不放」與不合格引用的 fail closed；不改知識庫、不改 E2 的凍結檔），單一 Ticket、agy audit（兼 SIA）、phase acceptance；之後授權 **W-LIVE-4**：在新的程式上以真實 API 執行 (a) 最多 3 個合成情境、(b) 最多 2 次 Streamlit 規劃，同時重新取得 AB-9、AB-1、AB-5 的實際執行證據；**新的子額度 US$2.00**（在 D-1 的 US$30 之內，整體計入最多 US$7.780174；程式上限依 D-2 為子額度的 80%，計入方法同 `derivation-w-live-2.md` §8）；產品依 D-43 讀金鑰；產品再次讀取 `data/private/profile/`，路徑與處理同 D-57（Agent 不列出、不開啟；PlanResult、畫面與輸出留在 repo 外；git 只收計數、狀態、出處的 `doc_id` 與公開網址、金額與雜湊；不寫入由配速導出的值）；氣象署請求由 W-LIVE-4 的 derivation 提出（D-19 適用）。12/12 結束前若沒有附出處的說明，或 AB-1、AB-5 的重新取得、pytest 或 audit 任一未成立，以新的 revert commit 把程式回復到 B3，並以 (B)（AB-9 未完成並揭露）交付；本答案同時授權這個條件式的 (B)；G-RB 之後的 audit 若推翻結果，同樣回復 | 2026-12-05，Run 7 事件 447 |
| D-66 | `derivation-w-live-4.md` §16 Q-LIVE4-1（W-LIVE-4 的氣象署請求；網路範圍，形式同 D-55、D-59、D-64） | **D-19 委任**（主 session 依 §9 採建議選項；acceptor 可以推翻）：(A) 在 Phase L4-B 的當天 G（不晚於 12/10）以已審查的 `probe.py` 執行一次、3 個請求（南投縣鄉鎮預報 3 小時 `F-D0047-021`、1 週 `F-D0047-023`、日出日沒 `A-B0062-001` 日期 G+1）；授權碼只由程式從環境或 `.env` 讀 `CWA_API_KEY`、只放 header；只連 `opendata.cwa.gov.tw`；每個請求一次、不重試；原始回應放 repo 外 `../cwa-probe-raw/live4-<G>/`，只有不含授權碼與預報值的結構摘要 `probe-<G>-live4.json` 進 git；第 1 步之後、付費規劃開始之前中斷時，可以在之後的一天 G'（不晚於 12/10）再執行一次同樣的 3 個請求，先前的取得保留為未使用、被取代的嘗試，不刪除；合計最多兩次、6 個請求 | 2026-12-05，Run 7 事件 454 |
| D-67 | `decision-20261205-oc1-judgement-2.md` Q-J2（OC-1 再判定之後的處理；RB-1、RB-2；D-19 不適用） | acceptor 親自回答「照 (A) 進行」，即 (A)：release gate 全部成立之後（事件 472，候選 `766979c`），**acceptor** push `oc1-run7-e2`、以該 commit 更新並合併 PR #71 進 `main`、關閉 Issues #77～#97，並於 12/16 之前親自繳交 Final Handover。push、合併、Issue 的關閉與繳交由 acceptor 執行（RB-1、RB-2）；Orchestrator 只提供指令與合併前的核對（`git diff --name-only 766979c <合併的 commit>` 只含 `docs/governance/records/`） | 2026-12-05，Run 7 事件 473 |
| D-68 | D-67 的執行者（RB-1） | acceptor 親自回答「請你代為執行」：push `oc1-run7-e2`、以 `--merge` 合併 PR #71 進 `main`、關閉 Issues #77～#97，由 Orchestrator 代為執行；Final Handover 的繳交（RB-2）仍由 acceptor 親自進行；#37～#70、#72～#76 不在範圍內 | 2026-12-05，Run 7 事件 474 |
| D-69 | 事件 475 的觀察：GitHub 自動關閉的 Issues #72～#76（RB-1） | acceptor 親自回答「維持關閉」：#72～#76（SPEC-DOC DOC-5～DOC-9，本紀錄 §8.1 已結案）維持 GitHub 上的 closed 狀態，不重新開啟 | 2026-12-05，Run 7 事件 476 |
| D-70 | `docs/cr/CR-02-mvp-plus.md` 第 10 節 D13（CR-02 MVP+ 的版面；`7770973`） | acceptor 親自回答「Wide MVP+」：MVP+ 採 Wide（標題列＋Mission Input／Trip Result 兩區，該文件第 2、4.7 節）；Centered MVP+ 是 rollback 的落點。**本答案不是 Production Implementation 的批准**：B4 Freeze 仍然有效，實作的開始另行由 acceptor 決定 | 2026-12-12，W-MVP-PLUS worklog 第 9 節（acceptor 親自回答） |
| D-71 | 同上 D14（Wide 時 TX-APP-IDLE、TX-APP-NO-PLAN 的文字） | 先由主 session 依 D-19 委任採建議；同日 acceptor 在「CR-02 MVP+ — Final Approval」親自確認：「接受 TX-APP-IDLE、TX-APP-NO-PLAN 的方向中立文字，以及對應的 Spec Delta 和測試調整」 | 2026-12-12，W-MVP-PLUS worklog 第 9、10 節（acceptor 親自確認） |
| D-72 | 同上 D15（MVP+ 的 rollback 時間界線） | 先由主 session 依 D-19 委任採建議；同日 acceptor 親自確認：「接受 2026-12-20 為最終合併期限。若當日未完成 R1、Release Gate PASS 與 Project Owner 合併，維持 B4 作為交件版本」 | 2026-12-12，W-MVP-PLUS worklog 第 10 節（acceptor 親自確認） |
| D-73 | 「CR-02 MVP+ — Final Approval」（Review Result：ACCEPTED） | acceptor 親自指示：接受 CR-02 MVP+ 第二版、D4–D15 與 AC-1～AC-13；**正式結束 Design Exploration，批准依既有 Governance Workflow 進入 Production Implementation**。由 Design Authority 判定 lane（傾向 Lightweight）、建立 B4 Freeze 的限定例外紀錄、更新 SPEC-APP 與 UI_CR01_DELTA、依 CR §7 執行；維持 A、B、C 三個 commit；Centered 只作中間驗收基線與 rollback 落點；PR 的合併方式必須保留 commit C 可獨立撤回（不 squash），遵守 RB-1；不改 Backend、Agent、Validation Logic、Data Model、`src/` 與實驗結果；完成 self-verification、Independent Review 與 Release Gate 後提供證據，push、PR、merge 由 acceptor 決定 | 2026-12-12，W-MVP-PLUS worklog 第 10 節（acceptor 親自指示） |
| D-74 | 「CR-02 MVP+ Wide — Project Owner Acceptance」（Review Result：ACCEPTED for Push and PR；RB-1） | acceptor 親自指示：看過截圖、Layout Measurement、Operation Verification 與 Narrow Screen Smoke Test 後接受 AC-12；AC-9 的實際投影仍是交件前驗收；先確認並記錄 Reviewed `ac9eaed`、Gate `785ad9d` 與 Branch HEAD 之間的差異，差異只有紀錄時不重跑完整 pytest；批准 push `cr02-mvp-plus-impl` 並建立 PR；合併只用 merge commit（不 squash、不 rebase、不直接 push `main`）；`stash@{0}`、`stash@{1}` 交件後再清理；agy probe 與 `CLAUDE_ENV_FILE` hook 問題另外記錄、不納入 CR-02；合併後啟動 TI-MVP-HANDOVER；不再修改 Art Direction 或 Layout | 2026-12-13，W-MVP-IMPL worklog 第 21 節（PR #102） |
| D-75 | G-8 的執行者（RB-1） | acceptor 親自指示「幫我merge push」：由主 session 以 `gh pr merge 102 --merge --match-head-commit 9a8bf29…` 代為合併 PR #102（merge commit `85a5c5a`，2026-12-13），本機 `main` fast-forward 到該 commit；遠端 branch 不刪除 | 2026-12-13，W-MVP-IMPL worklog 第 22 節 |
| D-76 | 「Project Owner Decision — TI-MVP-HANDOVER」 | acceptor 親自指示：CR-02 MVP+ Wide 完成 G-8、正式結案，新的產品基線為 `85a5c5a`；批准啟動 TI-MVP-HANDOVER。Phase 1：依既有慣例補 PR #102 的 Merge Record、G-8 與新基線紀錄；遠端 branch 與兩個 stash 保留，未追蹤檔案不加入 git。Phase 2：盤點 `DESIGN.md`、`README.md`、UI Guide、PPT、Demo Script、Demo Video 與其他課程要求的交付資料和新基線的差異，建立 Handover Checklist（Artifact／File、Current State、Required Change、Source of Truth、Acceptance Evidence）。Phase 3：依既有 Governance Workflow 執行，交付物須與 `85a5c5a` 的產品實作、已驗證的實驗結果與現行 Spec 一致；確認 Architecture Consistency、UI and Screenshot Consistency、Feature and Capability Claims、Experiment Data Consistency、Demo Reproducibility、Course Deliverable Coverage；PPT 與 Demo Script 不只換截圖，也要檢查能否傳達研究動機、系統架構、AIoT 技術、Agent 決策流程、實驗結果與研究限制。Scope：不再開發產品功能、Art Direction 或 Layout；不修改 Backend、Agent、Validation Logic、Data Model、`src/`、`app/`、`tests/` 或實驗結果；交件阻斷問題另提變更申請；AC-9 實際投影不得以模擬證據宣告完成。依 Bindings 完成獨立審查，最後提供 Handover Evidence 與 PR，由 acceptor 決定合併 | 2026-12-13（acceptor 親自指示） |
| D-77 | `derivation-mvp-handover.md` 第 6、10 節 Q-1（Demo Video 的處理） | **D-19 委任**（主 session 依 §9 採建議選項；acceptor 可以推翻）：**(A) 不重拍、不重新上傳**。在 `docs/final/video/README.md`、README 的影片列與 `DESIGN.md` §9.5 的影片列加註：影片是 2026-12-06 在 B4（`058b19e`）上製作，示範畫面是 B4 的介面；MVP+（`85a5c5a`）只改了呈現層，Backend、Agent、Validation、Data Model 與實驗結果沒有變；目前的介面見 UI 操作說明與現場示範。影片的來源檔不改。不涉及支出、上傳或繳交 | 2026-12-13，W-MVP-HANDOVER（D-19 代答） |
| D-78 | 同上 Q-1；推翻 D-77（PR #103 合併之後，主 session 回報產物重建的盤點與 TI-HO-2 時提出 (A) 與 (B)） | acceptor 親自回答「重拍影片」，即 **(B) 重拍，由 acceptor 上傳**。依 `derivation-mvp-handover.md` 第 9 節，第 6 節 (B) 的範圍自動生效，不需要新的 DA 裁決：`docs/final/video/` 的 `narration.md`、`final-video.srt`、`demo-frames/`、`capture/`、`build_video.py`、`README.md` 可以修改；旁白送 Microsoft 線上朗讀服務（不含私有資料）；MP4 不進 git。分兩段：V1 重拍並經 R1；acceptor 審看 MP4、親自上傳 YouTube 並決定舊影片是否下架（RB-2）；V2 把新網址更新到 README、`DESIGN.md` §9.5、DIC3、資訊圖表與影片 README，並在 HG-1 之前納入 audit（R2）。D-77 為 (A) 加的註明在 V2 一併改寫。push、PR、合併仍由 acceptor 決定（RB-1） | 2026-12-13，W-MVP-HANDOVER 第二輪（acceptor 親自回答） |
| D-79 | 影片重拍這一輪的 HG-8（RB-1） | acceptor 親自指示「push 並開 PR」與「幫我合併」：由主 session push `video-reshoot`、開 PR #104，並以 `gh pr merge 104 --merge --match-head-commit 6ad961e…` 代為合併（merge commit `c030391`，2026-12-13）；本機 `main` fast-forward 到該 commit；遠端 branch 不刪除。舊影片是否下架不在本指示內，仍由 acceptor 決定 | 2026-12-13，W-MVP-HANDOVER worklog 第 20 節 |
| D-80 | 正式入口給 acceptor 手動檢視（RB-4、RB-7） | 主 session 說明私有資料、支出與 Snapshot Mode 的條件後，acceptor 指示「開啟正式版本的」：以 W-LIVE-4 的設定檔 `config-live4-b-20261205.json`（repo 外，SHA-256 與 W-LIVE-4 紀錄相同，`planner.cap_usd` 0.80）在 `localhost:8772` 啟動 `app/main.py`。支出上限即設定檔的 US$0.80，由程式的上限擋下；按「規劃」與其他操作都由 acceptor 親自進行。主 session 不讀取頁面、擷圖或伺服器 log，以免私人位置進入對外送出的內容。Snapshot Mode 由 acceptor 在每次按「規劃」前開啟；沒有授權 live 模式的路線請求。這是 acceptor 的檢視，不是 work item，也不是實驗或 evidence | 2026-12-13，W-MVP-HANDOVER worklog 第 23 節 |
| D-81 | W-DEMO-WALKTHROUGH 的契約細節（D-19） | acceptor 指示「產一份操作 demo 流程的簡報加逐字稿」，並說明週三（2026-12-16）報告。派工者依 D-19 定下細節：Lightweight；只示範 `app/demo.py`；內容以 `live-demo-script.md` 為準；只用 `docs/final/ui-guide/img/` 既有的擷圖；交付 `docs/final/demo-walkthrough/` 下的 pptx、逐字稿 md 與產生腳本；外觀沿用期末簡報；主流程約 2 分 30 秒；預設不做 independent audit | 2026-12-13，`docs/governance/records/worklog/20261213-demo-walkthrough.md` 第 1 節 |
| D-82 | W-DEMO-WALKTHROUGH 步驟 3 台詞的更正（D-19） | Executor 回報：步驟 3 的台詞「一樣的路線」與事實不符。「重新規劃兩次之後仍然不可行」的行程描述從示範車站出發，「可行的計畫」從示範出發點出發（`docs/final/ui-guide/index.html` 的 S-01、S-06）。派工者依 D-19 取更正的選項：把 `live-demo-script.md` 第 3 節步驟 3 的台詞改為說明起點不同、出發油量 21%，簡報與逐字稿重新產生。契約的可修改範圍因此加上 `live-demo-script.md` 第 3 節步驟 3 的那一格 | 2026-12-13，W-DEMO-WALKTHROUGH worklog 第 6 節 |
| D-83 | W-SHORT-SCRIPT 的契約細節（D-19） | acceptor 指示原文：「做精簡版講稿」（2026-12-13，回應主 session「講稿約 5,100 字、約 19 分鐘，超過 10 分鐘報告」的提問）。派工者依 D-19 取建議的選項：(1) 新增 `docs/final/final-slides-script-short.md`，手寫的 Markdown，不改 `final-slides.pptx`、`final-slides-script.md` 與 `build_final_slides.py`；(2) 27 頁逐頁寫目標秒數與要念的重點句，第 18 頁之後標示示範 2 分 30 秒；(3) 投影片部分合計不超過 7 分 30 秒，以每秒 4.5 字估算約 2,000 字以內；(4) 標出時間不夠時可以快速帶過或略過的頁，並寫出可省下的秒數；(5) 內容只取自完整講稿與投影片上的文字，數字與限定語不改，遵守 CLAUDE.md 的用語規則；(6) `live-demo-script.md` 第 1 節「現場需要自己濃縮」那一行改為指向精簡版 | 2026-12-13，W-SHORT-SCRIPT worklog 第 1 節 |
| D-84 | 示範流程簡報與精簡版講稿這一輪的 HG-8（RB-1） | acceptor 親自指示「push 並開 PR」兩次與「依序合併兩個」：由主 session push `demo-walkthrough` 與 `final-slides-short-script`，開 PR #105 與 PR #106，並依序以 `gh pr merge --merge --match-head-commit` 代為合併（#105 → merge commit `ae99f1d`，#106 → merge commit `ea31c8d`，2026-12-13）；本機 `main` fast-forward 到 `ea31c8d`；遠端 branch 不刪除 | 2026-12-13，W-MVP-HANDOVER worklog 第 24 節 |
| D-85 | 紀錄分支 `record-pr105-106-merge` 的 HG-8（RB-1） | acceptor 親自指示「push 並開 PR」與「Merge it」：由主 session push `record-pr105-106-merge`、開 PR #107，並以 `gh pr merge 107 --merge --match-head-commit bfaa47f` 代為合併（merge commit `cb039f3`，2026-12-13T16:58:32Z）；本機 `main` fast-forward 到 `cb039f3`。只改紀錄，程式碼與 `85a5c5a` 相同；遠端 branch 不刪除 | 2026-12-14，W-MVP-HANDOVER worklog 第 25 節 |
| D-86 | W-SYSTEM-FLOW 的契約細節（D-19） | acceptor 問「簡報是不是應該要有一張 SYSTEM FLOW，說明入口、LLM AGENT（MODEL），然後判斷執行輸出？」；主 session 回報第 10 頁 Flowchart 已有判斷與執行，缺入口、模型名稱與最後的輸出，並提出兩個做法；acceptor 選「Revise slide 10」（2026-12-14）。派工者依 D-19 取建議的細節：(1) 只改第 10 頁，總頁數仍是 27；(2) 加上 Streamlit 的兩個入口，並寫明示範入口 `app/demo.py` 用腳本化的 Planner 回覆、不呼叫模型；(3) LLM 的步驟標出 Planner 的模型 `claude-sonnet-5-5`（正式入口），不經 LLM 的步驟照舊標示；(4) 流程終點接到 Trip Result 區的兩個分頁；(5) 原有的判斷、REPLAN 上限與例外出口全部保留；(6) 備忘稿、完整講稿與精簡版講稿的第 10 頁一起更新，精簡版合計仍不超過 450 秒；(7) 不重製影片 | 2026-12-14，W-SYSTEM-FLOW worklog 第 1 節 |
| D-87 | W-SYSTEM-FLOW 的 HG-8（RB-1） | acceptor 親自指示「Push and open PR」與「Merge it」：由主 session push `final-slides-system-flow`、開 PR #108，並以 `gh pr merge 108 --merge --match-head-commit 9e7620e` 代為合併（merge commit `9043325`，2026-12-14T01:31:07Z）；本機 `main` fast-forward 到 `9043325`。程式碼與 `85a5c5a` 相同；遠端 branch 不刪除 | 2026-12-14，W-MVP-HANDOVER worklog 第 26 節 |
| D-88 | W-FR4-WORDING 的契約細節（D-19） | acceptor 問第 6 頁 FR4「依抵達時間查氣象署預報與民用暮光終」是什麼，主 session 說明後 acceptor 表示「這個中文感覺很奇怪」；主 session 提出改寫，acceptor 回答「好，改」（2026-12-14）。派工者依 D-19 取建議的細節：(1) 第 6 頁 FR4 的表格欄改為「依各段抵達時間，查降雨機率與天黑時間（民用暮光終）」；(2) 第 6 頁備忘稿與完整講稿 §6 的「查氣象署預報與民用暮光終」改為「查各段抵達時段的降雨機率，以及當天的天黑時間」；(3) DIC3 資訊圖表第 5 區的 FR4 改為同義的短句，只重新產生資訊圖表，DIC3 報告不動；(4) `DESIGN.md`、精簡版講稿、影片與其他頁不改 | 2026-12-14，W-FR4-WORDING worklog 第 1 節 |
| D-89 | W-CLOSING-SLIDE 的契約細節（D-19） | acceptor 原文：「我們如果把最後一頁拿掉呢？ 感覺沒有必要。就做結束說明就好了。」（2026-12-14）。派工者依 D-19 取建議的做法：拿掉第 27 頁「Demo 與執行方式」的內容（指令區塊與其註），在同一位置改成一張簡單的結束頁（謝謝、歡迎提問、repo 與 README／DESIGN.md 的指引），總頁數維持 27，README、DIC3、影片說明等寫著「27 頁」的地方因此不用改；第 27 頁的備忘稿、完整講稿 §27 與精簡版講稿第 27 頁改成結束說明，精簡版合計仍不超過 450 秒。不採「整頁刪除成 26 頁」：會連帶改 README、DIC3 報告與資訊圖表、`live-demo-script.md` 的頁數。acceptor 可以推翻 | 2026-12-14，W-CLOSING-SLIDE worklog 第 1 節 |
| D-90 | W-SLIDES-QA 的契約細節（D-19） | acceptor 原文：「對於每個頁面會被問到的問題，每頁簡報列出5個問題 和回應。我們要確保報告的時候不會有人白目亂問。」（2026-12-14）。派工者依 D-19 取建議的做法：新增問答準備文件，27 頁每頁 5 題（共 135 題），每題附 30 秒內講得完的建議回答與依據（檔案與章節或頁碼）；回答只用 repo 內已有的事實，不新增數字，遵守 `CLAUDE.md` 的用語規則，找不到依據的寫「待確認」；開頭加一節通用的應對原則。分兩個 Executor 平行撰寫：第 1–13 頁、第 14–27 頁，各一個檔；不改投影片與講稿。準備問答不能保證沒有人提問，只能讓回答有依據 | 2026-12-14，W-SLIDES-QA worklog 第 1 節 |
| D-91 | PR #109 的 HG-8（RB-1） | acceptor 親自指示「Push and open PR」與「Merge it」：由主 session push `final-slides-fr4-wording`、開 PR #109，並以 `gh pr merge 109 --merge --match-head-commit 482a13f` 代為合併（merge commit `95bb101`，2026-12-14T03:27:28Z）；本機 `main` fast-forward 到 `95bb101`，tree 等於 PR head；程式碼與 `85a5c5a` 相同；遠端 branch 不刪除 | 2026-12-15，W-CWA-REFRESH worklog 第 1 節 |
| D-92 | 以真實資料演練正式入口（RB-4、RB-7） | acceptor 原文：「但是我們要用實際檔案 , 並且 agent 有實際跑」；對支出的回答：「不用管預算 每月都有200 $usd 夠我們demo的」（2026-12-15）。主 session 依 D-80 的同一設定檔 `config-live4-b-20261205.json`（`cap_usd` 0.80）在 `localhost:8772` 重新啟動 `app/main.py`，只做健康檢查；頁面由 acceptor 親自操作，主 session 不讀取頁面、擷圖或伺服器 log。acceptor 自己關閉 Snapshot Mode 規劃過一次，路線請求因此以 live 送往公開的路線服務（埔里酒廠、武嶺，公開地標）；這是 acceptor 親自的操作。這是 acceptor 的演練，不是 work item、實驗或 evidence | 2026-12-15，W-CWA-REFRESH worklog 第 1 節 |
| D-93 | W-CWA-REFRESH：重新取得氣象署預報與暮光終（RB-3、RB-7、D-19） | acceptor 原文：「要，重新抓氣象署資料, 然後有時間的話 現在改明天要報告。我們每次都要重抓 如果snapshot 不勾的話」（2026-12-15 23:25）。(1) 依 D-19 取建議的做法：照 W-LIVE-4 Phase L4-B 第 1～3 步（`derivation-w-live-4.md` §9.3）的同一方式，G = 20261215，以已審查的 `experiments/cwa_probe/probe.py` 送 3 個請求各一次（南投縣鄉鎮預報 3 小時 `F-D0047-021`、1 週 `F-D0047-023`、日出日沒 `A-B0062-001` 日期 2026-12-16），離線解析成新的預報快照與暮光終表，寫新設定檔 `config-live5-b-20261215.json`（`cap_usd` 5.00，依 D-92 的支出指示），不呼叫 Anthropic；只寫檔名含 `live5` 的新檔；存取等級沿用 §8.3。(2) 「Snapshot Mode 不勾就每次重新抓氣象署資料」是產品的新功能（正式入口在規劃時讀取憑證並即時呼叫氣象署，H-1、H-3），需要契約、實作、測試與 independent audit；報告前一晚（23:25）來不及安全完成，依 D-19 **不在 12/16 報告前修改產品**，列為報告後的候選工作。acceptor 可以推翻 | 2026-12-15，W-CWA-REFRESH worklog 第 1 節 |
| D-94 | W-CWA-REFRESH-2：報告當天早上再取得一次氣象署資料（RB-3、D-19） | acceptor 原文：「明天早上再抓一次氣象署資料」（2026-12-15）。派工者依 D-19 取建議的細節：(1) 2026-12-16 早上約 07:30，由本 session 的排程喚醒主 session，再派一個 `gov-executor`，照 W-CWA-REFRESH（D-93）的同一方式，G = 20261216，`live6` 檔名，3 個請求各一次（`F-D0047-021` 3 小時、`F-D0047-023` 1 週、`A-B0062-001` 日期 2026-12-16）；(2) 涵蓋核對改為 2026-12-16 09:00～21:00（早上取得時 06:00 以前的時段可能已不在預報中）與南投縣 2026-12-16 的暮光終；(3) 新設定檔 `config-live6-b-20261216.json`，`cap_usd` 5.00；(4) 核對通過後，主 session 以新設定檔重新啟動 `localhost:8772`；任何核對失敗就保留 live5 的設定與伺服器不動。排程只在電腦醒著、Claude 桌面應用程式開著時才會執行 | 2026-12-15，W-CWA-REFRESH worklog 第 10 節 |
| D-95 | W-DEFAULT-TEXT：正式入口的行程描述預設值（D-19） | acceptor 原文：「把預設的行程描述寫進去textbox 裡面,」（2026-12-15）。派工者依 D-19 取建議的做法：Lightweight；`app/main.py` 新增選用的命令列參數 `--default-text`，有給時，頁面第一次載入、`行程描述` 欄還沒有值的情況下填入該文字；沒給時行為不變。設定檔的鍵集合（SPEC-CONF，封閉）不改，`app/demo.py` 與 `src/` 不改；加測試、跑完整 pytest。啟動時給 `--default-text "從埔里酒廠出發，騎到武嶺，再原路回到埔里酒廠。"`（W-LIVE-4 S-E1 的文字）。其他欄位（日期、時間、油量、行程型態、Snapshot Mode）不預填。acceptor 可以推翻 | 2026-12-16，W-DEFAULT-TEXT worklog 第 1 節 |
| D-96 | W-DEFAULT-FIELDS：正式入口其他欄位的預設值（D-19） | acceptor 原文：「其他欄位也預填」（2026-12-16）。派工者依 D-19 取建議的做法：沿用 D-95 的方式，`app/main.py` 再加選用參數 `--default-date`（YYYY-MM-DD）、`--default-earliest`、`--default-deadline`（HH:MM）、`--default-fuel`（數字）、`--default-trip-type`（`來回`／`單向`，等於頁面的選項文字）、`--default-snapshot`（`on`／`off`）；每個都只在頁面第一次載入、該欄位還沒有值時填入，格式不對的參數忽略（該欄位保持空白），不讓頁面出錯；沒給參數時行為不變。目標路線 GPX 不預填。啟動時給 2026-12-16、08:00、17:00、100、來回、Snapshot Mode on（路線用快照，不把座標送到公開路線服務；acceptor 可在頁面上關掉）。設定檔鍵集合、`src/`、`app/demo.py` 不改；加測試，含頁面不出現 Streamlit 的 Session State 警告；跑完整 pytest。acceptor 可以推翻 | 2026-12-16，W-DEFAULT-FIELDS worklog 第 1 節 |
| D-97 | W-QA-LIVE：問答準備改為現場實跑的版本（D-19） | acceptor 原文：「改這 6 題」（2026-12-16，對主 session 列出的 6 題）。背景：D-92 起現場示範改用正式入口實際規劃，且示範移到簡報最後；問答準備（`docs/final/final-slides-qa-part-a.md`、`part-b.md`）的 Q2.5、Q10.1、Q16-4、Q18-1、Q18-2、Q18-3 仍以「現場只開示範入口」為前提。派工者依 D-19 取建議的做法：Lightweight；只改這 6 題的題目（前提已不成立的才改）、建議回答與依據，以及第 18 頁的節標題中「之後接現場示範」；其他題、講稿、`live-demo-script.md` 不改；不寫任何未量測的秒數或未發生的結果；用語規則照 CLAUDE.md。acceptor 可以推翻 | 2026-12-16，W-QA-LIVE worklog 第 1 節 |
| D-98 | W-NOTES-LIVE：簡報備忘稿配合簡報最後的實跑示範（D-19） | acceptor 原文：「幫我改簡報備忘稿第 2、18、27 頁 我關了」（2026-12-16）。派工者依 D-19 取建議的做法：Lightweight；只改 `docs/final/final-slides.pptx` 第 2、18、27 頁的備忘稿各一句（第 2 頁拿掉「與現場示範」並在結尾加「報告最後會用正式入口實際操作一次系統」；第 18 頁最後一句改為報告最後用正式入口操作；第 27 頁在「謝謝大家，歡迎提問」之前加「接下來實際操作一次系統」），`build_final_slides.py` 的同三句同步修改；投影片本文、其他頁、講稿 md 不改；直接修補 pptx 的備忘稿 XML，其他部分保持不變。acceptor 可以推翻 | 2026-12-16，W-NOTES-LIVE worklog 第 1 節 |
| D-99 | W-NOTES-FR8：第 6 頁備忘稿不念 FR8（D-19） | acceptor 原文：「我覺的沒要做的我們這邊就不提了？」與「只改備忘稿」（2026-12-16）。派工者依 D-19 取建議的做法：投影片第 6 頁的表格（含 FR8 Won't 列）不改；只改第 6 頁備忘稿：開頭「功能需求沿用 Proposal 的 FR1 到 FR8。FR1 到 FR7 是 Must：」改為「功能需求有七項，都是 Must：」，刪除「FR8 騎乘中的即時定位與語音提醒確定不做。」；`build_final_slides.py` 同步；做法同 D-98（直接修補 pptx 的備忘稿 XML，其他 part 不變）；講稿 md 與問答檔不改（問答 Q1.5 仍以 FR8 Won't 回答 IoT 的問題）。須在 acceptor 關閉 PowerPoint 之後進行。acceptor 可以推翻 | 2026-12-16，W-NOTES-FR8 worklog 第 1 節 |
| D-100 | W-SLIDES-VIS：報告前的簡報視覺改善（範圍限定） | acceptor 對一份外部的整體優化建議（ChatGPT 提出，貼在對話中）裁定（2026-12-16 09:30 前後；報告在晚上）：「今天的目標是改善報告品質，而不是全面重構簡報」。範圍：P0 第 10 頁 Flowchart 改為水平主流程＋回饋迴圈；P1 第 8 頁系統架構，能快速改成清楚的架構圖才做；P1 第 16 頁若有明確的技術描述不一致，依現有證據修正；P2 第 20、22 頁只調整實驗結果的視覺重點，不改數據與結論。限制（acceptor 原文）：「維持 27 頁」「不調整章節順序」「不大幅修改 Speaker Notes」「不改變既有技術事實與實驗結論」「不展開四種完整審查，僅確認修改頁面的正確性與可讀性」「如果 P1／P2 需要額外研究或大幅重構，直接保留原版」；完整的優化建議列為報告後的 backlog。派工者的細節：Lightweight，一個 execution unit；以 `docs/final/build_final_slides.py` 修改並重建（重建前先證明未修改的腳本能重現目前的 pptx）；以 PowerPoint 匯出修改頁的圖片核對可讀性 | 2026-12-16，W-SLIDES-VIS worklog 第 1 節 |
| D-101 | W-SLIDES-ETA：第 14 頁加入 ETA 時間軸示意 | acceptor 看過外部建議（ChatGPT）第 14 頁的時間軸示意與派工者的核對後裁定（2026-12-16）：「好，第 14 頁也改」。擴充 D-100 的範圍到第 14 頁；D-100 的其他限制照舊（27 頁、順序不變、不大幅改備忘稿、不改技術事實與結論）。內容（派工者提出、acceptor 接受）：保留現有公式與「ETA_safe 不是 P90」說明框；以概念示例的時間軸取代右側「短停留／長停留」兩個說明框，兩者的內容濃縮成一行保留；示例：08:00 出發、騎乘 180 分、休息 30 分 → ETA_typ 11:30；餘裕 0.20 × 180 = 36 分 → ETA_safe 12:06；休息不乘餘裕（DESIGN.md §5 `eta_safe` 的定義）；標示「概念示例，非實驗數據」與「預設餘裕 0.20」（DESIGN.md `margin_basis` = default 時的值）；備忘稿不改。Lightweight，一個 execution unit | 2026-12-16，W-SLIDES-ETA worklog 第 1 節 |
| D-102 | W-SLIDES-FINAL：報告前的最後一輪局部優化 | acceptor 貼上的要求（2026-12-16，「Final PPT — Final Refinement」）：以最新版為 baseline，上一輪 P8、P10、P14、P16、P20、P22 的方向已接受；本輪依序做 (1) P18 產品介面：放大真實截圖、減少文字、以編號標註 Mission Input、Departure Clock、Daylight Window，可一併呈現 Validation Matrix 的真實截圖，保留示範入口／合成資料／腳本化 Planner 的標示，維持單頁；(2) P27 結語：左右雙欄直接回答 RQ1、RQ2，底部 Engineering Contribution 與「LLM proposes. Tools compute. Validator decides.」，保留 GitHub、README、DESIGN.md 與 Q&A，同步調整備忘稿；(3) P10 微調：啟動指令與模型名稱移到備忘稿、縮減 Trip Result 分頁細項，保留全部控制流程、例外出口、REPLAN 上限、Rule 5 輸出限制、兩個入口的差異與 D-61，無法在不影響正確性下簡化就保留；(4) P24（選做）九項限制依 Data／Model／System／Evaluation 四類重排，不刪任何實質限制；(5) 一致性檢查：P7「五個獨立 LLM Agent」是否符合原 Proposal、P14 短停留與長停留在 180 秒的邊界是否重疊，需要大量查證就記為後續事項。限制（acceptor 原文）：「維持 27 頁與既有章節順序」「不改變實驗數據、研究結論、Spec 或已接受的 Design Decisions」「不新增未經驗證的技術主張」「不大幅修改既有講稿」「不進行全面重構、不開啟 Formal Governance Lane、不重新執行實驗」「直接完成 PPT 修改」。派工者的細節：Lightweight，一個 execution unit；要求中與證據不一致的用字（例如「山路代理」、以箭頭表示的方法比較、「表現較佳」）由 Executor 依 DESIGN.md 與 E1 Lite／E2 結果檔改為有出處的寫法並記錄；P18 只用 `docs/final/ui-guide/img/` 的示範入口截圖（合成資料），不用 acceptor 的 `docs/final/image.png` 或任何正式入口的畫面 | 2026-12-16，W-SLIDES-FINAL worklog 第 1 節 |
| D-103 | W-NOTES-7-14：第 7、14 頁備忘稿與投影片用字一致 | acceptor 裁定（2026-12-16）：「改備忘稿」。依 W-SLIDES-FINAL 的查證（原 Proposal 的驗證 Agent 不靠語言模型；`segments.py` 以 `duration_s < 180` 判定短停留），只改兩句：第 7 頁「五個獨立的 LLM Agent 收斂為」→「Proposal 的五個 Agent 功能分工架構收斂為」；第 14 頁「短停留是 3 秒到 180 秒的停等」→「短停留是 3 秒以上、未滿 180 秒的停等」。投影片與其他頁不動；DESIGN.md 第 134 行的同一用詞不在本項，留到 12/26 前處理。Lightweight，一個 execution unit | 2026-12-16，W-NOTES-7-14 worklog 第 1 節 |
| D-104 | W-QA-MERGED：問答準備整合版 | acceptor 指示（2026-12-16）：「然後Q/A 建立成一份新的整合版本。 我先看過之後再做成html」。派工者的細節（D-19 取建議做法）：新增 `docs/final/final-slides-qa.md`，合併 `final-slides-qa-part-a.md`（第 1–13 頁）與 `final-slides-qa-part-b.md`（第 14–27 頁）的全部題目，統一格式；依今天已接受的投影片與備忘稿修改（D-97–D-103）更新受影響的題目與依據（例如第 7 頁用詞、第 10 頁入口標示、第 14 頁時間軸與 180 秒邊界、第 16 頁 LLM 實際執行位置、第 18 頁截圖、第 20、22 頁焦點、第 24 頁四類、第 27 頁 RQ 結語），不新增 repo 內沒有依據的事實；檔首加一節「現場最可能被問」的速查。原 Part A／B 兩檔不刪不改（作為來源保留）。HTML 版不在本項，待 acceptor 看過整合版後另行指示。Lightweight，一個 execution unit | 2026-12-16，W-QA-MERGED worklog 第 1 節 |
| D-105 | W-SLIDES-MODEL：投影片寫出使用的 LLM 模型 | acceptor 指示（2026-12-16）：「然後架構圖和簡報，我忘了說，應該要把我們用的llm model 寫上去」。依據：`DESIGN.md` 第 1164、1437 行（PD-5 已選定 `claude-sonnet-5-5`，E2 第一階段凍結的 `MODEL` 也是它）、`src/moto_copilot/planner/llm/budget.py` 第 68 行。派工者的細節（D-19 取建議做法）：第 8 頁架構圖的 Planner 方塊、第 9 頁的 Planner 區、第 10 頁正式入口方塊寫出 `claude-sonnet-5-5`（Anthropic API）；第 10 頁只放回模型名稱，啟動指令仍留在備忘稿（D-102 的其餘部分不變，本項以 acceptor 最新指示為準）；第 21 頁（E2 設計）若尚未寫出模型，依 DESIGN.md 第 1437 行與 E2 紀錄加註 A1–A3 使用同一模型；示範入口仍標示不呼叫模型。備忘稿不改。DESIGN.md 的架構圖不在本項 | 2026-12-16，W-SLIDES-MODEL worklog 第 1 節 |

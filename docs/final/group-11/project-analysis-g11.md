# 重機旅遊規劃顧問（Moto Touring Copilot）專案解析（期末版）

第 11 組｜依《期末專題提案作業規範》與《A2Z outline example（2020 A–Z SOP）》解析期末的 DESIGN.md、程式與實驗結果。內容以程式基線 MVP+（`85a5c5a`，2026-12-13）與 DESIGN.md 為準；MVP+ 只改了介面的呈現層，`src/` 與之前的 B4（`058b19e`）相同，實驗結果不變；交付的現況更新到 2026-12-18。線上示範（示範入口，模擬）：https://moto-touring-copilot.streamlit.app/ 。Proposal 階段的設計與現況不同之處，在文中直接標出。

## 一、從《期末專題提案作業規範》解析

規範的核心是「AI Agent + Domain Knowledge + Data Analytics + Real-World Application」。Final Handover 的標準是：原開發者不在時，下一位開發者能透過 GitHub、README.md 與 DESIGN.md 理解、執行、驗證並繼續開發。

- **結構鏈結（Problem → Requirements → … → Results）。** DESIGN.md 依序有 Problem、Requirements、Architecture、Components、Data、AI / Analytics、Domain Knowledge、Algorithm、Implementation Mapping、How to Run、Results、Limitations、Change Log 共 13 節，對應規範要求的完整故事。
- **①–⑧ 模組的落實（現況）。**
  - ① 使用者與情境：在台灣騎重機做一日旅遊的騎士。
  - ② 問題輸入：頁面左側 Mission Input 中 Trip Planner 的行程描述，加上日期、最早出發、期限、出發油量欄位；歷史 GPX 在 Profile 區塊上傳。
  - ③ Planner & Reasoning：**單一 Planner LLM**（`claude-sonnet-5-5`）負責 UNDERSTAND、REPLAN、EXPLAIN 三個步驟，缺條件時追問一次；**獨立的 Validator** 是不含 LLM 的 Python 程式，決定計畫狀態。Proposal 的五個 Agent 已依 Scope Reduction 改為這個設計。
  - ④ 資料取得：騎士的 GPX、路線快照（公開 Valhalla、OpenStreetMap 圖資）、氣象署鄉鎮預報與日出日沒、中油加油站快照、路況情境檔。
  - ⑤ Analytics Engine：路線、配速與 ETA、天氣、日照、油量、路況，全部是確定性的 Python 工具。
  - ⑥ Domain Knowledge：知識庫 KB-v1（10 筆氣象署與政府開放資料的公開說明），以關鍵字完全比對檢索；公路與地標詞彙表 VOCAB-v1（8 條公路、11 個地標，其中 6 個地標有路線錨點）。
  - ⑦ 決策與建議：計畫狀態（FEASIBLE／CONDITIONAL／INFEASIBLE）、出發時間、典型與保守抵達時間、UNKNOWN 項目。
  - ⑧ 輸出與互動：Streamlit 寬版頁面右側的 Trip Result 區，有 Trip Result 與 Validation & Replanning 兩個分頁，逐條規則的狀態與資料來源各自成一個區塊。Presentation Module（`app/mtc_app/visual.py`）把同一份結果畫成 Departure Clock、Daylight Window、Mission Validation 與 Validation Matrix；它只呈現 Validator 已經算出的結果，不計算或改變任何判定（`app/` 中只有它呼叫 `st.html`，SPEC-APP v1.1 的 PG-2 受限例外）。
- **三種技術表示。** System Architecture（DESIGN.md §3）、Flowchart（§3.1，含追問、重新規劃與例外出口）、行號 Pseudocode（§8 的 Algorithm 1，01–26 行）都已提供，並在 Final PPT 與論文初稿中重畫。
- **Final Handover 必繳項目的現況。**
  - GitHub：原始碼、合成的測試資料、執行與測試方式；測試只用合成資料，不連網。MVP+（`85a5c5a`）是 17,538 passed（實作的 gate 與合併後的本機 checkout，不是全新 checkout），之後只加上正式入口的表單預填參數，`3614645` 是 17,558 passed（同樣不是全新 checkout）；B4（`058b19e`）在全新 checkout 照 How to Run 執行是 17,382 passed。
  - README.md：專題介紹、安裝、執行、Demo（公開的 demo site 與本機的示範入口，都不需要金鑰）。
  - DESIGN.md：規範列的項目都有，Results 與 Limitations 已依正式實驗寫入。
  - Experiments：E1 Lite 與 E2 各正式執行一次，有資料集、指標、結果與比較。
  - Conclusion：Contributions、Limitations、Future Work（DESIGN.md §12）。
  - Final PPT 的繳交版是 21 頁（封面加 20 頁內容，其中 3 頁說明 SDD 的開發方式），另有 27 頁的完整版與 2026-12-16 現場報告使用的 19 頁版；會議論文初稿已填入三位作者，並在 2026-12-18 於 Overleaf 編譯為 6 頁的 PDF（`docs/final/paper/moto-touring-copilot-paper.pdf`，0 個錯誤、0 個警告）；對話開發 log 的去識別化匯出已完成。
  - Demo site 已在 2026-12-18 部署於 Streamlit Community Cloud（https://moto-touring-copilot.streamlit.app/ ，免登入），只放示範入口：合成資料與腳本化的 Planner，不呼叫模型，全頁標「模擬」，不是實際執行，也不是實驗結果。訪客輸入的文字會送到雲端主機處理。
  - Final Video 已上傳 YouTube（https://youtu.be/F8GDL20GJps，10 分 38 秒，簡報加示範畫面，AI 旁白；2026-12-13 在 MVP+ 上重拍，2026-12-21 更新組別為第 11 組，示範畫面是 MVP+ 的介面，來自標示「模擬」、只用合成資料的示範入口）。
  - 現場報告已在 2026-12-16 完成。仍待確認的：論文中一位作者英文姓名的拼法、MVP+ 畫面在實際投影機上的可讀性（AC-9；報告之後沒有留下紀錄）。
- **能力等級（Level）。** L2（知識庫、多步推理、驗證與重新規劃）是承諾的範圍；其中「由 Planner 規劃工具呼叫」（Algorithm 1 第 08 行）依專題負責人 2026-12-05 的決定（D-61）提前放掉，沒有實作，工具由主程式以固定順序呼叫。L3（騎乘中即時串流與語音）不做。
- **誠信規範。** 沒有執行的項目寫 NOT RUN 或 NOT VERIFIED；技術檢查與 Pilot 不寫成實驗結果；API 支出都標示為估計，不是帳單。

## 二、從《A2Z SOP》解析

### Abstract 的 A–F（以實際結果改寫）

- **A. Attention Getter**：2025 年台灣交通事故死亡 2,858 人，機車使用者占 60.9%；大型重機登記數 279,703 輛，五年增加 56.4%。
- **B. But**：導航的預估時間是群體平均；天氣、日照、加油站分散在不同平台；大型語言模型單獨規劃不可靠（TravelPlanner 最終通過率 0.6%、RETAIL 1.0%）。
- **C. Cure**：提出一個由語言模型理解與說明、由確定性工具計算、由獨立 Validator 判定的重機一日行程規劃 Agent。
- **D. Development**：個人 GPX 配速表（依曲率分 C1／C2／C3）、抵達時間 `ETA_typ` 與 `ETA_safe`、驗證規則 1–5、附出處的說明。
- **E. Experiments**：E1 Lite（16 趟留一趟，M1 對 B0）；E2（15 題，A1／A2／A3，獨立 Oracle 評分）。
- **F. Findings**：E1 Lite 的 H1 判定 supported（C2+C3 移動時間 MAPE 9.97% 對 14.56%，開發數字）；E2 判讀**不支持 H2**（A2 與 A3 的有效計畫產出率都是 8/8）。

### Proposed Scheme（PA–PM）

- **PA（Aim）**：回答「照我的騎法，幾點出發才能在天黑前回家？中途哪裡加油？哪一段可能下雨？」；定位是個人化的出發前決策輔助，不做事故預測。
- **PB（Based on）**：騎士自己的 21 趟 GPX（配速 16、保留 4、排除 1）、氣象署開放資料、中油加油站快照、OpenStreetMap 路網。
- **PC（Cure）**：數字一律由工具計算；計畫狀態由 LLM 以外的 Validator 判定；資料不足時回報 UNKNOWN，不補值。
- **PD（Design）**：從 Proposal 的多 Agent 改為「單一 Planner＋確定性工具＋獨立 Validator」（Scope Reduction，DESIGN.md §13）。
- **PE（Elements）**：Planner、路線工具、配速與 ETA 工具、天氣工具、日照工具、加油站與油量工具、路況事件工具、知識庫檢索、Validator。
- **PF（Formulation）**：`ETA_typ(k) = 出發時間 + RIDE(k) + BREAK(k)`；`ETA_safe(k) = ETA_typ(k) + margin_coeff × RIDE(k)`。`margin_coeff` 由配速行程的留一趟決定（本次 0.20）。`ETA_safe` 是加上安全餘裕的保守估計，不是 P90，也不是任何百分位數。
- **PG（Graph）**：①–⑧ 架構圖；Validator 在 Planner 之外，Planner 不能略過或改寫它的結果。
- **PH（How）**：每 15 分鐘一個出發候選，全部評估；規則 1 日照、2 油量、3 天氣（專題自訂）、4 路況、5 可追溯；FEASIBLE 優先，同狀態取最晚出發；沒有可用計畫時最多重新規劃 2 次，只能調整休息與加油。
- **PI（Implementation）**：Algorithm 1 的行號對應到程式模組（`planner/`、`validator/`、`pace/`、`sources/`、`kb/`、`product/`），Streamlit 介面分正式入口與示範入口（模擬，合成資料與腳本化的 Planner），兩者共用寬版的兩區頁面（左側 Mission Input、右側 Trip Result）。
- **PJ（Example）**：W-LIVE-4 在公開地標埔里酒廠與武嶺之間規劃五次（Snapshot Mode）：五次都是 CONDITIONAL，因為沒有路況事件來源，規則 4 是 UNKNOWN。這是產品的實際使用紀錄，不是實驗結果。
- **PK（Key points）**：確定性工具＋獨立驗證；個人 GPX 配速表與保守估計；獨立 Oracle 的消融評估；附出處的說明；可接續的歷史 GPX 保存區。
- **PL（Later simulation）**：E1 Lite 與 E2 都先凍結分析計畫，再各執行一次。
- **PM（Math proof）**：本專題沒有數學證明；規則與門檻是事前寫定的設定，部分（降雨機率 ≥70%、單向最後 20% 距離）是專題自訂、沒有驗證的啟發式。

### Simulation（Q–V）

- **Q（Metrics）**：E1 Lite 用 MAE、MAPE、平均帶符號誤差；E2 用有效計畫產出率、正確拒答率、過度拒答率、Oracle 違規率。
- **R（Compared methods）**：E1 Lite 的 M1（個人配速表）對 B0（單一移動速度）；E2 的 A1（只有 LLM）、A2（LLM＋工具）、A3（LLM＋工具＋Validator）。
- **S（Setup）**：E1 Lite 以 16 趟配速行程做留一趟，保留行程最後讀一次；E2 有 15 題模擬情境題（真實預報 13 題、模擬預報 2 題），路線只用三條凍結的路線，三組同模型、同設定。
- **T（Tuning）**：分級門檻取曲率三分位，每一折重算；餘裕係數取 0.05 的倍數。
- **U（Useful results）**：
  - E1 Lite（移動時間，16 趟）：全部 M1 8.31%、B0 17.75%；C1 M1 20.28%、B0 25.87%；C2+C3 M1 9.97%、B0 14.56%。
  - E2（真實預報 13 題）：有效計畫產出率 A1 0/8、A2 8/8、A3 8/8；Oracle 違規率 8/8、0/8、0/8；過度拒答 2/8、0/8、0/8；正確拒答 3/5、5/5、5/5。
- **V（Verify）**：H1 supported，但這是開發數字，不是事前預測；B0 不是導航服務，不表示個人配速比任何導航服務準。H2 不支持；Oracle 只檢查計畫自己宣告的時間，這個偏差有利於 A1、A2；A2 與 A3 的差距不只來自 Validator。

### Conclusion（W–Z）

- **W（What proposed）**：讓語言模型負責語言、讓工具與規則負責可行性的重機行程規劃。
- **X（eXcel）**：適合「出發時間受日照、油量與天氣同時限制」的一日山路行程；每個數字都能追到工具輸出。
- **Y（Yields）**：個人配速表在山路代理路段的誤差低於單一速度；加上工具後，有效計畫產出率由 0/8 升到 8/8，但 Validator 沒有帶來額外的提升。
- **Z（Zen）**：限制包括 n=1、題數少、沒有即時路況、規則門檻沒有驗證；Future Work 是補齊知識庫、讓 UNDERSTAND 與 REPLAN 使用知識庫、規則 3 支援跨縣市、增加騎士與真實行程。

## 三、綜合分析結論

1. **規範遵從度。** DESIGN.md 的 13 節與 ①–⑧ 模組、三種技術表示、Final Handover 的必繳項目都已對應，公開的 demo site 也已部署；尚未確認的項目（論文中一位作者英文姓名的拼法、MVP+ 畫面的實際投影 AC-9）與放掉的項目（D-61）都明確標示。
2. **從設計到驗證。** Proposal 的 A–F 是預期；期末版的 A–F 以實際結果改寫，包含不支持的假設（H2）。結果與限定語逐字取自 DESIGN.md §11。
3. **領域整合。** 「抵達該路段的時間」把配速、日照、降雨機率與加油站營業時間串在一起；規則 1–4 的 UNKNOWN 讓資料缺口可以被看見，而不是被補值。
4. **誠實的邊界。** `ETA_safe` 不是百分位數；≥70% 的規則是「高降雨機率提醒」，不是氣象署的警特報；W-LIVE 不是實驗結果；隱私上，原始 GPX 不進版控、不送第三方，送給語言模型的內容不含座標，但本專題不宣稱所有資料都留在使用者的電腦上。

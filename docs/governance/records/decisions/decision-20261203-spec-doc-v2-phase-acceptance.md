# Decision record — SPEC-DOC v2 的 Design Authority phase acceptance，與 AB-12 的判定

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-spec-doc-v2-phase-acceptance`（v1） |
| 日期 | 2026-12-03 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 321；HEAD `29674f1`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37a` 接受；AB-12 |
| Spec | **SPEC-DOC v2**＝`derivation-spec-doc.md` 的 v1（第 1～14 節）＋§15（第一部分：DOC-5～DOC-7）＋§16（第二部分：DOC-8；CL-DOC-8～CL-DOC-10，DOC-9） |
| Tickets | #72（DOC-5）、#73（DOC-6）、#74（DOC-7）、#75（DOC-8）、#76（DOC-9）；run record §8.1 都已結案 |
| 受審狀態 | SIA 的 R2 的 subject `b145060`；`git diff --quiet b145060 HEAD -- DESIGN.md README.md src app tests experiments` exit 0（subject 之後產品文件、程式與測試都沒有變更） |
| **結論** | **接受（ACCEPT）SPEC-DOC v2 的 phase acceptance，沒有附加條件。** **AB-12：PASS**（判定見第 4 節）。OC-1 整體仍未完成（第 6 節）。不改變 accepted 語義；沒有 escalation；不是 release authorization |

## 1. 裁決

1. **SIA 已 closure**：cycle 1 的 R1（`audit/spec-SPEC-DOC-v2-c1-r1.md`，SHA-256 `a64a7f90…de70`，`Verdict: BLOCKING`：SIA-SDOC2-01 High、SIA-SDOC2-02 Low）→ CL-DOC-10 與 DOC-9（#76）→ R2（`audit/spec-SPEC-DOC-v2-c1-r2.md`，SHA-256 `baaffb9f…d07d`，agy，`Verdict: PASS`）：兩項 finding 都已解決；SDOC-AC1～AC8 在最終的 subject 上成立；R1-76-01（Low）accept-as-is。兩個雜湊由本 DA 以 `git show HEAD:<path> \| sha256sum` 重算。
2. **五張 Ticket 都依 orch-default §7 結案**：

| Ticket | R1 record（SHA-256 前 16 碼） | 結果 |
| --- | --- | --- |
| #72 DOC-5 | `audit/issue-72-c1-r1.md`（`a90c05d56118187b`） | PASS |
| #73 DOC-6 | `audit/issue-73-c1-r1.md`（`0f9ddcfc1270c431`） | PASS（R1-73-01／02 由 DOC-8 處理） |
| #74 DOC-7 | `audit/issue-74-c1-r1.md`（`fe72577050707e2f`） | PASS |
| #75 DOC-8 | `audit/issue-75-c1-r1.md`（`126ae1e58c7382b3`） | PASS（R1-75-01、R1-75-02 Low） |
| #76 DOC-9 | `audit/issue-76-c1-r1.md`（`64dfbddc43a1ce56`） | PASS（R1-76-01 Low） |

3. **pytest**：派工者在 `b145060` 的全新 worktree、全新的 Python 3.11 venv：`15841 passed`（事件 320）；本 DA 沒有另外執行（subject 之後沒有程式或文件的變更）。
4. **未決的 design ambiguity：沒有**；未結的 tracked items 都有 owner（第 5 節），沒有一項是 SDOC-AC 的未完成部分。
5. **不需要 escalation**；phase acceptance 不需要 acceptor。

## 2. 接受的範圍

`DESIGN.md` 與 `README.md` 在 `b145060` 的內容：E1 Lite 的正式結果（§11）、E2 的正式結果與補充說明（§11；`experiments/e2/results/report-E2FM-20261129-01.*`、`notes-E2FM-20261129-01.md`）、限制（§12）、實作現況（§9.7）、實作對應（§9.1、§9.2）、Architecture／Flowchart／Pseudocode 的對照（§3、§3.1、§8，保留區塊位元相同）、How to Run（§10）、出處（README、兩個 `ATTRIBUTION.md`）。不包括：任何沒有實作或沒有驗收證據的功能（文件照實寫成 NOT RUN、BLOCKED 或尚未實作）。

## 3. NOT VERIFIED（照原樣帶到之後）

文件中標為 NOT VERIFIED 的項目照原樣：外部連結的可用性（NV-DOC-EXT、OSM 的連結）、氣象署每個金鑰的請求上限、OSMF 的 Attribution Guidelines 頁沒有取得、Python 3.11 以外的環境、鄉鎮代號只在南投縣核對以外的縣市等。

## 4. AB-12 的判定：PASS

AB-12：「`README.md` 與 `DESIGN.md` 依實際狀態更新：Installation、How to Run 實際跑過；Architecture、Flowchart、行號 Pseudocode 與實作一致；Results 只寫真實執行所得，未執行者標 NOT RUN」。

| 條件 | 依據 | 判定 |
| --- | --- | --- |
| 依實際狀態更新 | DOC-6、DOC-8、DOC-9 以派工時的 HEAD 更新；SIA R2 的 SDOC-AC2、AC4（現況一致、沒有過時的陳述）成立 | 成立 |
| Installation、How to Run 實際跑過 | §10 的「已驗證的步驟」都有執行紀錄（DOC-6、DOC-9 的 worklog；安裝步驟以最近一次有紀錄的全新環境為依據，`decision-20261128-issue73-qda.md` C-1）；派工者的全新 venv 完整套件 `15841 passed` | 成立 |
| Architecture、Flowchart、行號 Pseudocode 與實作一致 | DOC-7、DOC-9：逐行對照表與文字依程式；Mermaid 與 Algorithm 1 區塊位元相同，與實作不同的地方以說明呈現（SDOC-AC 的對照） | 成立 |
| Results 只寫真實執行所得，未執行者標 NOT RUN | §11 的 E1 Lite 與 E2 數字逐字取自已 audit 的結果檔（DOC-5、DOC-8 的對照表）；Pilot 標為不是結果；沒有執行的項目標 NOT RUN | 成立 |

所以 **AB-12 判為 PASS**（以 `b145060` 的兩份文件為準；之後若文件或程式改變，需要再判定）。

## 5. 帶到之後的 tracked items

| ID | 內容 | Owner |
| --- | --- | --- |
| R1-75-01、R1-75-02 | DOC-8 的 Low（Change Log 列的引用等；R1-75-01 已由 DOC-9 的新列補上，殘餘的屬之後的文件維護） | Orchestrator → 文件維護 |
| R1-76-01 | §3 表標題的基線字樣（Low，accept-as-is） | DA（之後的文件維護） |
| TI-SRC-MULTICOUNTY | 跨縣市路線的規則 3 是 UNKNOWN（SPEC-SRC／SPEC-WX 的新版本） | DA |
| TI-RTE-THROTTLE | 新的 Valhalla 請求之前要有節流 | DA（Ticket，H-1） |
| TI-OSM-ATTR | 產品的 OSM 出處文字與介面的顯示 | DA（W-APP-WX） |
| TI-SRC-HORIZON（介面部分） | 介面顯示天氣時的固定說明 | DA（W-APP-WX） |
| TI-WX-APP | 介面的天氣顯示與提供者的接線 | DA（W-APP-WX） |
| TI-LIC-UA | 之後對 OSM 系服務的請求的識別資訊（acceptor） | DA；acceptor |
| TI-LIC-PUBLIC | repo 外的資料（路線快照、目錄等）的公開（含推得配速的考量） | acceptor |
| TI-CWA-LIMIT | Live Mode 之前取得氣象署的請求限制 | DA（W-PLN-ACQ） |
| TI-E2-TIME-SECONDS | `bank.py` 的時刻格式比產品嚴格 | DA（SPEC-E2 的新版本，若需要） |
| TI-S2-SIM-NOTE | 模擬快照的專用說明 | DA |
| TI-DOC-SPEC-1 | SPEC-001／SPEC-RESOLUTION-001／`docs/ticket` 的同步（v1 的 SIA 已列為延後） | DA |

## 6. OC-1 尚未完成的項目（給 acceptor 的 Final Handover 參考）

本 record 只判定 AB-12。依各 Spec 的 phase acceptance 與 `derivation-spec-e2.md` §7 的「仍未 derive」清單，**以下是本 DA 所知仍未完成或未判定的部分**（完整的 AB 狀態由 Orchestrator 在 run 結束時彙整；本表不是 OC-1 的完成判定）：

| AB／項目 | 現況 |
| --- | --- |
| AB-1（Streamlit 上以真實資料完成 ①–⑧ 的端到端） | 未完成：正式入口的規劃、介面的天氣顯示與規則 3 的接線（W-APP-WX）、產品中的即時取得（W-PLN-ACQ）、正式入口的設定（W-APP-CONF）都沒有完成 |
| AB-3（歷史 GPX 上傳、Profile 更新） | 未完成（G-ING 沒有 derive） |
| AB-5（產品中依抵達時間查預報與暮光終） | 程式（SPEC-SRC、SPEC-WX）已接受；產品的端到端使用未完成（同 AB-1） |
| AB-8（UI-0 的 review 之後的正式整合） | 正式整合的天氣部分未完成（W-APP-WX）；其他部分依 SPEC-APP 的 phase acceptance |
| AB-9（知識庫與它的實際整合） | 未完成（G-KB 沒有 derive；E2 在沒有知識庫的情況下執行並揭露） |
| AB-11（E1 Lite 與 E2 的程式、題庫、Oracle、凍結清單與分析計畫有 commit） | 證據已齊：E1 `FM-20261120-01`（`774dfcc`）、E2 第一階段（`7519dff`）與第二階段 `E2FM-20261129-01`（`73a6bfc`）與它們的 audits；正式的 AB-11 判定屬 OC 層級的彙整 |
| AB-13（全部 Spec 的 SIA closure 與 phase acceptance、release gate） | 未完成：G-KB、G-ING、W-APP-WX、W-PLN-ACQ、W-APP-CONF、G-RREQ、W-TGPX-TURN 等沒有 derive 或沒有完成 |

**給 acceptor 的問題：沒有。** 是否在 Final Handover 之前處理第 6 節的項目，或以目前的範圍交付並揭露，屬 acceptor 的決定；需要時由 Orchestrator 依 D-19 以附建議的問題提出。push、PR #71 的合併與 Issue 的關閉屬 RB-1。

## 7. 是否改變 accepted 語義；escalation

不改變。**Escalation：沒有。**

Decision: SPEC-DOC v2 phase acceptance — ACCEPT（無附加條件；引用 SIA closure `audit/spec-SPEC-DOC-v2-c1-r2.md`，agy，`Verdict: PASS`，SHA-256 `baaffb9f…d07d`）；五張 Ticket（#72～#76）都已結案；AB-12 判為 PASS（以 `b145060` 的文件為準）；tracked items 如第 5 節；OC-1 的 AB-1、AB-3、AB-5（端到端）、AB-8（天氣部分）、AB-9、AB-13 仍未完成，AB-11 的證據已齊；沒有給 acceptor 的問題；沒有 escalation。

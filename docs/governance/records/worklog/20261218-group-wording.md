# Worklog：W-GROUP-WORDING（2026-12-18）

| 欄位 | 內容 |
| --- | --- |
| Lane | Lightweight，一個 execution unit |
| 角色 | Executor（`gov-executor`，由主 session 派工；同一 instance 先前執行 W-FINAL-DOCS） |
| Binding | agentId `agent-aec49ced5e0a5ad19`；commit 前累計 75 則（含 W-FINAL-DOCS），都是 (`claude-opus-5-5`, `high`)。之後的部分由派工者在採用前核對。沒有 escalation、替代或 bounded assignment |
| Branch／起點 | `paper-authors-20261218`，`18b382e` |
| 狀態 | 完成且依 policy 未要求 independent audit；未 push |

## 1. Contract reference

D-123（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）。acceptor 原文：「改成小組專題，影片先不動，系所中興資工」。本項只做第 (1) 點；論文由 W-PAPER-AUTHORS 處理，同時進行，本項沒有動 `docs/final/paper/`。

## 2. 逐處的新舊文字

| 位置 | 舊 | 新 |
| --- | --- | --- |
| 繳交版第 18 頁投影片 | 一人專題＋AI 協作 | 小組專題＋AI 協作 |
| 第 18 頁備忘稿 | 這是一人專題，大量使用 AI 協作，…… | 這是小組專題，大量使用 AI 協作，…… |
| 第 20 頁投影片 | 一人專題：審查者也是 AI，沒有第三方機構驗證 | 審查者也是 AI，沒有第三方機構驗證 |
| 第 20 頁備忘稿 | 對一人專題來說成本很高 | 對課程專題來說成本很高 |
| 問答 Q2-1 問題 | 這組只有一個人？一個人怎麼做得完？ | 這組有幾個人？怎麼分工？一學期怎麼做得完？ |
| Q2-1 回答 | 是一人進行。做法是…… | 這是第 12 組的小組專題，作者三位。分工：待確認。做法是…… |
| Q2-1 依據 | 第 26 頁講稿 §26 | 加上 D-122、D-123，並註明講稿的「一人進行」是更正前的說法 |
| Q17-5 | 一個人怎麼在一學期寫完 11 個套件？ | 你們怎麼在一學期寫完 11 個套件？（回答開頭加「這是小組專題，」） |
| Q26-1 | 那你自己做了什麼？ | 那你們自己做了什麼？（回答末尾加「組員之間的分工：待確認。」） |
| Q26-2 | 一個人的專題用這麼重的治理流程，…… | 課程的小組專題用這麼重的治理流程，…… |
| 待確認清單 | 「`DESIGN.md` 第 134 行仍寫五個獨立 LLM Agent」一項 | 移除（已改正）；新增 Q2-1、Q17-5、Q26-1 的組員分工 |
| 差異表 | — | 新增第 23、24 列；四題加「〔已更新〕」 |

講稿 `final-slides-submission-script.md` 與兩個 HTML 由腳本重建。核心版只有 Q26-1 改變。

**保留**：資料只有一位騎士是事實，所以第 16 頁的 n = 1、Q3-5「這只適用你一個人吧」、S1 與 Q2-5 等「我自己的騎乘資料」不改。「專題負責人的決定」是紀錄中的角色，也不改。

## 3. 驗證

- 通讀繳交版 21 頁的投影片文字與備忘稿：除了上表，沒有其他暗示專題只有一人的說法。
- 與上一版 pptx 比對：投影片 XML 與備忘稿 XML 都只有第 18、20 頁不同；`testzip()` 為 None。
- 第 18、20 頁 PNG 看過，沒有溢出或重疊。沒有留下 PowerPoint 程序。
- HTML 完整版只有 Q2-1、Q17-5、Q26-1、Q26-2、待確認清單與差異表改變，核心版只有 Q26-1 改變；沒有外部資源。
- `README.md`、`DESIGN.md`、`docs/final/dic3/` 以「一人、一個人、單人、獨自、個人專題」搜尋，沒有指專題人數的說法。
- 影片、19 頁版、27 頁版、`build_final_slides.py`、其他講稿、問答分冊、`CLAUDE.md`、`AGENTS.md` 與 HEAD 相同。
- `final-slides-submission.pptx` SHA-256 `3005eb2c9847f42e18fd914fe4f92c78e7f8838f96f466cda155ca3c15ba4a0e`。

## 4. 剩餘工作

| 項目 | 負責者 |
| --- | --- |
| 組員的實際分工（問答中標「待確認」） | 組員／acceptor |
| 依 D-123 維持「一人進行」的檔案：影片旁白與字幕、27 頁版與 19 頁版的備忘稿和講稿、精簡版講稿 | acceptor（目前決定不動） |
| push、PR、合併、繳交 | acceptor |

## 派工者紀錄（主 session）

- Binding（同一 instance 續派，累計）：`gov-executor {('claude-opus-5-5', 'high'): 77}`。
- Executor commit `8367fc6`：path-limited；未 push；沒有改 `docs/final/paper/` 與影片。
- 派工者以 Read 看過第 18 頁 PNG，並以 python-pptx 搜尋全部 21 頁的投影片與備忘稿：沒有「一人專題／一人進行」。

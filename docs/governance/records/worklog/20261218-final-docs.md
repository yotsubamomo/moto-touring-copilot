# Worklog：W-FINAL-DOCS（2026-12-18）

| 欄位 | 內容 |
| --- | --- |
| Lane | Lightweight，一個 execution unit |
| 角色 | Executor（`gov-executor`，由主 session 派工） |
| Binding | agentId `agent-aec49ced5e0a5ad19`；寫本檔時觀測到 (`claude-opus-5-5`, `high`) 49 則，沒有其他組合。之後的部分由派工者在採用前核對（Bindings 第 3.6 節）。沒有 escalation、替代或 bounded assignment |
| Branch／起點 | `demo-site-docs-20261218`，`5a1d0c9` |
| 狀態 | 完成且依 policy 未要求 independent audit；未 push |

## 1. Contract reference

D-120（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`），事實依據 D-116～D-119。acceptor 2026-12-18 的回覆「照這樣做」，順序第 3 項。範圍：寫入 demo site 的網址與現況、21 頁繳交版簡報、12-15～16 新增的表單預填參數、`DESIGN.md`「五個獨立 LLM Agent」的用語核對、繳交版簡報第 5 頁備忘稿補第八個模組與第 21 頁加網址。不改程式、實驗數字與結論，不關閉 issue。

## 2. 做了什麼

| 檔案 | 修改 |
| --- | --- |
| `README.md` | 標題下方放 demo site 網址；「快速示範（本機）」「目前狀態」「文件」「安裝」「Demo」「資料與隱私」改為現況；三份簡報分開列；新增 `--default-*` 的說明與參數表 |
| `docs/demo-site.md` | 現況改為已部署；新增「部署後的檢查（已完成）」，只列 D-119 有記的項目；原步驟改為「重新部署」；Python 預設 3.14，要手動選 3.11；`server.address` 改為實測結果 |
| `DESIGN.md` | 檔首新增「更新（2026-12-18）」；§2.3、§5 的保存區隱私句、§9.5、§9.7、§10、§12 的 AC-9 列、Change Log 新增一列 |
| `docs/final/dic3/` | `project-analysis.md` 與 `build_dic3.py` 的交付現況；docx、pdf、資訊圖表重建（第 1、15 區與狀態列） |
| `docs/final/build_submission_slides.py`、`final-slides-submission.pptx`、`final-slides-submission-script.md` | 第 5 頁備忘稿補第八項（`final-slides.pptx` 第 8 頁備忘稿的原句，只把「；」前的連寫分段）；第 21 頁投影片加一行「Demo site（模擬）：moto-touring-copilot.streamlit.app」 |

`docs/final/video/README.md` 與 `docs/final/paper/` 沒有過時的說法，沒有改。

## 3. 決定與依據

- **「五個獨立 LLM Agent」**：這一格在 Scope Matrix 的 Won't 欄，指不再做的 Proposal 原設計。`docs/proposal/source/slides.md` 第 141 行寫明驗證 Agent 不靠語言模型，所以「五個 LLM Agent」不準確；改為「Proposal 的五個 Agent 分工架構」，與 D-103 的用詞一致。範圍不變。
- **程式基線仍寫 `85a5c5a`**：`git diff --stat 85a5c5a HEAD -- src app tests pyproject.toml .streamlit experiments requirements.txt` 只有 `app/main.py`、`tests/test_app_product_entry.py`、`requirements.txt` 與兩份氣象署結構摘要；文件寫明這些差異。
- **測試數 `17558 passed`**：`20261216-default-fields.md` 第 6 節的紀錄，commit `3614645`；`git diff --quiet 3614645 HEAD -- src app tests pyproject.toml .streamlit` 的 exit code 是 0。本項沒有重跑完整 pytest。
- **正式入口在 MVP+ 上的實際規劃**：原寫 NOT RUN。2026-12-16 的現場報告以正式入口示範（D-119 的派工內容），但結果沒有紀錄，所以改寫為「沒有可作為證據的執行紀錄」，不寫成已通過。
- **AC-9**：沒有新的證據，維持尚未確認；只補上「現場報告已完成，可讀性沒有紀錄」。簡報第 16 頁不改。
- 預填參數的說明沒有使用圍欄程式碼區塊，所以 `check_command_blocks.py` 的既有檢查仍成立。

## 4. 驗證

| 檢查 | 結果 |
| --- | --- |
| `check_design_blocks.py HEAD` | PASS：Mermaid、Algorithm 1、§6、§11 相同，§13 的舊行都保留 |
| `check_command_blocks.py HEAD` 與 `85a5c5a` | PASS：圍欄區塊相同 |
| `check_element_names.py HEAD` | PASS |
| 相對連結（README、DESIGN、demo-site、DIC3、講稿，共 43 個） | 都指到追蹤中的檔案 |
| 繳交版 pptx 與上一版（`bb7e108`）逐頁比對 | 投影片 XML 只有第 21 頁不同，備忘稿 XML 只有第 5 頁不同；改變的套件項目只有這兩個；`testzip()` 為 None |
| 第 21 頁 PNG | 看過：沒有溢出或重疊 |
| DIC3 | PDF 5 頁，逐頁看過；資訊圖表 PNG 看過：第 1、15 區沒有溢出 |
| pytest（`test_app_product_entry`、`test_streamlit_theme`、`test_e1_analysis_plan`、`test_e2_analysis_plan`、`_v2`、`_v3`） | 750 passed。沒有測試讀取工作目錄中的 README 或 DESIGN（E2 的測試讀固定 commit 的版本） |
| 新增文字的用語掃描 | 沒有 P90、警特報、Google Maps、檔案只留在本機或折返已驗證的說法 |
| Office、PDF、PNG 的 metadata | 沒有本機路徑或 e-mail（`infographic-a4.pdf` 與 PNG 各一個「windows path」命中是壓縮資料中的位元組） |
| 不可改的檔 | `app/`、`src/`、`requirements.txt`、`.streamlit/`、`final-slides.pptx`、`final-slides-20.pptx`、`build_final_slides.py` 與 HEAD 相同 |
| Office 程序 | 開始前沒有 PowerPoint 或 Word 執行；結束後沒有留下 |

沒有做（NOT RUN）：完整 pytest；重新連線 demo site（網址與實測結果取自 D-119）。

產物 SHA-256：`final-slides-submission.pptx` `e0aeb3de8932b60bae89407d28c8c7ab6e0bcd8f39e74f4777539e1c1b9c6ed4`；`project-analysis.pdf` `8f775b203915a926ec34e8706da0804af7ea9f3c89e9ce86e1fcd932c205ac0f`；`infographic-a4.png` `fd2917a92f63e402acdcf437e5ef71d456f608a0429c980897fc3a1ab1f07236`。

## 5. 發現，沒有改

1. `docs/final/final-slides-qa.md`（第 81、1029 行）、其 HTML 與 `live-demo-script.md`（第 92 行）仍說沒有公開的 demo site。它們是報告前的準備資料，不在本項可改的範圍。
2. README 與 DESIGN 多處寫 `live` 路線請求 NOT RUN、沒有 work item 被授權；D-92 記錄 acceptor 在 2026-12-15 自行演練時送出過一次（公開地標）。演練不是 work item 或 evidence，所以沒有改；是否補一句由 acceptor 決定。
3. README 與 DESIGN 列出的氣象署請求只到 W-LIVE-4；W-CWA-REFRESH、W-CWA-REFRESH-2（D-93、D-94）的兩次沒有列入資料來源段落，只在「程式的改動」提到結構摘要。
4. `final-slides-submission.pptx` 的 `lastModifiedBy` 是 acceptor 在 PowerPoint 存檔時寫入的姓名，來源 `final-slides-20.pptx` 就有。
5. 論文的作者欄仍是 TODO，正文修改後沒有重新編譯的紀錄。

## 6. 剩餘工作

| 項目 | 負責者 |
| --- | --- |
| 第 5 節各項的決定 | acceptor |
| push、PR、合併、繳交 | acceptor（RB-1、RB-2） |
| 關閉 issue 時同步繳交版簡報第 20 頁的數字 | 另外的 work item |

## 派工者紀錄（主 session）

- Binding：派工者從 transcript 讀出 gov-executor `{('claude-opus-5-5', 'high'): 52}`，與 Bindings 一致。
- Executor commit `5100807`：14 個檔，path-limited；`app/`、`src/`、`requirements.txt`、`.streamlit/`、19 頁版、27 頁版與 `build_final_slides.py` 與 `origin/main` 相同。
- 派工者以 Read 看過資訊圖表與繳交版第 21 頁：demo site 網址正確並標「模擬」，沒有溢出或重疊；讀過 README 開頭。

## D-121 修訂（2026-12-18）

**契約**：D-121（decision 檔最後一列）與派工者的修訂指示。起點 `2e7275b`。「一人專題」的說法、論文、pptx 的「最後修改者」屬性不改。第 4 節的 pptx SHA-256 與第 5 節第 1 項是修訂前的狀態。

| 檔案 | 修改 |
| --- | --- |
| `build_submission_slides.py`、`final-slides-submission.pptx` | 第 20 頁「64 open、26 closed；結案以 repo 紀錄為準」改為「已全部關閉（2026-12-18）」，依據 `20261218-issue-closure.md`（open 0、closed 90）。備忘稿沒有提到 open／closed，頁尾「Issues 為 2026-12-18 的狀態」仍正確，都不改；講稿重建後內容相同。其他清點數字不變 |
| `final-slides-qa.md` | Q1-4、Q27-2 的回答與依據改為 demo site 已部署的現況；待確認清單的 Q27-2 改為「只放示範入口是否符合公告」；差異表加第 22 列 |
| `final-slides-qa.html` | 以 `build_qa_html.py` 重建。核心版沒有收這兩題，重建後與原檔相同 |
| `live-demo-script.md` | 第 5 節同一問題改為現況 |

**驗證**：與上一版 pptx 比對，投影片 XML 只有第 20 頁不同，備忘稿都相同，改變的套件項目只有 `slide20.xml`，`testzip()` 為 None。第 20 頁 PNG 看過，沒有溢出或重疊。完整版 HTML 只有上述四處改變，沒有外部資源。`final-slides-qa-part-a.md`、`part-b.md`、19 頁版、27 頁版與 `build_final_slides.py` 沒有改。沒有留下 PowerPoint 程序。`final-slides-submission.pptx` SHA-256 `f4c6c12f10f1ace4b8f9586197d52a83c323a5a4fe562d6c03220bc04cb43103`。

**發現，沒有改**：`final-slides-qa.md` 待確認清單仍說 `DESIGN.md` 第 134 行寫「五個獨立 LLM Agent」，該行已在 `5100807` 改正；同檔引用的 `DESIGN.md` 行號是 2026-12-16 的版本，檔首加了更新段之後已經位移。

Binding（同一 instance 續派，累計，commit 前）：agentId `agent-aec49ced5e0a5ad19`，60 則都是 (`claude-opus-5-5`, `high`)。完成且依 policy 未要求 independent audit。

## 派工者紀錄：D-121 修訂（主 session）

- Binding（同一 instance 續派，累計）：`gov-executor {('claude-opus-5-5', 'high'): 61}`。
- Executor commit `379a996`：path-limited；未 push。派工者以 Read 看過第 20 頁 PNG：issue 狀態為「已全部關閉（2026-12-18）」，沒有溢出。

## D-126 修訂（2026-12-18）

**契約**：D-126。branch `paper-authors-20261218`，起點 `1d69796`。只改 `docs/final/dic3/` 與本檔。

| 位置（`project-analysis.md`） | 修改 |
| --- | --- |
| 第 26 行 | 論文初稿改為「已填入三位作者，並在 2026-12-18 於 Overleaf 編譯為 6 頁的 PDF（0 個錯誤、0 個警告）」，加上 PDF 路徑；依據 D-125、`docs/final/paper/README.md` |
| 第 29 行 | 待確認的項目由「論文的作者欄與重新編譯」改為「論文中一位作者英文姓名的拼法」；AC-9 不變 |
| 第 80 行 | 拿掉「未完成的項目（論文的作者欄與重新編譯）」，拼法列入尚未確認的項目 |

通讀全文：沒有提到 issue 狀態或一人專題；demo site、三份簡報與測試數仍是現況，不用改。資訊圖表第 15 區的「論文初稿……完成」仍準確，沒有改，也沒有重建。

**驗證**：只執行 `build_dic3.py` 的 `build_report()`；PDF 5 頁（與之前相同），逐頁看過，沒有溢出；docx 與 PDF 的 metadata 沒有本機路徑或 e-mail；沒有留下 Word 程序。

Binding（累計，commit 前）：agentId `agent-aec49ced5e0a5ad19`，82 則都是 (`claude-opus-5-5`, `high`)。完成且依 policy 未要求 independent audit。

## 派工者紀錄：D-126 修訂（主 session）

- Executor commit `0991692`：只含 `docs/final/dic3/` 的 md、docx、pdf 與 worklog；未 push。

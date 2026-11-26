# Independent audit — Issue #46（SPEC-DOC DOC-4）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md`，含 §14 CL-DOC-1～6）→ Issue #46；並適用 issue43／44／45 的三份 QDA decision records 與 R-43-DOC4-1～3、R-44-DOC4-1、R-45-DOC4-1～5 |
| Issue 原文 | 本次 pack 的逐字副本；所附 SHA-256 `2c2db5e2b7410ee0dda45804dcdc8f4e86ec6066902b8e877d71f7ee9e5d0706`。未呼叫 GitHub；末行「第 4 節」依 Run 6 事件 10 讀作 DA 決定所在的 §5 |
| BASE | `57056741bc1c247ad0c4269a8ae14fbcb8bce263` |
| 受審 implementation HEAD | `0a2118f536408d6332d04620796a487f2c85323c` |
| 查核時 worktree HEAD | `6c902747e1261a7d41e8d0257b21a165dc8cf2d8`，dedicated detached worktree；兩份受審文件與 implementation HEAD 相同 |
| Audit kind | **Ticket independent audit，R1，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex）；本次 dispatch 為 `run-20261126-oc1-run6.md` §6 事件 **36** |
| 日期 | 2026-11-27（Asia/Taipei） |
| 高風險類別 | H-3、H-2、H-1 |
| Findings | blocking 0；non-blocking 0。另有一項契約適用問題 RS46-01，交 Design Authority，不當作 implementation finding |

追加契約的完整 record 名稱（均在 `docs/governance/records/decisions/`）：`decision-20261126-issue43-qda.md`、`decision-20261126-issue44-qda.md`、`decision-20261127-issue45-qda.md`。§5 的 DA 決定、§6.0 共通規則、§6.4 exclusions／high-risk、§7／§8 的分配與未涵蓋部分同時適用；未新增 Must 或改變 accepted 語義。

## 1. Assurance：context independence 與 model evidence

| Context independence property | 本次滿足方式／限制 |
| --- | --- |
| Independent context | 新的 Codex thread，只由本次 pack 進入；未承接 Executor 對話、推理或任何先前 reviewer context。自行重讀 subject、diff、契約、原始碼與來源 records；worklog 的結論作待驗證主張。事件 31～32、34～35 沒有產生 record，不算先前的合格 review |
| Verifiable binding | 有效 policy 是 Bindings m7（§3.3、§5；2026-11-30 前保留 Codex 順序），qualification 的歷史證據在 `binding-verification.md` 第 17～18 列；事件 36 記錄本次指定 mapping。**本 dispatch 的全程 runtime binding：NOT VERIFIED by this reviewer，pending dispatcher**。依 pack 與 Bindings §3.3(3)，由 dispatcher 在 return 後核對並補入 run record；沒有以自述、definition frontmatter 或歷史 probe 冒充本次核對 |
| Autonomous access | 自主在此 worktree 取得 git blobs、歷史、契約、程式、測試與紀錄，並自行執行檢查；不限於 worklog 挑選的摘要。沒有存取 worktree 外的檔案，也沒有讀取、列出、搜尋或探測私有資料與憑證路徑 |
| Self-written record | 本 record 由本 reviewer 自行撰寫到指定 audit 路徑；沒有讓 Executor 代寫、改寫或篩選。未 stage、commit 或修改其他追蹤檔 |

| Model evidence | 觀察 |
| --- | --- |
| Executor | Run 6 事件 29～30：`gov-executor`，實際觀測 `claude-opus-5-5 / high`，187 則，dispatcher 記為符合；引用此正式紀錄，沒有讀取 worktree 外 rollout |
| Primary | 本執行者為 **Codex**。事件 36 的指定 mapping 是 `gpt-6.1-sol / high`；本次實際全程 model/version/effort 的 runtime 核對由 dispatcher 完成，reviewer 不冒稱已查到該證據 |
| Diversity | **no model diversity claim**。Context independence 與 model diversity 分開；不以 vendor 名稱、指定 mapping 或 definition 證明實際 diversity |

## 2. 範圍與版本

讀取 root `CLAUDE.md`、role definition 的「紀錄」、Bindings m7、治理本文 §2.3、§3.8、§4.1～§4.7、impl-default v2 §6～§7、orch-default v2.2 §7；並讀 OC-1、SPEC-DOC 的 boundary、§5、§6.0、§6.4、§7～§9、§14，三份追加 QDA、high-risk decision §5、E1 freeze preparation §1.2、PD-5、primary-reviewer-agy decision、九份 phase acceptance 的相關結論與限制，以及各 run record §8 與 Run 6 事件 10、26～36。

- `git log --oneline -8`、`git log --format='%h %s' 5705674..HEAD --name-only`：implementation 是 `0a2118f`；`4dee8e6` 只有本票 worklog；`de96acb`、`6c90274` 只有 Run 6 record；`2c1f890` 另包含 `binding-verification.md` 的 agy 1.5.18 probe 第 23 列與 Run 6 record。後者是 dispatcher 的資格核對紀錄，**不是** Executor 的 DOC-4 implementation，也不是 `records/**` 路徑。
- `git diff --name-status 5705674..0a2118f`：只有 `README.md`、`DESIGN.md`。
- `git diff --name-status 5705674..HEAD`：只有上述兩份、`worklog/issue-46.md`、Run 6 record 與 `binding-verification.md`，沒有程式或其他產物。
- `git diff 0a2118f..HEAD -- README.md DESIGN.md`：空。另逐一比較 git blob 與工作目錄 bytes，全部相同。
- `git diff --quiet 9cc4773 HEAD -- src app tests experiments pyproject.toml .streamlit prototype`：exit 0；可用現有檔案核對 subject 的程式基線。
- `git diff --check 5705674..0a2118f -- README.md DESIGN.md`：exit 0。
- 開始及寫 record 前的 `git status --short`：空；`git branch --show-current`：空，符合 detached worktree。

| 文件 | Subject SHA-256 |
| --- | --- |
| README.md | `e767d499646c9c345d5643d1d1b102fc592f2d326128599d9faaef3ab8568755` |
| DESIGN.md | `ffb4edf644a827177bd04f336c7305c86b6e4fede852a89a4ce2b04d8f74aebd` |

### 保留文字、hunk 與 FM-6

以 Python inline 檢查程式讀 `git show 5705674:DESIGN.md` 與 `git show 0a2118f:DESIGN.md`，按內容定位並直接比較 bytes，沒有寫入檢查腳本。

| 區塊 | BASE 與 subject | SHA-256（兩者相同） |
| --- | --- | --- |
| §3 原 Mermaid 架構圖，含 fences、不含 closing fence 之後 LF | 位元相同 | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` |
| §8 Algorithm 1，含 fences、不含 closing fence 之後 LF | 位元相同 | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` |
| §13.1 heading 到檔尾 | 位元相同 | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| 第 280 行移除唯一的現況註記 | 與 BASE 原行位元相同 | `fde1d92235b6dddcac1eec9999c4a488dbe8c761831f35c646a01eee35243a9a` |
| 第 298 行移除唯一的現況註記 | 與 BASE 原行位元相同 | `834f6a94a166ddde8632eecb53acf1fc1f53f3449486dbd101dc45761fa3a525` |
| 第 559 行移除唯一的現況註記 | 與 BASE 原行位元相同 | `5d2a98e4f63f8d530cf6fbd2b3d7d68edac1028b8c1e6a33a8da643ee56ba3bb` |

`git diff -U0 5705674..0a2118f -- DESIGN.md` 的 12 個 hunk：前三個是 280、298、559；第四個只在新 1321 行新增 W-TGPX-TURN；第 5～11 個在 §10；第 12 個只在 Change Log 尾端新 1515 行新增一列。§9.7 第二表移除新增列後，整段各行與順序等於 BASE；既有各列、第一表、規則 1～4 與規則 5 的另一個儲存格都未改。

由 freeze preparation §1.2 的追蹤中表格取得 **16 個 FM-6 路徑**，逐一比較 BASE、subject、worktree HEAD 的 blobs：全部相同。分析計畫與 `experiments/freeze/FM-20261120-01.json` 也相同。另對 ingest、pace、contracts、e1_lite、freeze 明確路徑跑 `git diff --quiet 5705674..HEAD -- …`，exit 0。**FM-6 沒有任何檔案改動**。

## 3. 本 reviewer 實際執行

使用 PATH 上的 `python`；核對 Python **3.11.2**、interpreter 位在本 worktree，套件為 jsonschema **4.26.0**、pytest **9.2.0**、Streamlit **1.67.0**。沒有直接指定另一個 interpreter，也沒有重建或覆寫 dispatcher 準備的環境；未變更 `PYTEST_DEBUG_TEMPROOT`。

| 檢查／指令 | 本次結果 |
| --- | --- |
| `python -m pytest -q` | 10542 passed in 546.71s (0:09:06), exit 0 |
| `python -m pytest -q -rxX` | 10542 passed in 536.14s (0:08:56), exit 0；沒有 xfail／xpass／skip 摘要 |
| PowerShell `$env:PYTHONPATH='src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK` |
| `PYTHONPATH=src python -m streamlit run app/demo.py`（以 subprocess 與 process environment 實現） | `http://127.0.0.1:8501/_stcore/health` → **200，ok**；startup URL 是 `http://localhost:8501` |
| `PYTHONPATH=src python -m streamlit run app/main.py`（同上） | 同一 health URL → **200，ok**；startup URL 同上 |
| `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | `/index.html` → **200**，58429 bytes；response 與此 worktree 的 `prototype/index.html` bytes 完全相同，SHA-256 `a7037f3cab9bb326d2f3b4163ba562ad12ec75ee2551ab550de94f69d08787fe` |
| 三個本次啟動的 server 停止／port check | 啟動前 port 未占用；逐一停止自己的 subprocess、等待退出，再用 loopback socket 檢查：**8501、8765 均已關閉**。Windows terminate 的 return code 是 1，是本次主動停止，不能記為 server 正常結束的 exit 0 |
| `git grep -n -E 'DESIGN\.md|README\.md' -- tests src app` | 23 行，與 worklog 數量相符；是說明、註解、文件名稱的字串與 synthetic temp-repo 測試參數。讀過 `tests/test_e1_freeze.py:458` 的案例；它在暫存 repo 以 README 路徑測試拒絕 plan location，沒有讀根目錄 README。UI_DESIGN 的引用也不是根目錄 DESIGN |
| tests/ 的 xfail／skip 掃描 | 對 `pytest.mark.skip/skipif/xfail`、`pytest.skip/xfail/importorskip`、unittest skip/expectedFailure 等掃描沒有 marker；較廣的單詞掃描只命中 `test_planner_pln5.py:479` 的普通 `skip = set()`，是 AST docstring 排除集合，不是測試略過 |
| 文件步驟／連結的 inline 檢查 | README 六個 bash blocks 共七個指令，全部逐字存在於 §10 第一小節；repo 內 Markdown destinations 全部追蹤中，沒有 fragment anchor；文字章節指向都有相應 heading，詳 §5 |
| 新增文字、worklog 與追蹤資料檢查 | 詳 §6；沒有憑證值、私人檔名或本機絕對路徑 |

兩輪 pytest 都涵蓋 subject：程式、測試與設定自 `9cc4773` 不變，兩份文件與 `0a2118f` 相同。AppTest 的合成情境／mock transport 與正式入口 NotReady 路徑在測試套件內；health 本身只證明 server 可回應，沒有把它當成頁面內容或真實規劃的證據。

本 reviewer **沒有重做** `python -m venv .venv` 與 PyPI 安裝：本次 pack 禁止外部網路，且環境已由 dispatcher 準備。沒有把現在的既有環境說成自己做出的 HR-10 fresh install。原型與 worklog 的 byte 數／hash 不同，是 checkout 換行的差異：worklog 明寫其 CRLF 工作目錄；本次為 LF，兩次都各自與該次本地 HTML 比較，不能交叉把兩個工作目錄 hash 當成相同。

輔助檢查首輪曾遇 PowerShell 向 Python 傳中文的編碼／regex 問題、C3 JSON `models` 為 mapping 的 shape 問題、Windows rg wildcard 與一個不存在的推測檔名；都只影響檢查程式，沒有修改 subject。已改用 UTF-8、正確 mapping、限定目錄的 `-g` 與實際追蹤檔，相關結論以上述成功重跑為準。

## 4. AC(1)～(7)、HR-1～HR-10 與 E-1～E-8

| AC | 獨立核對與判定 |
| --- | --- |
| (1) README 組成 | **符合**。README:3、5～9 區分設計、單一 Planner、確定性工具與獨立 Validator；典型／保守估計不混用百分位；≥70% 是自訂提醒。:11～17 摘要合成資料實作、模擬 demo、不能規劃的 main、BLOCKED／NOT RUN／尚未實作，指向 §9.7。文件、Installation、How to Run、Demo、隱私、AI 使用各節齊全。Proposal PDF、PPTX、YouTube 三列與 BASE 相同；五 Agent 圖已移除並以文字指向 MVP。舊 multi-Agent、P50/P90、Google Maps 比較與「Proposal 階段，尚未實作」已刪除 |
| (2) §10 與子集 | **符合**。DESIGN:1332、1381 起兩個要求的小節存在；README 的七個命令都在已驗證部分。README 沒有多出 UI-0 或 smoke self-test。未授權的指令只在 §10 第二部分，均為 NOT RUN |
| (3) HR-10 | **執行紀錄足夠；本次重跑範圍如 §3**。worklog §8.1 指定 checkout `0a2118f`、autocrlf=true、新建 venv、逐命令 exit／關鍵輸出／套件版本、health、prototype bytes 比對與停止／清除；事件 30 另記錄 dispatcher 收到的 HR-10 結果。不是只寫「成功」的一行宣稱。記錄的 pytest／CLI／兩入口 health／原型行為由本次相應重跑支持，沒有相反 evidence。歷史 fresh-install、PyPI 與清除動作無法在本 worktree 重新見證，列 NV46-INSTALL，不冒稱我已重做 |
| (4) HR-1 | **符合**。README:32 與 DESIGN:1334 限定 Windows、Git Bash、Python 3.11.2；其他系統與版本 NOT VERIFIED，沒有把 requires-python 的 >=3.11 宣告當成 3.13+ 已驗證 |
| (5) links／anchors | **repo 內 destinations、章節與 localhost URL 已核對**；沒有 anchor。兩個既有外部 destinations 的可用性 NOT VERIFIED；字面 AC(5) 對這兩個連結的適用範圍交 RS46-01，不虛報全部連結均是 tracked file |
| (6) HR-8 | **符合**。README 不含兩個 optional entries。§10 的 UI-0 有 worklog §8.1 的實跑 evidence；self-test 未跑，已移到第二部分並標 NOT RUN |
| (7) E-1～E-8 | 如下逐項核對；沒有 implementation 的 blocking finding |

| HR | 核對 |
| --- | --- |
| HR-1 | 上列 AC(4)，本次 Python 版本另自行核對 |
| HR-2 | `pyproject.toml:11` 的 jsonschema、dev pytest、ui Streamlit 1.67.0 與安裝指令一致；沒有把不需要的 anthropic 列入 README。此環境相同版本的後續檢查成功；fresh install 的限制如 NV46-INSTALL |
| HR-3 | 測試只用合成資料；兩輪完整執行與 no-skip 掃描。讀過 app test 的 network guard 與 mock-only 說明；worklog §8.2 另記錄 guard 重跑 10542 passed、外部連線嘗試 0。本次沒有以新 plugin 重複該歷史網路監測 |
| HR-4 | CLI 四項 OK；合成 fixture，指定 PYTHONPATH=src |
| HR-5、HR-6 | 兩入口指令與 HT-1 相同；config 的 localhost／gatherUsageStats=false／headless=true 與文件一致；本次 health 重跑成功。demo.py、main.py、ProductBackend、session.plan 與 DemoBackend 的實際程式支持各自說明 |
| HR-7 | 靜態伺服器命令沿用 BASE，127.0.0.1 bind，本次取得 HTML 並停止 |
| HR-8 | 上列 AC(6)；未自行執行 experiments/ 的任何腳本 |
| HR-9 | DESIGN:1383～1391 的 ingest、E1 四個 subcommands、holdout、C3／smoke 形式對照各檔 argparse／檔首。私有資料、真實路線、金鑰與支出均有相應說明；NOT RUN 區不被混入 README 可操作步驟。金鑰只寫未追蹤 .env、專題負責人填入；沒有值或印 key 的教學 |
| HR-10 | worklog §8.1 的逐命令紀錄、§8.2 額外檢查與本次重跑已分開；沒有新 clone／worktree、pip 或對外網路動作 |

| Evidence requirement | 核對 |
| --- | --- |
| E-1 | worklog §8.1／§8.3 記摘要行；本 reviewer 兩輪 pytest 與 23 行文件引用檢查如 §3。tests/ 無 skip／xfail markers |
| E-2 | worklog §5 的 AC(1)～(7) 與追加要求表逐條存在；我的判定不沿用其「符合」標籤 |
| E-3 | worklog §7.1 的 README 12 列、§7.2 HR 對照、§7.3 四處舊／新文字及來源、§7.4 Change Log 對得上實際 diff；狀態來源另由程式與正式 records 核對（§6） |
| E-4 | 本次在 subject blobs 全文自行以 git grep -n -E 跑指定 15 詞，逐筆讀上下文；212 個詞命中，與 worklog 合計相同，沒有 CL-DOC-2 第三類或正面違規，詳 §6；C-1 的標題名稱另評估 |
| E-5 | 兩份 implementation files、12 個 DESIGN hunks、三行註記／新增列／三個保留區塊皆核對，詳 §2；HEAD 後續紀錄分開識別 |
| E-6 | 指定私有／憑證追蹤路徑只計數為 0；新增行與 worklog 的內容檢查如 §6，沒有讀取那些路徑 |
| E-7 | 對 H-3、H-2、H-1 分別檢查如 §6，未改產品機制，不自行增加 H-4 實作工作 |
| E-8 | 本次只有 localhost health／靜態頁請求；沒有外部服務、LLM API、支出、真實路線請求、GitHub 或 experiments 腳本執行。worklog 記錄的歷史 pip／localhost 範圍未見相反 evidence；沒有自行建立真實付費 client 或授權物件 |

## 5. 追加要求與 links

| 要求 | 獨立結論 |
| --- | --- |
| R-43-DOC4-1 | README 舊四筆違規已刪除，改為單一 Planner／確定性工具、非百分位保守估計；沒有導航優越性比較 |
| R-43-DOC4-2 | 全文 212 個詞命中均可分類；沒有留給後續 Ticket 的未修正第三類，沒有正面用語違規 |
| R-43-DOC4-3 | README／§10 無 fragment anchor；文字指向 §3、§3.1、§8、§9.7、§10、§11、§12、§13.1、§13.5、§6.2 的標題存在；GitHub anchor rendering 不冒稱已核對 |
| R-44-DOC4-1 | README:5 的候選出發時間來自固定規則，與 `planner/evaluate.py:361` 的每 15 分鐘一致。README／§10 未描述缺油量要 Planner 追問；原有 §4.2 註記與 `planner/form.py:180`、`planner/run.py:585` 是必填／FormBlocked 欄位錯誤 |
| R-45-DOC4-1 | DESIGN:298 在同一 PASS 儲存格加註 ASCII／單位／道路樣式、不檢查的文字數與 PASS 的界線，引用 issue32-qda §4.2；其他字元的保留已用 bytes 核對 |
| R-45-DOC4-2 | DESIGN:280、559 就地說明尚未實作 CLI；`planner/form.py:171` 有欄位、`routing/target_gpx.py:116` 接受參數、`app/mtc_app/form.py:214` 傳 None。追蹤中的 src __main__.py 只有 contracts、ingest；不是可用規劃 CLI |
| R-45-DOC4-3 | DESIGN:1321 的 W-TGPX-TURN 列逐字符合五欄指定內容；第二表只增此一列 |
| R-45-DOC4-4 | worklog §7.3／§8.4、Change Log:1515 記錄這四處；我重算原句保留與區段差異成立 |
| R-45-DOC4-5 | README:86 明寫 demo GPX 是合成、main 尚未讀取目標 GPX、折返輸入未實作；§10 無可用折返 CLI 宣稱。規則 5 未被說成驗證所有數字 |

Markdown link 核對：README 的 `DESIGN.md`（5 處）、`docs/proposal/proposal.pdf`、`docs/proposal/proposal-slides.pptx`、`docs/proposal/source/05-ai-usage.md`、`docs/governance/project-bindings.md` 都是 tracked；`docs/proposal/source/` 有 15 個 tracked 檔案。§10 沒有 Markdown link 或 fragment anchor；它列出的程式、fixture、manifest、設定與 worklog 路徑在查核 HEAD 均追蹤中，worklog 的歷史差異見 C-5。YouTube、aiot-classwork 為兩個保留自 BASE 的 external URLs，未請求。

## 6. H-3、H-2、H-1 與來源交叉核對

### H-3：能力、狀態、示範與用語

README:3 的問題敘述明標為設計，沒有與當前產品能力混淆。README:13 的已實作清單逐項對照 `contracts/validate.py`、`ingest/segments.py`、routing、`pace/table.py:354`、`sources/fuel.py:412`、validator、plan 與 planner，以及各自 phase acceptance；共同的「以合成資料測試」限定符合 CL-DOC-3。Planner 只以腳本化 transport 測試，不能因資料型別、函式或 mock 畫面存在而說真實產品已能執行。

- demo：`app/demo.py:1`、`app/mtc_demo/backend.py:1` 的腳本 transport／synthetic inputs，`texts.py:165` 起的模擬 banner／情境／GPX 提示，與 README Demo 操作文字相符；它不是正式 Demo 的驗收，也不是 AB-1／E1 Lite／E2 結果。
- main：`ProductBackend.readiness`（backend.py:235）永遠回傳缺少元件；`session.py:108` 在讀 form 或呼叫 start_plan 前回傳 NotReady。README:15、65 與 §10 正確說不能規劃。
- Planner live、規則 3 產品判定、G-SRC、KB／vocabulary、Profile 檔、上傳／更新、E2 的狀態與 PLN／VAL／APP／RTE phase acceptance 的 tracked items 及限制一致。PD-5 record §2 沒有授權開發或 Demo 支出；README:99 沒有把模型選定當成 live 可用。
- E1 的 freeze record／manifest 與正式執行是兩件事；文件正確保留 NOT RUN。E2 尚未實作／NOT RUN。C3 的歷史 LLM 半部可引用，但整體不是 PASS；§10 的真實 C3 命令是「本次 NOT RUN」。
- README／§10 的每個執行宣稱分別有 §3 或 HR-10 的具體 evidence；沒有把 BLOCKED／NOT RUN 寫成可用或完成。

用語掃描指令等價於：
`git grep -n -E 'P90|P50|百分位|分位數|警特報|Google|已驗證|驗證過|只留在|不離開本機|只在記憶體|不寫入磁碟|多個 Agent|PASS|完成' 0a2118f -- DESIGN.md README.md`。

逐詞計數 **DESIGN 209、README 3，共 212**（README 是兩行否定句，其中「百分位數」同時命中兩個詞）。逐筆讀取上下文：保留的否定／Won't／Scope Reduction／Should 與有日期歷史；規則與 schema 的字面 PASS；有來源的技術檢查／UI gate；非產品驗證的「完成」用語；AC(2) 指定的步驟標題。沒有正面的 ETA_safe 百分位宣稱、官方警特報誤稱、Google Maps 優越比較、多 Agent 實作宣稱、折返門檻已驗證、檔案只留本機或 Planner 已能真實規劃的說法。§9.3／§9.4 與 §13 依 CL-DOC-1 讀作歷史，沒有當成當前可用能力。

並非只沿用 DOC-4 worklog 的來源表。另以來源 records 核對 §11／§12 的數字及限制：

| 文件位置／主張 | 自行讀取的來源與結果 |
| --- | --- |
| DESIGN:1407 C1 四段百分比與 +6.49% | `checks_routing.md` §5（:75～85），各數字一致 |
| :1408 C2 20.2%、10.2%、−4.7%、−19.1% | `checks_data.md` §3（:70～93），FAIL 與其範圍一致 |
| :1409 C3 | `20261120-c3-smoke.md` §9／§11、PD-5 與 tracked run2 JSON：Sonnet 達標、Haiku 未達 8/9、Opus 未測；`spent_usd=0.257251`。仍是估計，不是帳單或 E1／E2 結果 |
| :1410～1411 C4／C4b | `checks_routing.md` §4／§10：0/5、警告 208、5/5、10 段折線相同；§12 的 80 分鐘限制亦有該 record :179 |
| :1412～1413 G-REG／AQ-1 | `20261120-e1-freeze.md` §9.2／§9.3：−3.7%、16 折、±10% 門檻在試算後；AQ-1 選項 A；並讀 freeze preparation 的 landmarks:null、公開表不進 git 與 FM-6 限制。只核對追蹤紀錄轉錄，未開私有資料重算 |
| §12 stop_ratio／規則 3 的範圍代價 | `review_1_resolution.md:39`、:40、:43 與 `lead_dispositions_resolution.md:21` 支持不多於 326、23.4／4.8、0.7 個百分點、五條參考路線與 2.5 倍等既有數字；未把試算寫成正式結果 |
| §12 規則 5／輸入保護／示範油量 | issue32-qda 的 R-32-DOC-1～3、L4／L8／L9，`validator/rule5.py` 與 `planner/guard.py`；issue42-qda §2.1／§2.3 的示範限制與焦點行為；文字沒有消除已知限制或擴張驗證保證 |

### H-2：隱私

`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' '*.key' 'docs/requirement/*.pdf' 'docs/requirement/*.png'` 只取行數：**0**。沒有列出或探測任何私有目錄。

對 `git diff -U0 5705674..0a2118f -- README.md DESIGN.md` 的新增行掃描：兩個四位以上小數並列的座標樣式 0；本機絕對路徑 0；私有資料子目錄字面 0；key 值樣式 0；憑證環境變數指令 0。初始過寬的「英文字母加冒號加斜線」會把 http／https 的末尾誤算為五筆；檢視後全部是 URL，改用實際本機路徑模式核對為 0。

worklog 的相同掃描詞出現在 §8.7／§11 的詞表說明，不是實際本機路徑或 key；沒有真實 GPX 檔名。README:90～93 用「不進版控」「依設計不送第三方」「送給模型的只有……」，另寫明輸入保護的限制，沒有 files-stay-local 保證。`.gitignore` 排除 GPX／FIT、私有輸出與憑證；synthetic privacy tests 包含 `test_ingest.py:41` 的頭尾裁切、`test_ingest_cli.py:104` 的開檔前 holdout 拒絕、PLN-1 的地址／座標阻擋、PLN-5 的 whitelist／無座標輸入。沒有把測試通過當成真實 GPX 隱私的完備證明。

### H-1：金鑰與支出

README:93、DESIGN:1390 只寫未追蹤 `.env`、專題負責人填入；沒有值、列印指令或把憑證放進 evidence 的做法。本次未讀憑證、未設定或輸出其值，未自行建立 Anthropic client、AnthropicTransport、SpendAuthorization 或 ValhallaClient，沒有 paid call。付費 cap／endpoint 實作未變，也未啟動真實傳輸路徑；本票不宣稱那些產品路徑已由這次 health 驗證。

## 7. Executor concerns 與 DA routing

| Concern | Reviewer 判定與 disposition／owner |
| --- | --- |
| C-1：「已驗證的步驟」與 H 類分類 | **契約內**。AC(2) 明文要求該標題；ST-8 禁止的對象是產品、實驗、啟發式門檻。DESIGN:1330 限定為記錄中的命令，:1332 為標題，:1515 為 Change Log 引用。worklog 的 H 是可追溯的說明類別，不是未分類命中或正面產品驗證；無需改名或增訂需求 |
| C-2：smoke --self-test NOT RUN | **契約內**。HR-8 是可選且附條件；派工禁止 experiments 腳本，故依 HR-8 最後一句移至 HR-9，標 NOT RUN；README 未列。Orchestrator 知悉，沒有要求另跑 |
| C-3：外部連結 NOT VERIFIED | **DA routing signal RS46-01**，精確問題如下。保留 baseline 連結本身符合 AC(1)，但我不代替 DA 裁定字面 AC(5) 的例外 |
| C-4：pip wheel 快取 | **契約內**。新 venv 與 pip 全域 wheel 快取不同；沒有 requirement 要清除快取或每個 wheel 重新下載。歷史 PyPI 可用性的記錄有版本解析及 no-cache 索引；不以現在的套件存在證明當時 PyPI 成功。無需新增工作 |
| C-5：implementation 與 worklog 分 commit | **契約內**。正式 worklog 在後續 record-only commit，受審文件未變，符合 P7；§10 是 inline record 路徑，最終查核 HEAD 該檔追蹤中。沒有把 worklog 說成已在 0a2118f tree 裡 |
| C-6：Mermaid／anchor／browser | **契約內，NOT VERIFIED 範圍保留**。不使用未核對 anchors；AF-3／§8.2 已容許 rendering NV。health 與 AppTest 不等於瀏覽器顯示。沒有要求本票新增瀏覽器或圖片 evidence |
| C-7：其他人的 run record 修改 | **契約內，Orchestrator 資訊**。本票 implementation diff 只兩份文件，worklog commit 只 worklog；後續其他記錄的 commit 已分清，沒有證據顯示 Executor stage 或改了 run record。不把未知的歷史工作目錄狀態當成缺陷 |

**RS46-01（required authority＝Design Authority；不是 finding，不指定 severity）。** Issue #46／SPEC-DOC §6.4 AC(5) 說「每一個連結與錨點都指向追蹤中的檔案或存在的標題」；同一 AC(1) 明文要求保留 YouTube，§4.3 又不允許對 YouTube／GitHub 發請求。精確問題是：**AC(5) 是否只對 repo 內 destinations／anchors 要求 tracked-file／heading 證據，而保留自 BASE 的兩個 external URLs 以 NOT VERIFIED 記錄即可？若另要求外部可用性 evidence，應由哪一項具相應網路範圍的工作取得？** 本 reviewer 未發出外部請求，未刪除必要連結，也未自行新增例外。此問題是契約適用範圍，不是 implementation blocking；Orchestrator 在 P6／Spec 後續處理時應取得 DA determination。

## 8. NOT VERIFIED／NOT RUN 與後續 authority

| ID | 未驗證／未執行項目與原因 | Required authority／owner |
| --- | --- | --- |
| NV46-BIND | 本次 reviewer 全程 runtime model／effort／sandbox 與 binding；本 worktree 沒有 dispatcher 的 return 後核對 | dispatcher／Orchestrator，回填 Run 6 事件 36 的結果；不要求 acceptor 另提供 |
| NV46-INSTALL | 歷史 fresh checkout／新 venv／PyPI 安裝、pip 快取／額外 netguard raw log 與 checkout 清除不能在此 worktree 直接重現；只核對詳細 tracked record、版本、程式與本次下游執行，沒有對外網路或存取其暫存位置 | Orchestrator 保管原 evidence；若需要新增允許範圍，由 Orchestrator／DA 決定；不是要求本次對外連網 |
| NV46-EXT | 兩個外部連結的可用性與內容；禁網，且來源在 worktree 外 | DA：RS46-01；公開／發布仍為 acceptor（RB-1、RB-2） |
| NV46-RENDER | GitHub Mermaid、anchor 的實際生成／顯示，及本次瀏覽器互動；未開 browser，也未新增圖片 | 已屬 SPEC-DOC §8.2 排除／NV；後續需要時由 DA／acceptor 指定相應工作 |
| NV46-PRIVATE | 真實 GPX／Profile、holdout 的實際隔離歷史、C1／C2／G-REG／AQ-1 從私有原始資料重現，以及真實道路／折返／投影／涵蓋率表現 | **acceptor（RB-7 逐路徑授權）**；本次不取得、不探測，也不以既有彙總紀錄冒稱我已重算 |
| NV46-LIVE | 產品中真實 Planner、真實來源／路線、E1 Lite／E2 正式執行及 C3 paid call，本次均 NOT RUN；模擬畫面／health 不能證明 | acceptor（憑證、支出、私有資料、正式執行）與之後 DA derivation |
| NV46-ENV | 其他作業系統、Python 版本與其他 browser | DA／之後相應驗證工作；文件目前正確標 NV |
| NV46-EGRESS | 本次 server 的封包層外送監測未執行；只核對 localhost bind、gatherUsageStats=false 與 source/mock 路徑，不宣稱做過封包監控 | 後續若需要由 DA 定義；本票未要求新增監測 tooling |

本 record 只關閉 DOC-4 Ticket 層的 R1 內容審查，不是 SPEC-DOC SIA、phase acceptance、任何 AB 的 PASS、OC-1 completion 或 release authorization。後續 SIA、DA determination／phase acceptance、P8 worklog 更新與 dispatcher binding 核對仍由相應角色完成；Q-ACC-DOC-1、W-DOC-FINAL、W-TGPX-TURN 的產品實作與其他排除項目不記為已完成。

本次只新增這一份 audit record；受審 implementation、測試、契約、worklog 與其他 records 均未修改，沒有 stage 或 commit。

Verdict: PASS


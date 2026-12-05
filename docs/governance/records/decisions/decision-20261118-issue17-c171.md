# Decision record — C-17-1：凍結清單中各檔案 SHA-256 的換行正規化與核對方式（CL-E1-1）；C-17-2 的引用更正（CL-E1-2、CL-E1-3）；C-17-3 的確認

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261118-issue17-c171`（v1） |
| 日期 | 2026-11-18 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record 第 6 節事件 4）。問題來自 #17（SPEC-E1 E1-1）Executor 的 return `DONE_WITH_CONCERNS`：worklog `docs/governance/records/worklog/issue-17.md` 第 7 節 C-17-1、C-17-2、C-17-3。#17 的 R1 由 primary reviewer 另外進行；**本 record 不審查 #17**，只裁決契約問題 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）的 clarifications **CL-E1-1～CL-E1-3**，治理 §5.3 第 2 類。同日以帶日期的一節（第 13 節）追加到 `derivation-spec-e1.md`，該節只摘要並指向本 record；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `b6a66a9fe3d7e965277d0ef192f83dc447c8606c`；#17 的 implementation subject `17809df`（之後只有 record-only commit）；寫作前 `git status` 乾淨 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5（E-DA）、§3.4、§3.6、§5.3；Bindings m3 第 2.6 節（RB-7）、第 3.2 節（E-DA）、第 7 節；`derivation-spec-e1.md` 第 4.1.2 節（AQ-2、AQ-3）、第 4.2 節（RE-1）、第 4.3 節（FM-1～FM-8）、第 4.4 節（IS-5、DD-E1-3、DD-E1-5、DD-E1-6）、第 5 節（G-11）、第 6.1～6.3、6.6、6.7 節（E1-1、E1-2、E1-3、E1-6、E1-7 的 AC）、第 9 節 A-6 |

## 1. 讀過的證據與執行的探測

讀過：Bindings m3（第 0～7 節）；治理本文 §1.2、§2.4、§2.5、§3.4、§3.6、§5.3；`derivation-spec-e1.md` 全文；worklog `issue-17.md` 全文；run record `run-20261118-oc1-run3.md` 全文；`experiments/e1_lite/ANALYSIS_PLAN.md` 全文；`tests/test_e1_analysis_plan.py` 第 1～240 行（它如何解析 SPEC-E1：`| AP-`、`| RE-` 開頭的列、4.1.1 節標題、`凍結之後（M4` 開頭的段落）；`src/moto_copilot/pace/table.py` 第 240～285 行（`create_pace_table` 的寫檔方式）；`src/moto_copilot/ingest/__main__.py` 第 236～256 行；`src/moto_copilot/routing/` 中 SHA-256 與寫檔的出現處（`store.py` 以 `"xb"` 寫入、以原始位元組核對 `FrozenEntry.sha256`）；`.gitignore`。`.gitattributes` 不存在。

執行（不讀 GPX、不讀 `data/`、不需金鑰、不連網；探測以 stdin 執行，只寫入 session scratchpad 並刪除，沒有寫入 repo）：

| 指令／探測 | 結果 |
| --- | --- |
| `git config --get core.autocrlf` | `true` |
| `git ls-files --eol`（計畫檔、SPEC-E1 record） | 計畫檔 `i/lf w/lf`；`derivation-spec-e1.md` `i/lf w/crlf`：同一個 repo 的已追蹤文字檔在工作目錄已有 CRLF，問題不是假設 |
| `git show 17809df:experiments/e1_lite/ANALYSIS_PLAN.md \| sha256sum` | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf` |
| 計畫檔工作目錄原始位元組、CRLF→LF 後、改成 CRLF 的變體、該變體 CRLF→LF 後的 SHA-256 | 原始 `1465dbee…a79cf`（工作目錄沒有 CR）；正規化後 `1465dbee…a79cf`；CRLF 變體 `a4762351b7b237978d104c0df2ca8da6c728b2dcabf287658fc3cb72c062e9c4`；變體正規化後 `1465dbee…a79cf`。原始位元組的雜湊依 checkout 而變，正規化後的雜湊不變，且等於 git blob 的雜湊 |
| `json.dumps({"a": "x\r\ny"}, indent=2)` | `'{\n  "a": "x\\r\\ny"\n}'`，不含 CR：`json` 產生的 JSON 中，字串內的 CR 一律跳脫，原始的 CR 只可能是 token 之間的空白 |
| 在 scratchpad 以 `Path.open("x", encoding="utf-8")` 寫入 `'{\n  "a": 1\n}\n'` 再讀回位元組 | `b'{\r\n  "a": 1\r\n}\r\n'`：Windows 上文字模式會把 LF 換成 CRLF，`pace.create_pace_table` 寫出的研究用配速表就是這樣 |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（HEAD `b6a66a9`，寫本 record 之前） | `2307 passed`，exit 0 |
| 同上（寫完本 record 並追加 `derivation-spec-e1.md` 第 13 節之後） | 見第 8 節 |

## 2. C-17-1：凍結清單中各檔案 SHA-256 的換行正規化與核對（CL-E1-1）

### 2.1 問題

FM-6 只對 `code.files` 規定「CRLF 換成 LF 之後的位元組」；FM-8 第 (2) 項對研究用配速表與衍生路段表寫「位元組的 SHA-256」；FM-8 第 (5) 項「計畫檔與程式指紋相同」、IS-5「凍結清單檔案的 SHA-256」、AP-12「凍結清單的 SHA-256」、`landmarks.sha256`（FM-3）都沒有寫明換行的處理。本 repo `core.autocrlf=true`：已追蹤的文字檔在 checkout 時可能是 LF 或 CRLF（第 1 節的探測），原始位元組的雜湊會因 checkout 而不同；凍結清單本身也會進版控（FM-1）。這是 SPEC-E1 沒有寫定、E1-2、E1-3 實作時必須猜測的 identity 語義（治理 §3.6 第 2 點），屬 DA。

### 2.2 裁決

**判準：檔案會不會經過 git。** `core.autocrlf` 只改變 git 管理的檔案。已追蹤或依契約會進版控的文字檔，它的「內容」以 git blob 的換行為準，以正規化後的位元組計算；依契約不進版控的檔案，沒有任何程序會改寫它的換行，以原始位元組計算（較嚴格）。

**兩種算法（名稱固定）。**

- **規則 T（`crlf-to-lf`）**：SHA-256（把檔案位元組中每一個 `CR LF`（`0x0D 0x0A`）換成 `LF`（`0x0A`）之後的位元組）。在位元組上由左到右、不重疊地替換一次（Python 的 `data.replace(b"\r\n", b"\n")`），**不重複替換到不動點**；不解碼、不去除 BOM、不改單獨的 `CR`、不增刪檔尾換行、不作 Unicode 正規化。與 FM-6 已寫定的算法相同，名稱就是 FM-3 `code.normalization` 的值。
- **規則 B（原始位元組）**：SHA-256（檔案的原始位元組）。

**各檔案適用的規則。**

| 凍結清單或結果中的雜湊 | 檔案 | 是否經過 git | 規則 |
| --- | --- | --- | --- |
| `code.files` 的每一項 | FM-6 範圍內的 `.py` | 已追蹤 | **T**（FM-6 原文，不變） |
| `analysis_plans.e1.sha256` | 計畫檔（`analysis_plans.e1.path`，例如 `experiments/e1_lite/ANALYSIS_PLAN.md`） | 已追蹤 | **T**（本 record 寫定） |
| 凍結清單檔案自己的 SHA-256（IS-5 封存資料記錄的值、E1-7 `report` 核對的值、AP-12 結果中列出的值） | `experiments/freeze/<manifest_id>.json`（或測試暫存目錄中的合成清單） | 已追蹤（FM-1） | **T**（本 record 寫定）。凍結清單不記錄自己的雜湊；這個值記在封存資料與結果中 |
| `research_pace.sha256` | `research-NN.json` | 預設不進版控（第 5 節 G-11、A-6） | **B**（FM-8 第 (2) 項原文，不變） |
| `derived_segments.sha256` | 公開版衍生路段表 | 預設不進版控（同上） | **B**（同上） |
| `landmarks.sha256`（非 `null` 時） | 地標檔 | 預設不進版控（RE-1） | **B**（本 record 寫定） |
| 封存檔的 SHA-256（IS-5、E1-7） | `e1-holdout-archive/1` 檔 | 依契約永不進版控（含保留行程的衍生資料） | **B**（本 record 寫定） |
| 幾何檔的 SHA-256（E1-7 `pace-geometry` → `report`） | 版控外的幾何檔 | 依契約永不進版控 | **B**（本 record 寫定） |
| `route_snapshots[*].sha256` | 路線快照 | — | **B**：SPEC-R1 的 `FrozenEntry` 語義（核對位元組的 SHA-256），本 record 不改；E1 不使用這一段（FM-7、DD-E1-3） |

**為什麼規則 T 不會讓竄改漏網。** 規則 T 只把「CRLF 與 LF 的差別」視為相同；內容中任何其他位元組（含插入單獨的 `CR`）改變都會改變雜湊。對 Markdown 與 Python，換行的差別不是內容；對 `json` 產生的凍結清單，原始的 CR 只可能是 token 之間的空白（第 1 節的探測），兩種換行解析出相同的物件。

**為什麼不改用 `.gitattributes`。** 以 `eol=lf` 或 `-text` 固定 checkout 的換行也能達到穩定的雜湊，但它要新增 repo 設定、處理既有 checkout 的重新正規化，而且不在任何 Ticket 的範圍；FM-6 已選擇在程式中正規化，凍結清單的已追蹤檔案沿用同一做法即可，不需要新的 tooling。兩種做法對任何 gate、AC 或 accepted 語義的後果相同，不構成 E-DA/D1。

**規則 B 的檔案日後若進版控。** acceptor 若依 A-6、RB-7(3) 授權把研究用配速表、公開版衍生路段表或地標檔放進版控，`core.autocrlf=true` 會改寫它們的換行（Windows 上 `create_pace_table` 以文字模式寫出 CRLF；commit 後的 blob 是 LF；在其他平台 checkout 是 LF），規則 B 的核對就會失敗。因此：**把這些檔案加入版控的同一個 commit，必須同時在 `.gitattributes` 對這些確切路徑設定 `-text`**（不轉換換行），使 checkout 的位元組等於凍結時的位元組；這屬 W-E1-FREEZE（第 5 節 G-11）的工作，在該 commit 之前由 Orchestrator 派 DA 核對。這一句不授權任何檔案進版控。

**E1 新寫的檔案的換行。** E1-2、E1-3、E1-5、E1-6、E1-7 新增的程式自己寫出的每一個檔案（凍結清單、公開版衍生路段表、封存檔、幾何檔、公開結果表 JSON 與 Markdown、逐趟明細），都以 UTF-8、**只用 LF**寫出（`newline="\n"` 或以位元組寫入），不使用平台的換行轉換。這使寫出時規則 B 與規則 T 的值相同、凍結清單 commit 後 `git show <commit>:<path> | sha256sum` 就等於規則 T 的值，也使 E1-7 AC(3) 的「位元組相同」不依平台而變。既有模組寫出的檔案（`pace.create_pace_table` 的 `research-NN.json`）不在本要求內，也不修改既有模組；它的雜湊依規則 B，由 E1-3 在寫出後讀回計算。

**核對的做法。**

1. 凍結用的腳本（E1-3）在寫出全部檔案之後，以 E1-2 的函式依上表的規則計算每一個雜湊寫入凍結清單（`research_pace`、`derived_segments` 讀回已寫出的檔案計算），再以同一組函式自我核對。
2. 每一個核對點（FM-8 的五項、IS-2、IS-5、E1-7 `report`）**都呼叫 E1-2 的同一組函式**，不各自實作雜湊；規則依上表的欄位固定，不由呼叫者或命令列參數選擇，也不在凍結清單中另設欄位（FM-2、FM-3 的封閉鍵集合不變；`code.normalization` 仍固定為 `crlf-to-lf`）。
3. 計畫檔：以呼叫者提供的 repo 根目錄解析 `analysis_plans.e1.path`（FM-4 的相對路徑），必須是存在的一般檔案，規則 T 的雜湊相同。
4. 任何一項不符：依 FM-8 拋出例外、不產生部分結果、不回退（FM-8 原文）。
5. **「任一位元組」的讀法。** E1-2 AC(6) 的「計畫檔改變」、E1-7 AC(2) 的「計畫檔、程式指紋範圍內的任一檔案、凍結清單的任一位元組」，對規則 T 的檔案指的是**改變正規化後內容的位元組**：只把 LF 換成 CRLF（或反之）不算竄改，必須通過；其他任何位元組的改變都必須停止。對規則 B 的檔案（研究用配速表、衍生路段表、地標檔、幾何檔、封存檔），任一位元組（含換行）的改變都必須停止。這與 E1-2 AC(7) 對程式指紋已寫定的語義一致，沒有放寬 FM-8 對規則 B 檔案的要求。

**`E1-AP-v1` 在真實凍結時的值。** 計畫 `E1-AP-v1`（commit `17809df` 的內容）的 `analysis_plans.e1.sha256` 依規則 T 是 `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，在 LF 與 CRLF 的 checkout 上都相同，等於 `git show 17809df:experiments/e1_lite/ANALYSIS_PLAN.md | sha256sum`。真實的凍結清單（G-11）仍是 BLOCKED（acceptor，RB-7）；本句只是供核對的值，不是凍結條件已完成。

### 2.3 對各 Ticket 的具體要求

以下是 SPEC-E1 v1 的 clarification，與各 Ticket 的 AC 一併適用（Issue 內文是建立時的快照，不含本節；見第 6 節）。

**E1-2（#18，`contracts/freeze_manifest.py`）**

- R-18-1：提供兩個公開的雜湊函式（名稱屬 HOW），一個依規則 T、一個依規則 B，算法依第 2.2 節；FM-6 的程式指紋使用規則 T 的函式。
- R-18-2：核對函式依第 2.2 節的表固定使用規則：計畫檔與凍結清單檔案用 T；研究用配速表、衍生路段表與（提供時的）地標檔用 B。規則不是參數。另提供以規則 T 計算「凍結清單檔案自己的 SHA-256」並與期望值比對的核對函式，供 E1-6、E1-7 使用。
- R-18-3（測試，補充 AC(6)、AC(7)）：(a) 同一份合成計畫以 LF 與 CRLF 存放都通過核對，雜湊等於 LF 內容的 SHA-256；改變計畫中一個非換行的位元組時拋出例外；插入一個單獨的 `CR` 時拋出例外。(b) 研究用配速表或衍生路段表的內容只把 LF 換成 CRLF 時**拋出例外**（證明規則 B 沒有被誤用為規則 T）。(c) 規則 T 的函式對 `b"a\r\r\nb"` 的結果等於 SHA-256(`b"a\r\nb"`)（只替換一次，不重複到不動點）。(d) 凍結清單檔案以 LF 與 CRLF 存放時，自身雜湊的核對都通過。
- R-18-4：寫入一次的函式以 UTF-8、只用 LF 寫出（第 2.2 節）；測試證明寫出的位元組不含 `CR`。

**E1-3（#19，`experiments/e1_lite/freeze.py`）**

- R-19-1：`analysis_plans.e1.sha256` 以 E1-2 的規則 T 函式計算；`research_pace.sha256`、`derived_segments.sha256`、`landmarks.sha256` 讀回已寫出（或呼叫者提供）的檔案、以規則 B 函式計算。不自行實作雜湊。
- R-19-2：公開版衍生路段表與凍結清單以 UTF-8、只用 LF 寫出（以「不存在才建立」，DD-E1-5）；`research-NN.json` 仍由 `pace.create_pace_table` 寫出，不修改 `pace`。
- R-19-3（測試，補充 AC(1)）：(a) 以 LF 與 CRLF 存放的同一份合成計畫，產生的凍結清單中 `analysis_plans.e1.sha256` 相同，而且等於 LF 內容的 SHA-256。(b) 寫出的凍結清單與公開版衍生路段表的位元組不含 `CR`。(c) 自我核對在凍結清單以 CRLF 重新存放後仍通過（以測試暫存目錄中的副本證明，不改寫輸出檔）。

**E1-6（#22，`experiments/e1_lite/holdout_eval.py`）**

- R-22-1：IS-5 封存資料中「凍結清單檔案的 SHA-256」以 E1-2 的規則 T 函式計算；封存檔以 UTF-8、只用 LF 寫出；腳本印出的封存檔 SHA-256 依規則 B。
- R-22-2：使用地標檔時，在開啟任何 GPX 之前核對：凍結清單的 `landmarks` 是 `null` 時不接受地標檔（只接受明確的「沒有地標檔」）；非 `null` 時地標檔存在、規則 B 的雜湊相同。不符依 IS-2 拒絕，GPX 開啟次數為 0。這是 FM-8「任何一項不符就停止」與 DD-E1-3「凍結的是 RE-1～RE-9 的規則與地標檔」對地標檔的直接適用，不是新的檢查項目類別。
- R-22-3（測試，補充 AC(1)、AC(2)）：凍結清單以 CRLF 重新存放時 IS-2 仍通過，封存資料記錄的雜湊與 LF 存放時相同；地標檔一個位元組改變、或凍結清單是 `null` 卻提供地標檔時，在開啟任何 GPX 之前拒絕。

**E1-7（#23，`experiments/e1_lite/run_e1.py`）**

- R-23-1：凡是記錄或比對凍結清單檔案自身雜湊的地方（封存檔記錄的值，以及 E1-7 自己在幾何檔或結果中記錄的值；在哪裡記錄屬 HOW）都依規則 T；計畫與程式指紋依規則 T（經 FM-8）；研究用配速表與衍生路段表依規則 B（經 FM-8）；幾何檔與封存檔依規則 B。全部經 E1-2 的函式。`pace-geometry` 使用地標檔時依 R-22-2 核對。
- R-23-2：公開結果表（JSON、Markdown）、逐趟明細、幾何檔以 UTF-8、只用 LF 寫出。結果中列出的凍結清單 SHA-256 是規則 T 的值。
- R-23-3（測試，補充 AC(2)、AC(3)）：AC(2) 的竄改案例對規則 T 的檔案改變非換行的位元組；另有一個案例把計畫檔、一個程式指紋範圍內的檔案與凍結清單改存為 CRLF，`report` 照常產生輸出，且公開結果表的位元組與 LF 存放時相同。幾何檔或封存檔只把 LF 換成 CRLF 時 `report` 停止。

**E1-1（#17）**：不需要修改（計畫檔沒有雜湊的計算）。**E1-4（#20）、E1-5（#21）**：沒有影響（純函式，不讀寫檔案）。

## 3. C-17-2：SPEC-E1 兩處引用的更正（CL-E1-2、CL-E1-3）

**確認 Executor 的觀察，兩處都是引用錯誤，更正不改語義。**

- **CL-E1-2（RE-1）。** RE-1 的「地標檔……的 SHA-256 與採用的清單範圍……記入凍結清單（FM-4）」應讀作「記入凍結清單的 `landmarks` 段（FM-3：`{"file", "sha256", "list_basis"}`；欄位的格式規則依 FM-4）」。依據：記錄的內容（`file`、`sha256`、`list_basis` 的兩個值）由 FM-3 定義；FM-4 規定 `file` 與 SHA-256 的格式，對這一段同樣適用。條件與數值沒有改變。
- **CL-E1-3（AQ-2）。** AQ-2 的「屬第 5.3 節的 contract change」應讀作「屬**治理 §5.3** 的 contract change（第 1 類：改變 accepted 語義，須經 acceptor）」。SPEC-E1 沒有第 5.3 節。依據：被排除行程的歸屬是 CR-01 §13 的已接受選取規則與 acceptor 的資料範圍裁決（AQ-2 自己的「為什麼不是 DA 的決定」欄），凍結後改變它就是改變 accepted 語義；治理 §5.3 是唯一定義 contract change 的條文。

**E1-1（#17）的計畫檔不需要修改。** 理由：

1. 計畫 RE-1 逐字轉寫 SPEC-E1 RE-1 的「（FM-4）」，計畫第 0 節寫明「文中的 FM-\* … 是 SPEC-E1 的 ID」，所以它的意義由 SPEC-E1（含本 clarification）決定。SPEC-E1 RE-1 的原文依規定不改，`tests/test_e1_analysis_plan.py` 以 RE-1 原文作為逐字轉寫的 oracle；**#17 不得為 CL-E1-2 修改計畫 RE-1 的轉寫**，否則計畫會偏離 SPEC-E1 原文、需要新增一項編輯處理，得不到任何語義上的好處。
2. 計畫 AQ-2 的「屬 contract change（SPEC-E1 第 4.1.2 節 AQ-2）」沒有引用不存在的節，指向的 AQ-2 現在由 CL-E1-3 解讀，意義正確。
3. 計畫依 AP-13 以 `E1-AP-v1` 識別；為不改語義的引用更正而修改計畫沒有必要，也不應觸發新版本。

## 4. C-17-3：RE-1 私有路徑以描述取代、省略決定日期的解讀

**確認：符合 SPEC-E1 §6.1 的 AC(1) 與 AC(3)。**

- **AC(3) 的字面與目的都要求這樣做。** AC(3) 列出「不含任何 `trip_id`、座標（地標座標也不列）、日期時間（寫定日期除外）、私有檔名或路徑」。`data/private/cr01/routing_c1_candidates.json` 是私有路徑；SPEC-E1 依據欄與 AQ 中的決定日期、第 5 節的「12/5」都是日期。AC(3) 只有「寫定日期」一個例外，Executor 採取字面讀法，比只排除騎乘日期的讀法更嚴格，沒有遺漏任何 AC(3) 的要求。
- **AC(1) 沒有因此受損。** AC(1) 要求每一項都出現、「數值與條件」與 SPEC-E1 相同。RE-1 的條件（acceptor 依 AQ-3 授權時，另加 C1 的候選地標名稱）與兩個清單範圍值（`public12`、`public12+c1`）原樣保留，私有清單的位置可經「它的位置見 SPEC-E1 RE-1」追溯；被省略的日期都不是計畫的數值或條件——它們標示決定的出處（例如 AQ-1 的指示日期，計畫改以 `DESIGN.md` §6.2 與「acceptor 先前指示的」辨識同一個指示），出處可經 SPEC-E1 同一 ID 追溯。「不是 12/5 的條件」改寫為「不是凍結本身的條件」，指的是同一組條件（SPEC-E1 第 5 節標題「12/5 Gate 的條件清單」即凍結的條件），意義不變。
- 編輯處理是封閉清單（測試 `EDITORIAL_SUBSTITUTIONS`），計畫第 0 節公開寫明三種處理，沒有隱藏的改寫。

範圍說明：本確認只涵蓋 C-17-3 所指的兩種處理（D-17-2 (2) 與 D-17-3 中日期與「12/5」的部分）。worklog 的其他決定（D-17-1、D-17-4～D-17-8）與 #17 是否符合 AC，由 R1 依 Issue #17 審查，本 record 不作結論。

## 5. 是否改變 accepted 語義；boundary；escalation

- **是否改變 accepted 語義：否。** CL-E1-1 寫定 SPEC-E1 沒有寫定的雜湊 identity 與核對方式（FM-8 第 (5) 項、IS-5、AP-12、`landmarks`），並把 FM-6 已選定的算法延伸到同樣經過 git 的已追蹤檔案；FM-8 第 (2) 項對研究用配速表與衍生路段表的原始位元組要求不變；E1 新寫檔案只用 LF、地標檔的核對、「任一位元組」的讀法都是 SPEC-E1 自身設計（FM-6、FM-8、DD-E1-3、E1-2 AC(7)）的一致化，沒有新增 Must、改變 OC-1 的 intent、scope、constraints 或 acceptance semantics。CL-E1-2、CL-E1-3 只更正引用。治理 §5.3 第 2 類，不需要 acceptor。
- **Boundary：在 OC-1 boundary 內。** 全部屬 OC-1 §2.1 第 5 項的「凍結清單與分析計畫」，只影響已 derive 的 E1-2、E1-3、E1-6、E1-7；不涉及私有資料、網路或付費。
- **需要 acceptor 的事項：沒有新增。** 第 2.2 節「規則 B 的檔案日後若進版控」只說明 A-6（既有、acceptor）一旦授權時的技術條件，不是新的請求。
- **Escalation：沒有。** E-DA/D1 不成立：程式中正規化與 `.gitattributes` 兩種做法對 gate、AC 與 accepted 語義的後果相同，現有證據（FM-6 的先例、autocrlf 的探測、JSON 的空白性質）足以裁決。E-DA/D2 不成立：本 DA 先前沒有就此問題作過被 FA ruling 或 Reviewer finding 推翻或爭議的決定。

## 6. 受影響的 work items 與 evidence

| Work item | 影響 | 需要的動作（owner） |
| --- | --- | --- |
| #17 E1-1 | 計畫檔與測試都不需要修改（第 3 節）；R1 的 subject `17809df` 不變。本 record 在 `derivation-spec-e1.md` 追加的第 13 節不含 `| AP-`、`| RE-` 開頭的列、4.1.1 節標題或 `凍結之後（M4` 開頭的段落，`tests/test_e1_analysis_plan.py` 照常通過（第 8 節） | R1 照常進行；R1 的契約引用可加入本 record（Orchestrator） |
| #18 E1-2、#19 E1-3、#22 E1-6、#23 E1-7 | 第 2.3 節的 R-18-\*、R-19-\*、R-22-\*、R-23-\* 適用 | 派工 Executor 與 Reviewer 時，把本 record 與 `derivation-spec-e1.md` 第 13 節列為契約引用（Orchestrator）；建議在這四個 Issue 加一則指向本 record 的留言（Orchestrator 依 OC-1 §4.1 D-3 決定；不是 acceptor 事項） |
| #20 E1-4、#21 E1-5 | 沒有影響 | — |
| SPEC-E1 SIA | SE1-AC2（端到端）、SE1-AC4（一致性）應包含 CL-E1-1：所有核對點使用 E1-2 的同一組函式、規則依第 2.2 節的表 | SIA reviewer 的範圍引用本 record（Orchestrator） |
| W-E1-FREEZE（第 5 節 G-11，BLOCKED） | `E1-AP-v1` 的規則 T 值是 `1465dbee…a79cf`；若 A-6 授權規則 B 的檔案進版控，同一 commit 須設定 `-text`（第 2.2 節） | acceptor（RB-7、A-6）；該 commit 前派 DA 核對（Orchestrator） |
| G-E2 | 之後加入凍結清單的 E2 檔案，依第 2.2 節的判準（經不經過 git）選擇規則 T 或 B，並在 G-E2 的 Spec 寫明 | DA（G-E2 derivation） |

既有 evidence：#17 的 pytest 與突變檢查不受影響；沒有任何已結案 Ticket 依賴被更正的內容。

## 7. 新增與修改的檔案

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261118-issue17-c171.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在檔尾追加第 13 節「Clarifications（2026-11-18）」：CL-E1-1～CL-E1-3 的摘要與指向本 record；既有文字沒有改動 |

兩個檔案的 SHA-256 記在 Orchestrator 的 run record（本 record 不能包含自己的雜湊）。沒有 commit。

## 8. 執行紀錄

寫完兩個檔案之後：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `2307 passed`，exit 0（含 `tests/test_e1_analysis_plan.py` 的 63 個案例）。`git diff --stat` 只有 `derivation-spec-e1.md` 的追加；新檔一個。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀私人 GPX、保留行程、`.env` 或任何憑證，沒有使用 `git status --ignored`，沒有執行 `experiments/` 下任何腳本（只讀 `experiments/e1_lite/ANALYSIS_PLAN.md`）；沒有呼叫 GitHub，沒有網路請求；沒有修改實作、測試、worklog、`DESIGN.md` 或 `docs/spec/`；沒有派工任何 subagent；沒有 commit。

Decision: CL-E1-1 — 已追蹤或會進版控的檔案（程式、計畫、凍結清單本身）以規則 T（`crlf-to-lf`）計算 SHA-256，依契約不進版控的檔案（研究用配速表、衍生路段表、地標檔、封存檔、幾何檔）與路線快照以原始位元組；所有核對點使用 E1-2 的同一組函式；E1 新寫的檔案只用 LF。CL-E1-2、CL-E1-3 更正引用，#17 不需要修改。C-17-3 的解讀符合 AC(1)、AC(3)。不改變 accepted 語義；在 OC-1 boundary 內；不需要 acceptor；沒有 escalation。

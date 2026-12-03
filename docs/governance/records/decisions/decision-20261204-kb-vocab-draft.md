# Decision record — W-KB-VOCAB：產品詞彙表 v1 的新增公路草擬清單（交 acceptor 逐項審核）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-kb-vocab-draft`（2026-12-04） |
| Work item | **W-KB-VOCAB**（L2，Lightweight；`derivation-spec-kb.md` §7） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record `run-20261127-oc1-run7.md` 事件 384） |
| 依據 | acceptor **D-48**（Q-KB-1 (A)）、**D-5**（Agents 草擬、acceptor 逐項刪改）、**D-23**（E2 的公開路線與地標）、D-49（新地標的座標查詢只查經 acceptor 審核的公開地標，最多 10 個請求）、D-40（Q-KB-2 的主機與 GET 規則）、D-44（R-3 可以放掉）、D-31（規則 3 每條路線只支援一個縣市）；`derivation-spec-kb.md` DD-KB-4、§7 W-KB-VOCAB、§11 Q-KB-1、§15 CL-KB-2；`derivation-spec-conf.md` DD-CONF-7、§16 CL-CONF-2、TI-KB-ANCHOR |
| 讀過的證據 | `experiments/e2/bank/E2-VOCAB-v1.json`（只讀）；`src/moto_copilot/kb/vocabulary.py`；`src/moto_copilot/planner/profile.py`（`PlaceOption`、`PlaceVocabulary`、`FIXED_OPTION_TEXTS`）；`src/moto_copilot/plan/texts.py` 的 `TX_OPT_*`；`DESIGN.md` 中「詞彙表」的段落（FR1、§5 資料表、§7）；`decision-20261117-high-risk-categories.md`。沒有讀取、列出或搜尋 `data/` 或 `.env`，沒有連網，沒有執行任何腳本 |
| **結論** | 草擬 **5 項**新增公路（V-1～V-5），每項含一條公開公路與一個入口地標；與 D-23 的三條公路合計，acceptor 接受 2～5 項時為 **5～8 條**，達到 FR1「先 5–8 條」。清單**只依公開常識**，名稱與入口地標的位置都**沒有查證**（第 5 節）。未經 acceptor 逐項接受的項目不進詞彙表（D-5、D-48）。`sources` 的寫法需要 acceptor 決定（Q-VOC-2）。在 OC-1 boundary 內，不改變 accepted 語義，沒有 escalation |

## 1. 依據的契約條款

- D-48：「產品詞彙表 v1 包含 D-23 已接受的三條公路與六個地標，加上 DA 草擬的 2～5 條公開公路；L2 產出後送 acceptor 逐項刪改，未經 acceptor 逐項接受的項目不進詞彙表」。
- D-5：「DA 依公開知識草擬常見重機路線的公路與公開地標清單，acceptor 逐項刪改後接受；座標由授權的網路查詢取得」。
- `DESIGN.md` FR1：「公路與地標限於公路與地標詞彙表（先 5–8 條）」；§5 資料表的詞彙表列：「人工整理並附出處，先 5–8 條，以騎過的路為主」。DA 不知道、也不應推導騎士騎過哪些路（那需要私有資料，RB-7）；這個取捨由 acceptor 在逐項審核時自行決定，**不需要在紀錄中寫出理由**。
- DD-KB-4：詞彙表檔 `{"format": "moto-vocabulary/1", "vocabulary_version", "sources", "options"}`，`option` 的鍵與值和 `E2-VOCAB-v1.json` 相同，**不含座標**；`sources` 1～10 筆，每筆 `{"name", "url", "retrieved"}`，`url` 以 `https://` 開頭，`retrieved` 是 `YYYY-MM-DD`（`kb/vocabulary.py` 的 `VocabularySource`）。

## 2. Boundary determination

1. **在 OC-1 boundary 內。** 清單的組成與數量由 D-48 決定；本 record 只提出候選內容，不新增 Must、不擴張 FR1。
2. **隱私。** 每一項都是全台常見的公開重機旅遊公路與公開地點（區公所、車站、橋梁、村落名），依公開常識選出，**沒有**使用、推導或參考任何私有檔；DA 不知道騎士的出發錨點或住家位置。正因為 DA 無法判斷，acceptor 審核時**應刪除任何靠近自己住家、工作地點或出發錨點的項目**，不需要說明理由。
3. **不含座標。** 本 record 與之後的 `vocabulary-v1.json` 都只有代號、名稱、別名與入口；座標屬 CONF-2／CONF-7／W-LIVE-2（TI-KB-ANCHOR）。
4. **不改變 accepted 語義。** D-23 的九個 options 原樣保留（代號、名稱、別名、入口與順序都不變），使 E2 的路線快照的 `request_key` 不因產品詞彙表而改變（CL-CONF-2、TI-CONF-E2KEY）。

## 3. 草擬清單

代號依項目固定；acceptor 刪除某項時，其他項的代號**不重新編號**（使審核紀錄與檔案逐項對應）。每一項在詞彙表中新增兩個 options：一個 `road`（一個入口）與一個同名的 `landmark`（入口地標本身，讓使用者能把它當成起點或目的地；與 D-23 的寫法相同：地標是獨立的 option，公路的入口名稱等於地標名稱）。

| 編號 | 公路 option（`ref_id`、`name`、`aliases`） | 入口（road entry 的 `ref_id`、名稱）＝新增的 landmark option | 選擇理由（公開常識） | `sources` 擬寫的出處類型 | 與 D-23 不重複的核對 |
| --- | --- | --- | --- | --- | --- |
| **V-1** | `RD-04`、「北部橫貫公路」、`["北橫", "台7"]` | `RD-04-A`「大溪區公所」；landmark `LM-07`「大溪區公所」 | 北橫（台7線）是北部最常見的山區重機旅遊路線之一；大溪是北橫西端的起點城鎮 | 交通部公路局公開的省道路線名稱與編號（見 Q-VOC-2） | 公路名稱與別名不同於「台14／台14甲」「中橫西段」「阿里山公路」及其別名 `台14`、`台14甲`、`台8`、`台18`；地標不同於 D-23 的六個地標 |
| **V-2** | `RD-05`、「新中橫公路」、`["台21"]` | `RD-05-A`「水里車站」；landmark `LM-08`「水里車站」 | 新中橫（台21線水里至塔塔加一段）是中部常見的高山重機路線；水里是西側的入口城鎮，水里車站是集集線的公開車站 | 同上 | 「新中橫公路」與 D-23 的「中橫西段」是不同的字串，也是不同的公路（台21、台8）；`台21` 不與 D-23 的別名相同；地標不重複 |
| **V-3** | `RD-06`、「南部橫貫公路」、`["南橫", "台20"]` | `RD-06-A`「甲仙區公所」；landmark `LM-09`「甲仙區公所」 | 南橫（台20線）在全線恢復通行後是南部熱門的高山重機路線；甲仙是西側常見的入口城鎮 | 同上 | 名稱、別名、地標都不與 D-23 重複 |
| **V-4** | `RD-07`、「花東海岸公路」、`["台11"]` | `RD-07-A`「花蓮大橋」；landmark `LM-10`「花蓮大橋」 | 台11線花東海岸段是東部最常見的海岸重機旅遊路線；花蓮大橋位於花蓮端 | 同上 | 名稱、別名、地標都不與 D-23 重複 |
| **V-5** | `RD-08`、「南迴公路」、`["南迴"]` | `RD-08-A`「楓港」；landmark `LM-11`「楓港」 | 南迴公路（台9線南段）是環島與南部重機旅遊的常見路段；楓港是西端與台1、台26交會的村落 | 同上 | 名稱、別名、地標都不與 D-23 重複。**刻意不加別名 `台9`**：台9線另含北宜、蘇花、花東縱谷等路段，`台9` 會指向不只一條路 |

**格式核對（DA 依 `planner/profile.py` 的規則逐項確認，未執行程式）**：全部 `ref_id` 不重複、不是保留代號 `turnaround`（CL-PLN-12）；十個新名稱彼此不同、也不同於 D-23 的九個名稱；沒有任何名稱等於固定選項文字（「折返點」「不安排這段休息」「去程」「回程」「單向」「來回」，CL-PLN-13 (3)）；每條公路至少一個入口；landmark 沒有入口。實際以 `load_vocabulary` 讀回由 Executor 執行（第 8 節 AC-3）。

**一個 V 項目的 options（以 V-1 為例；不含座標）**：

```json
{"ref_id": "LM-07", "kind": "landmark", "name": "大溪區公所", "aliases": [], "entries": []}
{"ref_id": "RD-04", "kind": "road", "name": "北部橫貫公路", "aliases": ["北橫", "台7"], "entries": [["RD-04-A", "大溪區公所"]]}
```

## 4. 合計

| 來源 | 公路 | 地標 |
| --- | --- | --- |
| D-23（`E2-VOCAB-v1.json` 的 options，原樣） | 3（RD-01～RD-03） | 6（LM-01～LM-06） |
| 本草擬（acceptor 全部接受時） | 5（RD-04～RD-08） | 5（LM-07～LM-11） |
| **合計** | **8**（acceptor 接受 2～5 項時為 5～8） | 11（接受 2～5 項時為 8～11） |

acceptor 接受的項目**少於 2 項**時，公路合計少於 5 條，FR1「先 5–8 條」未達，也超出 D-48 的「2～5 條」：Executor 不寫檔，route 回 DA，由 DA 依 D-48 再問 acceptor（例如改用 Q-KB-1 的 (B)：只用 D-23 並在文件揭露）。

## 5. 不確定之處（都是 NOT VERIFIED）

DA 沒有連網，下列內容都只依公開常識，**沒有以任何出處核對**：

| 編號 | 不確定之處 | 程度 |
| --- | --- | --- |
| 全部 | 公路名稱的寫法（例如「北部橫貫公路」與「北橫公路」、「台7」與「台7線」）是否與公路局公開的名稱一致；別名是否是使用者常用的說法 | 中 |
| V-1 | 大溪區公所是否就在台7線的入口端附近（也可以改為其他大溪的公開地點） | 中 |
| V-2 | 「新中橫公路」通常指台21線水里至塔塔加一段；別名 `台21` 涵蓋的範圍比新中橫長（台21線南段另有其他路段），使用者說「台21」時可能指其他路段 | 中 |
| V-3 | 甲仙是否位於台20線上、是否是南橫西段常用的入口（另一個常見入口是東端的海端）；南橫有開放時段與天候管制，狀態會變動 | 中 |
| V-4 | 花蓮大橋是否就是台11線的花蓮端起點附近 | 中至低 |
| V-5 | 「楓港」是村落名，座標查詢時可能對到不同的點（例如河流或其他同名設施）；acceptor 可以改為其他公開地點 | 中 |
| 全部 | 這些公路的管制、封閉或開放時段可能隨時改變（例如颱風或地震後的修復）；詞彙表只表示「支援這個名稱」，不表示該路段可以通行 | — |

**對產品使用的影響（給 acceptor 知道，不是本 record 的決定）：**

1. **路線快照。** 新的公路與地標沒有既有的路線快照；只有在 CONF-7（新路線請求）完成、而且錨點座標經 D-49 的 Nominatim 查詢取得之後，產品才能為它們規劃。依 D-44，若 R-3（CONF-7）在 12/11 結束時放掉，這些項目仍在詞彙表中，但規劃時會得到明確的路線錯誤（`routing_unavailable` 或 `snapshot_missing`），不會猜測路線。
2. **座標查詢的數量。** 每一項需要一次入口地標的查詢；全部接受時是 5 次，在 D-49 的 10 次上限內。CL-CONF-2 要求公路代號本身也在錨點檔中，它的值由 W-LIVE-2／CONF-7 決定（例如沿用入口地標的值），不另外查詢公路名稱。
3. **規則 3 的縣市限制（D-31）。** 從出發錨點到這些入口的行程可能跨縣市；這是 D-31 已揭露的產品限制，不因詞彙表而改變。

## 6. Escalation

**沒有。** E-DA/D1 不成立：選哪幾條公路是 acceptor 逐項審核的內容問題（D-5），不是需要 DA 在多個設計之間裁決的問題；DA 只提出候選。E-DA/D2 不成立：本 DA 對此沒有被推翻或爭議的先前決定。

## 7. 交給 acceptor 的問題

D-19 **不適用於 Q-VOC-1**：D-5 規定 acceptor 逐項審核（前例 D-23、D-48）。Q-VOC-2 是網路取得的範圍，形式同 Q-KB-2（D-40），是否依 D-19 代答由派工者判斷；若代答，紀錄寫明依 D-19。

**Q-VOC-1（逐項審核；D-5）**

> 產品詞彙表 v1 除了 D-23 的三條公路與六個地標，還要加入哪些公路？每一項請勾選一個：接受、刪除，或修改（寫出改後的公路名稱、別名或入口地標）。刪除不需要理由；請刪除任何靠近您住家、工作地點或出發錨點的項目。至少接受 2 項才能達到 FR1 的「先 5–8 條」。
>
> - [ ] **V-1** 北部橫貫公路（別名：北橫、台7），入口地標：大溪區公所 — 接受／刪除／修改為：＿＿＿
> - [ ] **V-2** 新中橫公路（別名：台21），入口地標：水里車站 — 接受／刪除／修改為：＿＿＿
> - [ ] **V-3** 南部橫貫公路（別名：南橫、台20），入口地標：甲仙區公所 — 接受／刪除／修改為：＿＿＿
> - [ ] **V-4** 花東海岸公路（別名：台11），入口地標：花蓮大橋 — 接受／刪除／修改為：＿＿＿
> - [ ] **V-5** 南迴公路（別名：南迴），入口地標：楓港 — 接受／刪除／修改為：＿＿＿

**Q-VOC-2（`sources` 的出處；形式同 Q-KB-2／D-40）**

> 詞彙表檔的格式要求 1～10 筆出處，每筆有 `https://` 網址與取得日期。DA 沒有連網，所以目前沒有任何已取得的出處；不能在沒有取得頁面時寫上取得日期。要怎麼處理？
> - (A) W-KB-VOCAB 的 Executor 只連交通部公路局（`www.thb.gov.tw`，D-40 已列的主機）：最多 5 個 GET、不重試、通用 User-Agent、不送任何專案資料、座標或憑證；用來核對被接受的每一條公路（含 D-23 的三條）的名稱與路線編號；`sources` 只寫實際取得的頁面與實際取得日期；原始網頁放在 repo 外。某條公路的名稱或編號在取得的頁面中找不到時，該項不寫入、Executor 停止並回報（不猜測），由 acceptor 決定 (Recommended)
> - (B) 不連網：`sources` 只寫一筆「本專案的詞彙表審核紀錄」（公開 repo 中 acceptor 審核紀錄的網址，日期為審核日），並在 worklog 與文件揭露名稱沒有以公路局資料核對（NOT VERIFIED）；該網址要在 push 之後才能存取（push 屬 RB-1）
> - (C) 其他做法

## 8. acceptor 接受之後的 Executor 派工契約（W-KB-VOCAB 的實作）

| 項目 | 內容 |
| --- | --- |
| Lane | Lightweight（`derivation-spec-kb.md` §7） |
| Outcome Contract | OC-1；acceptor 的 D-48，以及 Q-VOC-1、Q-VOC-2 的回答（由主 session 轉錄到 `decision-20261127-acceptor-authorizations.md` 的新列；派工內容引用該列編號與原文）。**Q-VOC-1 的回答轉錄之前不得開始** |
| 角色 | `executor`（`gov-executor`，或主 session 依 Bindings 第 3.5 節擔任 direct-execution Executor） |
| 只能新增或修改的檔 | (1) `src/moto_copilot/kb/content/vocabulary-v1.json`（新）；(2) worklog `docs/governance/records/worklog/20261204-kb-vocab.md`（新）。其他檔一律不修改（含 `kb/*.py`、`planner/`、`product/`、`app/`、`tests/`、`experiments/`、`DESIGN.md`、`README.md`、`pyproject.toml`；W-KB-CONTENT 的 `kb-v1.json` 也不碰） |
| 內容 | `{"format": "moto-vocabulary/1", "vocabulary_version": "VOCAB-v1", "sources": [...], "options": [...]}`，UTF-8、嚴格 JSON。`options`：先是 `E2-VOCAB-v1.json` 的九個 options，**原樣、同順序**；之後依 V 編號的順序，每個被接受的 V 項目先放 landmark、再放 road（第 3 節的代號與值，含 acceptor 的修改，逐字照 Q-VOC-1 的回答）。被刪除的項目不出現，其他代號不重新編號。`sources` 依 Q-VOC-2 的回答 |
| AC-1 只有接受的項目 | worklog 逐項列出 Q-VOC-1 的回答與檔中對應的 options；沒有任何未被接受的公路或地標；acceptor 修改過的項目以修改後的文字寫入 |
| AC-2 D-23 原樣 | 以 `json.loads` 比較：檔中前九個 options 等於 `E2-VOCAB-v1.json` 的 `options`（值與順序都相同） |
| AC-3 讀回 | `load_vocabulary(Path(...).read_bytes())` 成功；worklog 記錄 `repr`（只有計數）、`vocabulary_version`、`version`（SHA-256）、options 數（9 + 2 × 接受的項目數）與公路數（3 + 接受的項目數，必須是 5～8；不在此範圍時不寫檔、回報 DA） |
| AC-4 沒有座標 | 檔中沒有 `lat`、`lon`、`latitude`、`longitude`、`coordinates` 等鍵（鍵集合封閉，由 AC-3 的讀回保證；另以字串搜尋核對並記錄）；沒有任何數值型別的值 |
| AC-5 控制字元（CL-KB-2 (2)） | worklog 記錄：`sources[].name`、`sources[].url` 都不含 Unicode 類別 `Cc` 的字元；不合格時改內容，不改載入器 |
| AC-6 出處誠實 | 依 Q-VOC-2：(A) 時每一筆 `sources` 都是實際取得的頁面與實際取得日期，worklog 記錄每個 GET 的網址、狀態碼與頁面中核對到的公路名稱與編號，GET 數 ≤ 5、只連 `www.thb.gov.tw`；(B) 時只有一筆審核紀錄的出處，worklog 寫明名稱 NOT VERIFIED。任何情況都不得寫出沒有實際取得的頁面或日期 |
| AC-7 私有資料 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的輸出行數是 0，記入 worklog |
| AC-8 測試 | `.venv/Scripts/python.exe -m pytest -q tests/test_kb_vocabulary.py tests/test_kb_store.py` 通過，輸出記入 worklog。完整 pytest 不在本 work item 執行：主 checkout 同時有 CONF-5 未提交的修改，結果不能歸屬於本 work item；完整套件由 SPEC-KB 的 SIA 與 Orchestrator 的下一次完整執行涵蓋 |
| 禁令 | 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）與 `.env`；不對名為 `data` 或 `.env` 的路徑使用 `ls`、`test`、`find`、`cat`、`stat`；每次搜尋指定明確路徑，不從 repo root 搜尋；不執行 `experiments/` 下的腳本；除了 Q-VOC-2 (A) 的範圍之外不連網；不查詢任何座標（屬 CONF-7／W-LIVE-2）；不呼叫 API 或 LLM；紀錄不寫作業系統使用者名稱的絕對路徑；`cd` 或 worktree 建立失敗就停止 |
| Commit | 由 Orchestrator 依 SA-1 在 topic branch 上本機 commit；push、PR、合併屬 RB-1 |
| 停止條件 | Q-VOC-1 未轉錄；接受的項目少於 2；(A) 時某條公路的名稱或編號找不到，或 GET 數將超過 5；`load_vocabulary` 拒絕而原因需要改動被接受的名稱（名稱的任何變動都要回到 acceptor）。停止時寫 stop report（治理 §1.5），route 給 DA |

## 9. Independent audit 的判定（`decision-20261117-high-risk-categories.md`）

依該 record 第 3、4 節的判定項目，本 work item 的預期變更（一個只有公開名稱、沒有座標的內容檔與 worklog）：

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 | 不涉及 | 不讀憑證、不改請求端點、沒有付費呼叫（§3.1 第 1～7 項都不符合） |
| H-2 | 不涉及 | 檔中沒有座標、軌跡、時間或路線幾何，只有經 acceptor 審核的公開名稱（§3.2 第 4 項不符合）；不新增或修改組成對外請求的程式（第 3 項）。Q-VOC-2 (A) 的 GET 是一次性的人工取得，不送任何專案資料 |
| H-3 | 不涉及 | 不寫入「已執行／通過」的陳述，也不涉及 §3.3 第 4 項列舉的宣稱主題；出處的誠實由 AC-6 要求 |
| H-4 | 不涉及 | 不修改規則、計畫狀態或路線採用的程式（§3.4 第 1～5 項都不符合） |

**結論：依 Bindings 第 5 節的 Lightweight 預設，不要求 independent audit**；worklog 標示「完成且依 policy 未要求 independent audit」，不得寫成 audit PASS。Executor 仍須依該 record 第 4 節第 1 項在開始與結案時逐項記錄判定；最終 diff 涉及開始時未記錄的類別（例如不得不修改程式、或檔中出現座標）時，自該時起需要 independent audit。內容另由 SPEC-KB 的 Spec Integration Audit 依 SKB-AC2、SKB-AC5 核對。

## 10. 是否改變 accepted 語義；受影響的 work items

- **不改變。** 本 record 只提出 D-48 所要求的候選清單與 L2 的派工契約；清單本身在 acceptor 逐項接受前不是契約內容。
- **受影響的 work items**：W-KB-VOCAB（L2）；SPEC-KB 的 SIA（SKB-AC2 需要 `vocabulary-v1.json`）；CONF-1（讀取詞彙表檔）；CONF-7 與 W-LIVE-2（新地標的座標查詢，D-49，最多 5 次；公路代號的錨點，CL-CONF-2）；SPEC-DOC v3（若 Q-VOC-2 選 (B)，揭露名稱未核對；若 R-3 放掉，揭露新增公路沒有路線快照）。
- **Evidence**：第 1 欄「讀過的證據」所列檔案。本 record 沒有執行任何程式或測試，沒有連網，沒有讀取 `data/` 或 `.env`，沒有派工任何 subagent，沒有 commit。

Decision: W-KB-VOCAB 的新增公路草擬 5 項（V-1 北部橫貫公路／大溪區公所、V-2 新中橫公路／水里車站、V-3 南部橫貫公路／甲仙區公所、V-4 花東海岸公路／花蓮大橋、V-5 南迴公路／楓港），只依公開常識、沒有查證；與 D-23 合計 5～8 條公路；Q-VOC-1 交 acceptor 逐項審核（D-19 不適用），Q-VOC-2 決定 `sources` 的取得方式（建議 (A)：只連公路局、最多 5 個 GET）；Executor 派工契約寫定，依高風險類別判定不要求 independent audit；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation。

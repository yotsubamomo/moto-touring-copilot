# Decision record — W-LIVE-2 Phase B 在第 3 步之後中斷：如何續接

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-live2-phaseb-resume`（v1） |
| 日期 | 2026-12-05（寫於 2026-12-04 23:46 之後，F＝12-04 已無法完成 Phase B） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record 事件 426、427 之後；HEAD `891b6d0`，branch `oc1-run7-e2`） |
| 契約 | `derivation-w-live-2.md` v1（`0ba6318`；Lightweight）；Outcome Contract OC-1（AB-1、AB-5、AB-9 的實際執行證據） |
| **結論** | **採 (A)：在新的一天 F' 重新開始 Phase B**（第 0～7 步全部在 F' 當天，規劃日期 F'+1），以 `probe.py` 再送一次 D-55 形式的 3 個氣象署請求；2026-12-04 的取得記為「已執行、未被任何規劃使用、被取代的嘗試」，它的結構摘要現在就進 git，原始回應與 repo 外的檔一律保留、不刪除、不覆寫。新的請求超出 D-55 的「Phase B 當天執行一次」，所以以 **Q-LIVE-4**（標有建議選項）提出，**D-19 適用**，不需要 acceptor 親自回答；支出仍在 D-45 之內，不需要新的支出授權。這是 derived contract 的修訂（治理 §5.3 第 2 類），不改變 accepted 語義；沒有 escalation |

## 1. 依據

- **契約**：`derivation-w-live-2.md` §5.3 第 3～5 項（Phase B 的前提、「全部在同一天 F」、做不到時依 R-4、R-5）、§6.2（寫入的檔名）、§7.3 第 0～7 步、§7.4（規劃日期 F+1）、§8（支出）、§9 第 6、8 項（不重新取得；不重試）、§10（什麼進 git、用語「當天取得的快照」）、§11（audit 與 Orchestrator 的核對）、§12 NV-4、NV-7、NV-9、NV-10、§13 Q-LIVE-3。
- **acceptor 的決定**（`decision-20261127-acceptor-authorizations.md`）：D-45（子額度 US$3.00、程式上限 US$2.40，(a) ≤ 3 個情境、(b) ≤ 3 次規劃）；**D-55**（Q-LIVE-3 (A)，D-19 代答：「Phase B 當天以已審查的 `probe.py` 執行一次、3 個請求……原始回應在 repo 外 `../cwa-probe-raw/live2/`」）；D-56（`.env` 兩行都在）；D-57（產品讀 `data/private/profile/`，evidence 留在 repo 外）；**D-19** 與 §9 第 1～3 項（哪些問題仍須 acceptor）；D-18（原始回應放 `../cwa-probe-raw/`）；D-38（12/16 Final Handover）；D-39（功能截止 12/12）。
- **OC-1**（`outcome-contract.md`）：AB-1（操作紀錄與對應的 commit；Snapshot Mode 須標示）、AB-5（「至少一次以真實授權碼取得的預報回應紀錄（不含授權碼）」，且依抵達時間查預報與暮光終）、AB-9；§3.2（PASS 須有實際執行的證據）。
- **排程**：`derivation-oc1-remaining.md` §3.2（W-LIVE-2 的執行與 audit 排在 12/12）、§4 R-4、R-5。
- **SPEC-CONF phase acceptance**（`decision-20261204-spec-conf-phase-acceptance.md`）§6.1：Phase B 的 AB-1 證據對應的 commit 在其第 2 節範圍內的檔上必須等於 `38dcd82`；Snapshot Mode 開關在 CONF-7 之後預設關閉，按「規劃」之前必須開啟。
- **事實**：worklog `docs/governance/records/worklog/20261204-live2.md` §14（`ec3fa7a`）；run record 事件 426、427；結構摘要 `experiments/cwa_probe/results/probe-20261204-live2.json`（本 DA 讀了全文）；`experiments/cwa_probe/probe.py` 的參數檢查（`check_raw_dir`：`--raw-dir` 必須是已存在、空的、repo 外的資料夾；`check_summary_out`：摘要檔必須是新檔；原始回應以 `xb` 寫出）。

## 2. 現況（以紀錄為準，本 DA 沒有重新核對 repo 外的檔）

- 第 0～3 步在 2026-12-04 完成：T0 `2026-12-04T15:32:24+08:00`，`probe.py` 3 個請求各一次、exit 0、只連 `opendata.cwa.gov.tw`；預報 `level` `township`，3 小時資料 `2026-12-04T12:00` 至 `2026-12-08T12:00`；暮光終表 22 個縣市、**只有 2026-12-05 一天**；`readiness()` 恰好是 `('planner',)`。
- 第 4～7 步沒有開始；沒有付費呼叫，W-LIVE-2 支出 US$0.00；沒有行程在執行。
- 12-04 的結構摘要（7,814 bytes，SHA-256 `dfb4fde5a0f33f38c45899f349c67efa4b6947b82059b41883c5f8181e210465`）未追蹤；Executor 的授權碼掃描對它命中 0。本 DA 讀過全文：只有鍵與型別、地點計數與前五個名稱代號、時段的長度分布與起訖、日出日沒的欄位名稱與日期範圍；沒有預報數值、沒有授權碼。
- `../cwa-probe-raw/live2/` 已有三個原始回應；`../live2-data/` 已有 `forecast-20261204-…`、`dusk-20261204.json`、`config-b3-ready.json`、四個 Phase B 輔助程式與 `logs/b*`。

## 3. 選項與判斷

### 3.1 (A) 在新的一天 F' 重新開始 Phase B（重跑第 0～3 步）

- **契約上**：§5.3 第 4 項、§7.3、§7.4 原文全部照舊成立，只是 F 換成 F'。第 0～3 步本來就是設計成「花錢之前發現問題」的不可逆前段，重做的成本是 3 個免費的公開資料請求（NV-10 的次數限制仍 NOT VERIFIED，但 3 個請求不預期觸及，12-04 的同樣請求也沒有觸及）。
- **證據的意義**：預報與暮光終仍是「當天（F'）取得的快照」、規劃的是隔天（F'+1），與 §10 的用語、TI-LIVE2-DOC 一致；AB-5 的「依抵達時間查預報」查的是規劃之前數小時內取得的預報；所有出發時刻都在執行時刻之後（NV-9 的前提不變）。
- **授權**：D-55 授權的是「Phase B 當天……執行一次」；12-04 已用掉這一次，「不重試」也寫在 D-55 中。新的一次執行在形式上與 D-55 相同，但不在它的字面範圍內，所以本 DA 不把它讀成 D-55 已涵蓋（fail closed），改以 Q-LIVE-4 提出（第 5 節）。
- **12-04 的嘗試**：它是真實送出的請求，必須如實留下紀錄（root `CLAUDE.md` 的誠信規則；H-3）：結構摘要依 §10 進 git，標為未被使用；原始回應與 repo 外的檔保留（刪除資料在 D-19 §9 第 2 項的例外之內，本項不需要刪除，也不刪除）。
- **時程**：12-05 起任何一天都可以，排程上原本是 12/12，仍有餘裕。

### 3.2 (B) 12-05 從第 4 步續接，沿用 12-04 的快照，規劃日期 12-05

可以做（產品的表單與 `planner` 沒有拒絕過去的日期或時刻；本 DA 以 Grep 讀 `app/mtc_app/form.py`、`src/moto_copilot/` 沒有找到這類檢查，**沒有執行驗證**），但證據的意義實質改變：

1. **預報的年齡**：預報在 12-04 15:32 取得，12-05 規劃時已是前一天的預報；氣象署在其間已多次更新。§10 與 TI-LIVE2-DOC 的「當天取得的快照」不再成立，必須改寫成「前一天取得的快照」。
2. **F+1 的語義**：契約的情境是「今天取得預報、規劃明天的行程」；(B) 變成「用昨天的預報規劃今天的行程」。12-05 何時能開始執行不確定（acceptor 的機器要先開機），S-A1、S-B1 的 08:00 出發、甚至整個時段很可能已在執行時刻之前：規則 3 讀的那幾格已不是「預報」，而是已經過去的時段的舊預報；示範的是一個已經開始或已經結束的行程。這削弱 AB-1（使用者在出發前規劃）與 AB-5（依抵達時間查預報）的實際執行意義，W-OC1-JUDGE 也必須另外處理這些限制。
3. **AB-5 的「真實預報回應紀錄」**本身不受影響：12-04 的取得已經是一次以真實授權碼取得的回應紀錄，(A)、(B) 都有它。差別只在產品判定所用的預報是否是規劃前取得的。
4. 改寫 §5.3 第 4 項與 §7.4 的時刻條件屬本 DA 的 derived contract 修訂（§5.3 第 2 類），程序上可行，但換到的只是省下 3 個免費請求與一天的等待；代價是 AB-1、AB-5 證據的意義降級。

**不採用。**

### 3.3 其他考慮過的選項

- **(B')** 沿用 12-04 的快照、規劃日期 12-06：暮光終表只有 12-05（D-55 的請求只取 F+1 一天），規則 1 會是 UNKNOWN（`NO_SOURCE`）；不可用。
- **(B'')** 12-05 只執行下午的情境（S-A3、S-B3，13:00～18:30）以避開過去的時刻：仍是前一天的預報，且改寫 §7.4 的情境（S-A1、S-B1 是「一定執行」）；不採用。
- **(C)** 不續接，W-LIVE-2 停在第 3 步：授權都已到位、時間足夠，不符合 R-4 的條件（「不能執行」）；放棄只會使 AB-1、AB-9 沒有實際執行的證據。不採用。
- **把 12-04 的嘗試當作「在 F 完成」而延長「同一天」的定義**（例如以 24 小時為窗）：等於 (B) 改名，問題相同。不採用。

### 3.4 是否是 E-DA

不是。(A) 與 (B) 的後果可以由 AB-1、AB-5 的文字、契約 §10 的用語與 D-55 的字面裁決，(A) 的成本可忽略；證據足以裁決（不是 D1）。本 DA 先前對 W-LIVE-2 的決定沒有被 FA ruling 或 Reviewer finding 推翻或爭議（不是 D2）。

## 4. 裁決

**(A)（Recommended）。** 對 `derivation-w-live-2.md` v1 的修訂（只對續接生效，其他條文不變）：

| 條文 | 修訂 |
| --- | --- |
| §5.3 第 4 項 | F 讀作 **F'**：Phase B 重新開始的那一天。第 0～7 步的第 1 步（T0）到第 5 步的最後一次「規劃」都在 F' 當天（+08:00）完成；規劃日期 F'+1。**F' 不晚於 2026-12-12**（`derivation-oc1-remaining.md` §3.2）；之後仍未完成時依 §5.3 第 5 項（R-4、R-5）如實判定 |
| §6.2、§7.3 第 1 步 | 原始回應的資料夾改為 **`../cwa-probe-raw/live2-<F'>/`**（新建、空的；`probe.py` 要求空資料夾）；`../cwa-probe-raw/live2/` 保留不動 |
| §6.2 | 結構摘要 `experiments/cwa_probe/results/probe-<F'>-live2.json`；預報 `../live2-data/forecast/forecast-<F'>-F-D0047-021-023.json`；暮光終 `../live2-data/dusk/dusk-<F'>.json`；第 3 步的暫時設定 **`../live2-data/config-b3-ready-<F'>.json`**（`config-b3-ready.json` 已存在，不覆寫）；`config-a.json`、`config-b.json`、`evidence/a/`、`evidence/b/` 尚不存在，名稱照原契約 |
| §10 | 進 git 的氣象署摘要是**兩個**：`probe-20261204-live2.json`（被取代的嘗試）與 `probe-<F'>-live2.json` |
| §11.1 | audit 涵蓋 Phase A、12-04 的嘗試（第 0～3 步，以及第 4 步沒有開始、支出 0）與 F' 的 Phase B；Reviewer 另可唯讀 `../cwa-probe-raw/live2-<F'>/`（只算雜湊） |
| §11.2「Phase B 之後」 | `experiments/cwa_probe/results/` 在整個 W-LIVE-2 期間恰好多兩個檔（上列兩個） |
| §12 | 新增 NV-13：12-04 的嘗試與 F' 之間 `src/`、`app/` 沒有改變（由第 0 步核對）。NV-7 的單日 `Date=` 解析已在 12-04 成立一次，F' 第 2 步再核對 |
| §14 TI-LIVE2-DOC | 文件若寫 W-LIVE-2 的氣象署請求數，寫實際的「兩次執行、共 6 個請求，第一次未被使用」；預報仍寫「當天取得的快照」 |

**12-04 的嘗試的地位**：真實送出的請求與真實回應，記為「Phase B 第一次嘗試（F＝2026-12-04），完成第 0～3 步後中斷，**沒有任何規劃使用它的預報或暮光終**，被 F' 的取得取代」。它可以作為「以真實授權碼取得的預報回應紀錄」被 W-OC1-JUDGE 引用，但不得寫成任何 PlanResult、畫面或規則判定所用的預報。

## 5. 授權：Q-LIVE-4（D-19 適用）

**Q-LIVE-4（W-LIVE-2 Phase B 的續接與第二次氣象署請求；網路範圍的問題，形式同 Q-LIVE-3／D-55；D-19 適用）**

> W-LIVE-2 Phase B 在 2026-12-04 已依 D-55 送出 3 個氣象署請求並完成解析與就緒核對，但機器休眠，付費的規劃沒有開始（支出 US$0.00）。契約要求取得預報與全部規劃在同一天完成、規劃隔天的行程。要怎麼續接？
> - (A) 在新的一天 F'（不晚於 12/12）重新開始 Phase B：以已審查的 `probe.py` 再執行一次、同樣 3 個請求（南投縣 `F-D0047-021`、`F-D0047-023`，`A-B0062-001` 日期 F'+1）；授權碼只由程式讀 `CWA_API_KEY`、只放 header；只連 `opendata.cwa.gov.tw`；每個請求一次、不重試；原始回應放 repo 外的新資料夾 `../cwa-probe-raw/live2-<F'>/`，只有結構摘要 `probe-<F'>-live2.json` 進 git。12-04 的取得保留為未使用、被取代的嘗試：它的結構摘要進 git，原始回應與 repo 外的檔不刪除 (Recommended)
> - (B) 不再送請求：12-05 沿用 12-04 取得的預報與暮光終，規劃 12-05（與執行同一天）的行程；預報是前一天取得的，出發時刻可能已經過去
> - (C) 不續接：W-LIVE-2 停在第 3 步，AB-1、AB-9 沒有實際執行的證據，由 W-OC1-JUDGE 如實判定

理由：(A) 的成本是 3 個免費的公開資料請求，換到「規劃前取得的預報」與「出發時刻都在未來」的證據；(B) 使 AB-1、AB-5 的實際執行意義降級（第 3.2 節）。

**D-19 的適用**：本題標有建議選項（§9 第 1 項）；不涉及 push／PR／merge、超出子額度的支出、Bindings 或治理的修改、憑證的取得或輸入、刪除資料（§9 第 2 項，(A) 明定不刪除）；建議選項不需要 acceptor 提供內容（§9 第 3 項；F' 是排程，不是授權內容）。所以由主 session 依 D-19 採 (A)，在 run record 記一個事件、在 `decision-20261127-acceptor-authorizations.md` 追加一列（標為「D-19 委任」，下一個 D 編號），**之後**才派 F' 的 Phase B。acceptor 可以推翻。

**不需要新的 acceptor 答案的部分**：

- **支出**：不變。D-45 的子額度 US$3.00 未使用；C_a ＝ min(2.40, 3.00 − 0) ＝ US$2.40，C_b 依 §8。氣象署的開放資料不計費，不屬 RB-4。
- **金鑰**：D-56 是 `.env` 中兩行存在的事實；F' 的有效性由實際結果判定（NV-4），授權碼失效時 `probe.py` 非 0 結束，依 §9 第 6 項停止。需要輪替時才是 acceptor 親自事項（RB-3）。
- **私有資料**：D-57 確認的是 Phase B 的規劃，沒有日期限制。

**另外需要 acceptor 的只有排程上的確認（不是 authority）**：F' 當天機器能從第 1 步一直保持開機到第 5 步結束。Orchestrator 以此決定何時開始第 1 步。

## 6. 給 Orchestrator 的續接指示

### 6.1 現在（派 F' 之前）

1. 核對 `experiments/cwa_probe/results/probe-20261204-live2.json` 是 7,814 bytes、SHA-256 等於 `dfb4fde5a0f33f38c45899f349c67efa4b6947b82059b41883c5f8181e210465`（worklog §14.3；該雜湊的檔已由 Executor 以程式掃描，授權碼命中 0）。相同時，與本 record **一起在本機 commit**（SA-1；只含這兩個路徑；不 push）。不相同時不 commit，回報 DA。
2. 請主 session 依 D-19 採 Q-LIVE-4 (A) 並記錄（第 5 節）。
3. 不刪除、不移動、不改名 `../cwa-probe-raw/live2/` 與 `../live2-data/` 中任何既有的檔。

### 6.2 派 F' 的 Phase B（同一份契約、本 record、worklog §14）

Executor 可以是原來的 `gov-executor` context（若仍可續接）或 fresh context；binding 依 Bindings 第 3.6 節核對並記錄。brief 必須含：本 record 第 4、6 節；SPEC-CONF phase acceptance §6.1「Snapshot Mode 的開關」全文（事件 426 已要求）；root `CLAUDE.md` 與契約 §9 的禁令。

**Phase B 之前的核對（契約 §11.2，加上）**：

- §5.3 第 1、3 項照舊：SPEC-CONF phase acceptance 有效；`git status --porcelain -- src app .streamlit` 為空；私有檔計數 0；F' 期間沒有修改 `src/`、`app/` 的工作在進行。
- `git diff --name-status 38dcd82 HEAD -- src app tests experiments pyproject.toml .streamlit`：預期只有 `A experiments/cwa_probe/results/probe-20261204-live2.json`（以及其他已記錄的非 SPEC-CONF 範圍的變更）；若 SPEC-CONF phase acceptance 第 2 節範圍內的檔有變更，不派，送 DA（§6.1 的原則）。
- Q-LIVE-4 的 D-19 採用已記錄；acceptor 已確認 F' 的機器可用時段。

**Executor 在 F' 的步驟**（契約 §7.3，F 一律換成 F'，`<F'>` 寫成 `YYYYMMDD`，`<F'+1>` 寫成 `YYYY-MM-DD`）：

0. 前置照 §7.3 第 0 步；HEAD 的 `src` 仍與 Phase A 的匯出不同，所以在主 checkout 以同一個 `check_e2key.py`（SHA-256 `b5aa4637…7c47800`）重跑，R1～R4 必須全部成立；另記錄 HEAD 的 `src`、`app` tree 與 12-04 的第 0 步（`src` tree `036d0f4d…`）是否相同（NV-13）。
1. 建立空的 `../cwa-probe-raw/live2-<F'>/`；記錄 T0；在 repo 根目錄、前景執行一次：

   ```bash
   PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --key-env-name CWA_API_KEY \
     --request 'F-D0047-021;ElementName=3小時降雨機率' \
     --request 'F-D0047-023;ElementName=12小時降雨機率' \
     --request 'A-B0062-001;Date=<F'+1>' \
     --raw-dir "../cwa-probe-raw/live2-<F'>" \
     --summary-out experiments/cwa_probe/results/probe-<F'>-live2.json
   ```

   （12-04 以 `run_probe.py` 用參數清單呼叫，避免中文經 shell 轉碼；可以照用，參數同上。）3 個請求、各一次、不重試；exit code 不是 0 就停止。
2. 離線解析照 §7.3 第 2 步，輸出到第 4 節的新檔名；核對 F'+1 的 06:00～21:00 與南投縣 F'+1 的暮光終；授權碼掃描涵蓋新摘要、新快照、新暮光終表與新的 log。
3. 以 `config-a0.json` 加上 F' 的預報與暮光終寫出 `config-b3-ready-<F'>.json`；`readiness()` 必須恰好是 `('planner',)`。
4.～7. 照 §7.3 第 4～7 步、§7.4（規劃日期 F'+1）、§8（C_a ＝ US$2.40；C_b ＝ min(2.40, 3.00 − (a) 的計入值)）。`config-a.json`、`config-b.json` 的 `forecast`、`dusk` 指向 F' 的檔。

**檔與程式的規則**：

- `../live2-data/` 與 `../cwa-probe-raw/` 中**既有的檔一律不覆寫、不修改、不刪除**；新寫的檔一律用新名稱。
- 新的 log 名稱都含 `<F'>`（例如 `logs/b0-<F'>-check_e2key-main.log`、`logs/b1-<F'>-t0.txt`、`logs/b1-<F'>-run_probe.log`、`logs/b2-<F'>-parse_cwa.log`、`logs/b3-<F'>-ready.log`）。
- 12-04 的四個輔助程式（`run_probe.py`、`parse_cwa.py`、`build_b_config.py`、`check_ready_b.py`）若以參數接受日期與路徑，照用並記錄 SHA-256 與 12-04 相同；若寫死了 `20261204`、`2026-12-05` 或 `../cwa-probe-raw/live2`，另寫 `scripts/<原名>-<F'>.py`，只改日期與路徑，記錄新的 SHA-256 與「只改了哪些常數」，原檔不動。
- 新的 log 以 UTF-8 讀取標準輸出（worklog §14.6 C-7）。

**中斷的規則（再次發生時）**：

- 第 1 步之後、第 4 步之前中斷：停止，不在之後的日子沿用 F' 的快照，回報 DA（另一次重新開始需要另一題，形式同 Q-LIVE-4）。
- 第 4 步開始之後中斷：不開始新的付費行程，已執行的 (a) 支出照 §8 計入，回報 DA。
- 開始第 1 步之前，Orchestrator 先確認當天剩餘的時間與機器可用時段足以完成到第 5 步。

**worklog**：同一份 `docs/governance/records/worklog/20261204-live2.md`，§14 不修改，**追加 §15「Phase B 重新開始（F'＝<日期>）」**，至少記錄：本 record 與 Q-LIVE-4 的 D-19 採用（事件號）；12-04 的嘗試的地位（第 4 節末段的文字）與它的摘要的 commit；第 0～7 步依契約 §10 的內容；新、舊兩組氣象署檔的名稱與 SHA-256；輔助程式是照用或新寫（含 SHA-256）；支出與累計。

**commit（F' 結束時，本機，SA-1；不 push）**：只含 worklog 與 `experiments/cwa_probe/results/probe-<F'>-live2.json`。之後 Orchestrator 把 (a)、(b) 的計入值記入 run record，依 §11 派 independent audit（範圍見第 4 節 §11.1 列）。

## 7. 是否改變 accepted 語義；escalation

**不改變。** 本 record 只修訂 DA 自己的 derived contract（`derivation-w-live-2.md` 的日期、檔名、檔數與 audit 範圍），屬治理 §5.3 第 2 類；AB-1、AB-5、AB-9 的條件與證據要求不變，D-45 的支出與次數不變。新的網路請求不在 D-55 的字面範圍內，所以以 Q-LIVE-4 依 D-19 取得，不由本 DA 自行放行。**Escalation：沒有**（第 3.4 節）。能確立 boundary：W-LIVE-2 仍在 OC-1 boundary 內（`derivation-w-live-2.md` §3）。

## 8. 受影響的 work items 與 evidence

- **W-LIVE-2**：續接依本 record；worklog 追加 §15；audit 範圍擴及 12-04 的嘗試。
- **W-OC1-JUDGE**：AB-5 引用 F' 的取得作為產品判定所用的預報；12-04 的取得可以作為另一筆真實回應紀錄，但不得寫成任何規劃所用的預報。
- **SPEC-DOC v3**：TI-LIVE2-DOC 的請求數寫法（第 4 節）。
- **Run record**：Q-LIVE-4 的 D-19 採用、12-04 摘要的 commit、F' 的派工與支出。
- **既有 evidence**：Phase A 的結果、12-04 的 `check_e2key.py` 重跑、原始回應與檔都保留、不受影響；E2 的資料不受影響。

## 9. 本 DA 的作業

本 session 的 Bash 無法執行（harness 回報 set-up 錯誤），所以本 DA 沒有執行任何 git 指令、雜湊計算、測試或程式；只用了 Read、Grep、Glob 與寫本檔。讀過：`derivation-w-live-2.md`（全文）；worklog `20261204-live2.md`（全文）；`decision-20261127-acceptor-authorizations.md`（第 1～118 行；D-38、D-39、D-43～D-58 列）；`decision-20261204-spec-conf-phase-acceptance.md`（全文）；`outcome-contract.md`（AB-1、AB-5、AB-9 與 §3.2 相關行，以 Grep）；`derivation-oc1-remaining.md`（排程、R-4、R-5 相關行，以 Grep）；run record 事件 426、427；`experiments/cwa_probe/results/probe-20261204-live2.json`（全文）；`experiments/cwa_probe/probe.py`（參數檢查相關行，以 Grep）；`app/mtc_app/form.py` 與 `src/moto_copilot/` 中日期與 `now` 相關的行（以 Grep）；治理本文 §1.2、§2.5、§5.3。每一次搜尋都指定 `docs/`、`src/`、`app/` 或 `experiments/` 下的路徑。沒有讀取、列出或搜尋 `data/`、`.env` 或 repo 外的任何路徑（含 `../live2-data/`、`../cwa-probe-raw/`）；沒有網路、API 或 LLM 請求；沒有修改本檔以外的任何檔；沒有 stage 或 commit；沒有派工任何 subagent。

Decision: W-LIVE-2 Phase B 續接採 (A)（Recommended）——在不晚於 12/12 的新的一天 F' 重新開始 Phase B，第 0～7 步全部在 F' 當天、規劃日期 F'+1，以 `probe.py` 再送一次 D-55 形式的 3 個氣象署請求（原始回應放新的 `../cwa-probe-raw/live2-<F'>/`，摘要 `probe-<F'>-live2.json` 進 git，其他新檔名含 F'，既有檔不覆寫不刪除）；12-04 的取得記為未被任何規劃使用、被取代的嘗試，它的摘要（SHA-256 `dfb4fde5…0465`）核對後與本 record 一起本機 commit；第二次請求以 Q-LIVE-4 提出、D-19 適用（主 session 採 (A) 並記錄後才派工），支出仍依 D-45 不需新授權；(B) 沿用 12-04 快照規劃 12-05 會使預報成為前一天的、出發時刻可能已過，降低 AB-1、AB-5 證據的意義，不採用；derived contract 修訂（§5.3 第 2 類），不改變 accepted 語義，沒有 escalation。

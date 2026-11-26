# Decision record — Issue #46（DOC-4）R1 的 routing signal RS46-01（外部連結與 AC(5)）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-issue46-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第六個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261126-oc1-run6.md`（第 6 節事件 37；HEAD `46f506d`，branch `oc1-run6-doc`；orch-default §7 P6） |
| Spec | SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md`，含 §14 CL-DOC-1～6） |
| 受審 subject | DOC-4（Issue #46）：BASE `5705674`，實作 commit `0a2118f`；worklog `docs/governance/records/worklog/issue-46.md` |
| 依據的 audit | `docs/governance/records/audit/issue-46-c1-r1.md`（Codex `gpt-6.1-sol`／`high`，cycle 1 R1，`Verdict: PASS`，blocking 0、non-blocking 0；本 DA 以 `git show HEAD:<path> \| sha256sum` 重算 SHA-256 `92ecc359174626a5ae45005a9fb999019bee8c59f7cc380e83d0bd2c3ccd4465`，與事件 37 所記相同） |
| **結論** | **AC(5) 的「追蹤中的檔案或存在的標題」只適用於 repo 內的連結目的地與錨點。** 外部 URL 的 AC(5) 證據是「與 BASE 逐字相同（或為 AC(1) 所要求保留者）、沒有新增外部連結」，可用性記為 NOT VERIFIED；SPEC-DOC 不要求外部可用性的證據，也沒有任何 work item 需要為此取得網路範圍（CL-DOC-7）。#46 的 R1 結論與 P6 的判定不變；**不需要 correction，也不需要 R2**。新 tracked：NV-DOC-EXT（只供 acceptor 知悉、不擋任何工作）。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不需要 acceptor |

## 1. 問題

DOC-4 的 R1 判 `Verdict: PASS`，沒有 finding；它提出一個契約適用性的 routing signal（治理 §4.2），required authority 是 Design Authority：

> Issue #46／SPEC-DOC §6.4 AC(5) 說「每一個連結與錨點都指向追蹤中的檔案或存在的標題」；同一 AC(1) 明文要求保留 YouTube，§4.3 又不允許對 YouTube／GitHub 發請求。AC(5) 是否只對 repo 內 destinations／anchors 要求 tracked-file／heading 證據，而保留自 BASE 的兩個 external URLs 以 NOT VERIFIED 記錄即可？若另要求外部可用性 evidence，應由哪一項具相應網路範圍的工作取得？

這也是 DOC-4 Executor 的 concern C-3。

## 2. 事實

- `0a2118f` 的 `README.md` 中，外部 URL 只有兩個，都在 BASE `5705674` 就已存在：
  1. `[Proposal 簡報影片（YouTube）](https://youtu.be/9ZBrHomaZoI)`：BASE 第 14 行與 `0a2118f` 第 26 行的整列逐字相同。
  2. `[yotsubamomo/aiot-classwork](https://github.com/yotsubamomo/aiot-classwork)`：BASE 第 34 行與 `0a2118f` 第 103 行中，這個 Markdown 連結逐字相同；同一句另加了 repo 內的連結 `docs/proposal/source/`，那屬 AC(5) 的 repo 內核對。
- `localhost:8501`、`127.0.0.1:8765` 是 How to Run 的指令說明，由 HR-10 的實際啟動核對；`DESIGN.md` 中的 `https://api.anthropic.com` 是既有的端點說明文字，不是連結。
- `0a2118f..HEAD` 沒有修改 `README.md` 或 `DESIGN.md`。

## 3. 裁決（CL-DOC-7）

**AC(5) 只對 repo 內的目的地與錨點要求「追蹤中的檔案或存在的標題」的證據；外部 URL 不需要可用性的證據。** 理由：

1. **AC(5) 的文字本身只能套用在 repo 內。** 「追蹤中的檔案」與「存在的標題」都是 repo 內的性質；外部 URL 在定義上既不是追蹤中的檔案，也不是本 repo 的標題。把 AC(5) 讀成也要求外部 URL 滿足它，會使 AC(5) 與同一張 Ticket 的 AC(1)（「保留 Proposal 的 PDF、PPTX、影片連結」）必然衝突：任何保留的 YouTube 連結都不可能通過。兩條 AC 能同時成立的讀法只有一種。
2. **SPEC-DOC 刻意不授權外部請求。** §4.3 與 §6.0 只允許 DOC-4 以 `pip` 連到 PyPI 與 `localhost` 的啟動檢查，「沒有其他對外連線」。要求外部可用性的證據會需要本 Spec 沒有授權、也不需要的網路範圍。
3. **外部連結的風險在「新增或改寫」，不在「保留」。** H-3 與 WD-6 關心的是文件新增了不實的宣稱或私人資訊；兩個外部連結原樣保留自 BASE，指向 acceptor 自己的 YouTube 影片與課程 repo，AC(1) 要求保留其中一個，另一個是既有的出處說明。所以 AC(5) 對外部 URL 的合理證據是：(a) 每一個外部 URL 都與 BASE 逐字相同，或是 AC(1) 要求保留的；(b) 沒有新增任何外部 URL；(c) 它們的可用性與內容記為 NOT VERIFIED。DOC-4 R1 第 5 節與第 8 節 NV46-EXT 已如此核對與記錄。

**CL-DOC-7（SPEC-DOC 的 clarification，治理 §5.3 第 2 類）**：§6.4 DOC-4 AC(5) 的「每一個連結與錨點都指向追蹤中的檔案或存在的標題」只適用於 repo 內的相對連結與錨點。外部 URL（`http://`、`https://`，不含 How to Run 指令中的 `localhost`／`127.0.0.1`，後者由 HR-10 核對）以下列方式滿足 AC(5)：與 BASE 逐字相同或為 AC(1) 所要求保留者；沒有新增外部 URL；可用性記為 NOT VERIFIED。SPEC-DOC 的任何 Ticket 與 SIA 都不得為核對外部 URL 發出網路請求。之後的 work item 若要新增外部連結，須在它自己的 derivation 中定出證據要求。

（依本次派工的指示，本 record 只 stage 本檔；CL-DOC-7 寫在本 record，不附加到 `derivation-spec-doc.md` §14。SIA 依 R-46-SIA-1 讀它。之後若需要把它轉錄到 §14，以附加的方式進行，不改變內容。）

**外部可用性的證據由誰取得：沒有 work item 需要取得。** 它不是 OC-1 或 SPEC-DOC 的完成條件。兩個連結都指向 acceptor 自己的公開內容；它們是否仍可開啟，acceptor 可以在 push 或發布時自行確認（RB-1、RB-2），記為 NV-DOC-EXT（第 5 節），不擋任何工作。

## 4. 對 #46 的影響

- **P6：** 本 record 是 orch-default §7 P6 所需的 RS46-01 determination；它確認 DOC-4 的實作與 R1 的核對方式都符合 AC(5)。#46 的 acceptance 判定（R1 PASS、blocking 0）不變。
- **Correction 與 R2：不需要。** 實作 `0a2118f` 不變；沒有任何文件或程式需要修改。
- **P8（worklog 結案，record-only）：** R-46-1。
- DOC-1～DOC-3 不受影響。

## 5. Requirements 與 tracked item

| ID | 對象 | 要求 |
| --- | --- | --- |
| **R-46-1** | DOC-4 Executor（P8 的 worklog 結案；record-only） | `docs/governance/records/worklog/issue-46.md` 以附加的方式寫明 C-3／RS46-01 的處置引用本 record（CL-DOC-7、NV-DOC-EXT）；不改寫既有內容，不修改 `README.md`、`DESIGN.md`。Orchestrator 不另派 Executor 時，以 run record 的註記代替 |
| **R-46-SIA-1** | SPEC-DOC 的 SIA | 依 CL-DOC-7 判 AC(5) 與 SDOC-AC 中連結的核對：repo 內的連結與錨點以追蹤中的檔案與存在的標題核對；外部 URL 只核對與 BASE 逐字相同或為 AC(1) 所要求、沒有新增，可用性維持 NOT VERIFIED；不發出外部請求 |
| **NV-DOC-EXT**（新 tracked） | acceptor（**只供知悉**；不擋任何工作） | `README.md` 中兩個外部連結（Proposal 簡報影片的 YouTube、`yotsubamomo/aiot-classwork` 的 GitHub）的可用性與內容 NOT VERIFIED。需要時由 acceptor 在 push 或發布時自行確認（RB-1、RB-2）；不需要任何 Agent 取得網路範圍 |

## 6. 是否改變 accepted 語義；boundary；escalation

**是否改變 accepted 語義：否。** CL-DOC-7 是 AC(5) 的讀法，使 AC(1) 與 AC(5) 能同時成立，屬治理 §5.3 第 2 類；它沒有放寬 repo 內連結與錨點的核對，沒有新增或刪除任何 AC，沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有豁免任何 audit。

**Boundary：在 OC-1 boundary 內。** **Acceptor：不需要**（NV-DOC-EXT 只供知悉）。

**Escalation：沒有。**
- E-DA/D1 不成立：只有一種讀法能使同一張 Ticket 的 AC(1) 與 AC(5) 同時成立，並與 §4.3、§6.0 的網路限制一致。
- E-DA/D2 不成立：本 DA 對 AC(5) 沒有被 FA ruling 推翻或被 Reviewer finding 爭議的先前決定；R1 以 routing signal 提出、沒有作 finding。

## 7. 執行紀錄

讀過：`docs/governance/records/audit/issue-46-c1-r1.md` 的章節標題、第 7 節（含 RS46-01 段）與第 8 節；run record 第 6 節事件 34～37；`docs/governance/records/worklog/issue-46.md` 中 C-3 的出現處；`derivation-spec-doc.md` 的 §4.3、§6.0、§6.4、§14（本 DA 先前所寫）；`decision-20261127-issue45-qda.md`（格式）。

執行：`git log --oneline -4`（HEAD `46f506d`）；`git show HEAD:docs/governance/records/audit/issue-46-c1-r1.md | sha256sum`（`92ecc359…4465`）；`git diff 5705674..0a2118f --stat -- README.md DESIGN.md`；`git show 5705674:README.md`、`git show 0a2118f:README.md`、`git show 0a2118f:DESIGN.md` 中外部 URL 的擷取與兩個連結所在行的比對；`git diff 0a2118f..HEAD --stat -- README.md DESIGN.md`（空）。沒有執行 pytest（本 record 沒有修改程式或文件）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令；沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求；沒有修改程式、測試、`README.md`、`DESIGN.md`、Issues、run record 或其他 records；沒有派工任何 subagent。只 stage 本 record，在 topic branch 作本機 commit（SA-1），不 push。

Decision (RS46-01): AC(5) 的「追蹤中的檔案或存在的標題」只適用於 repo 內的連結與錨點；外部 URL 以「與 BASE 逐字相同或為 AC(1) 所要求、沒有新增」滿足 AC(5)，可用性記為 NOT VERIFIED，不需要任何 work item 取得外部網路範圍（CL-DOC-7）；#46 的 P6 判定不變，不需要 correction 與 R2；新 tracked NV-DOC-EXT（acceptor 知悉）；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation。

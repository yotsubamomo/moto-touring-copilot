# Decision record — Issue #43（DOC-1）R1 的 routing signals RS43-01、RS43-02，與 C-2、C-4、C-6、C-7、F43-R1-01 的處置

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261126-issue43-qda`（v1） |
| 日期 | 2026-11-26 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第六個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261126-oc1-run6.md`（第 6 節事件 6、9；HEAD `f081dd2`，branch `oc1-run6-doc`） |
| Spec | SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md`，`055246d`） |
| 受審 subject | DOC-1（Issue #43）：BASE `0ccae48`，實作 commit `b1249e9`；worklog `docs/governance/records/worklog/issue-43.md` |
| 依據的 audit | `docs/governance/records/audit/issue-43-c1-r1.md`（Codex，cycle 1 R1，`Verdict: PASS`，blocking 0；本 DA 以 `git show HEAD:<path> \| sha256sum` 重算 SHA-256 `3ab562c9520eb6dee222449f5da8e606b64d853a31eff4d522c2ddfdc830aacc`，與派工所記相同） |
| **結論** | **RS43-01**：§9.3 節首的歷史標示與指向 §9.7 的說明**已滿足** RV-6 的 §9.3 部分；不修訂 DOC-1 的區段分配，`DESIGN.md` 第 1036 行不改（CL-DOC-1）。**RS43-02**：DOC-1 的 E-4 只要求全文掃描、把自己區段以外的命中如實分類並列給負責的 Ticket；`README.md` 第 3、20 行由 DOC-4 修正，**不是** DOC-1 結案的條件；分配與依賴不變（CL-DOC-2）。C-2 在契約內，併入新的 tracked item TI-DOC-CODE-1；C-4、C-6 在契約內（CL-DOC-3）；C-7 由 Orchestrator 更正引用；F43-R1-01 依 R1 的 disposition 以 worklog 的附加更正處理。**DOC-1 不需要程式或文件的 correction，也不需要 R2**；只需要 record-only 的 worklog 附加（R-43-1）。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation |

## 1. 問題

DOC-1 的 R1 判 `Verdict: PASS`，沒有 blocking finding，但提出兩個契約適用性的 routing signal（治理 §4.2），required authority 是 Design Authority：

1. **RS43-01（C-1）。** c131 的 RV-6 點名 `DESIGN.md`「§9.3 最小資料契約段」；SPEC-DOC §9.2 把 RV-6 判為「納入」並歸 DOC-1。但 DD-DOC-1 與 DD-DOC-4 只允許 DOC-1 在 §9.3 節首加一行指向 §9.7 的說明，§9.3 的內容不改。第 1036 行「驗證程式仍依 v0.2 檢查」仍在；第 1005 行已把整節標為 2026-11-15 的計畫與狀態。標為歷史並指向 §9.7，是否滿足 RV-6 的 §9.3 部分；若否，是否修訂 DOC-1 的分配、只允許改那一句。
2. **RS43-02（C-3）。** `README.md` 第 3 行的「由多個 Agent 分工規劃」與第 20 行的「P50 / P90 區間，和 Google Maps 兩輪車預估時間比較」仍是正面的過時說法；DOC-1 不得修改 `README.md`。E-4 要求「每一筆命中分類為保留或已修正，不得有未分類的命中」。DOC-1 的 E-4 是否只要求掃描並列交 DOC-4，或這四筆必須在 DOC-1 結案前修正；若後者，分配與依賴如何改。

另外處置 Executor 的 C-2、C-4、C-6、C-7 與 R1 的 Low finding F43-R1-01。

## 2. 裁決

### 2.1 RS43-01：RV-6 的 §9.3 部分已滿足（CL-DOC-1）

**已滿足；不修訂分配。** 理由：

1. **RV-6 的目的是不讓過時的實作狀態被讀成現況。** c131 第 4 節的原文：「文件同步之前，任何狀態報告都以程式與紀錄為準，不得引用 `DESIGN.md` §5 的『依 v0.2 檢查』作為現況，也不得宣稱文件已同步」；RV-6 的建議是「依實際狀態改寫」，並以「不得寫成路線目錄已依 v0.3 產生」劃出不能多報的界線。它要防的是**以舊句作為現況陳述**。
2. **第 1036 行在 DOC-1 之後不再是現況陳述。** 第 1005 行（DOC-1 #61）寫：「本節是 2026-11-15 寫定的計畫與當時的狀態，內容不修改；各模組與實驗的現況以 §9.7 為準（2026-11-26）」。這一行在 §9.3 的第一段之前，涵蓋整節；§9.3 本身的表格也以「狀態（2026-11-14）」標出日期。在這個框架下，「驗證程式仍依 v0.2 檢查」是 2026-11-15 當時為真的陳述，不是對 2026-11-26 的宣稱。RV-6 點名的其他位置（§5 v0.3 前言、契約 2 的 `kind` 列與不變條件 4、5、§9.1 `contracts` 列）都是現況段落，DOC-1 已依實際狀態改寫（R1 §5 第 326、426、436～439 行列與 §5.1 的 contracts 列核對成立）。
3. **只改那一句反而違反 DD-DOC-4 的目的。** DD-DOC-4 保留 §9.3、§9.4 的計畫內容，是為了讓它們維持一份有日期、前後一致的計畫紀錄（OC-1 §2.3、§4.2 引用的 12/5 凍結與捨棄順序也在這一節）。在一節標為「2026-11-15 的計畫與當時的狀態」的段落中單獨改寫一句為 2026-11-26 的現況，會使同一節混雜兩個時點，讀者無法分辨哪些句子是現況。§13.1～§13.5 中同類的歷史陳述（worklog C-8）依同一原則處理。
4. **H-3。** 判定第 3 項（「寫入或改變任何『已執行』『通過』『未執行』的陳述」）的風險在於讀者把舊狀態當成現況，或把新狀態寫成超出證據。第 1005 行的標示與 §9.7 的現況表消除前者；不改舊句不會產生後者。

**SPEC-DOC 的 clarification（CL-DOC-1）**：DD-DOC-1 分配給 DOC-1 的「§9.3、§9.4 節首的指向說明」，連同該說明把整節標為某一日期的計畫與狀態，即滿足 SPEC-DOC §9.2 歸給 DOC-1 的 tracked items 中點名 §9.3、§9.4 的部分（目前是 RV-6）。§9.3、§9.4 內的日期性狀態句不改；SIA 與之後的 audit 不得把它們當作現況陳述，條件是節首的標示存在且未被刪改。

### 2.2 RS43-02：E-4 對其他 Ticket 區段的命中只要求分類並列（CL-DOC-2）

**只要求掃描、如實分類並列給負責的 Ticket；不是 DOC-1 結案的條件。分配與依賴不變。** 理由：

1. **E-4 全文掃描的目的與修正的權限是兩件事。** E-4 要求掃描兩份文件**全文**，是為了每一張 Ticket 都看見整體的用語狀態，並讓最後的 SIA 有完整的對照；但 §6.0 與 DD-DOC-1 明確規定每張 Ticket 只能修改分配給它的區段。把 E-4 讀成「DOC-1 必須讓 `README.md` 沒有違規」會與 §6.0 衝突，而且使 DOC-1 的結案依賴一個它無權處理的區段。合理的讀法只有一種：每張 Ticket 修正自己區段內的命中，其他區段的命中如實列出，交給負責的 Ticket。
2. **修正已經有明確的負責者。** TI-APP-DOC-1（SPEC-DOC §9.1）與 DOC-4 的 AC(1) 已明文要求刪除「P50／P90 區間」「和 Google Maps 兩輪車預估時間比較」「多個 Agent 分工」等說法；第 3 行的「由多個 Agent 分工規劃、互相驗證」與第 20 行正是這些說法。SDOC-AC5 在最終 subject 上要求兩份文件全文沒有未分類的命中，所以這四筆在 SPEC-DOC 結案前一定要被修正。
3. **把 README 移到 DOC-1 沒有好處。** DOC-4 的 README 要摘要 DOC-1～DOC-3 的結果，而且 README 的每一個指令都要在全新環境實際跑過（HR-10）；README 的文字與實際執行在同一張 Ticket 中才能一起驗證。提前在 DOC-1 只改這兩行，會讓 README 在 DOC-4 之前處於部分更新、部分過時的狀態，並增加一次 README 的修改與審查，沒有減少任何風險。
4. **在 DOC-4 之前的中間狀態不是對外的宣稱。** 分支只在本機（RB-1），README 的公開由 acceptor 決定；中間 commit 的 README 與 BASE 相同，DOC-1 沒有新增任何過時的說法。

**SPEC-DOC 的 clarification（CL-DOC-2）**：E-4 的分類增加第三類「其他 Ticket 的區段（交 DOC-n）」：命中位在執行中的 Ticket 沒有被分配的區段時，該 Ticket **不得修改**它，只記錄位置、詞與負責的 Ticket，並寫明「未修正」。它是已分類的命中，不是「已修正」。「不得有未分類的命中」對每一張 Ticket 都適用；**全文沒有正面的違規說法**的要求只在最終 subject 上成立（DOC-4 的 E-4 與 SDOC-AC5）。DOC-4 的 E-4 不得再有第三類的命中（DOC-4 之後沒有其他 Ticket）。

DOC-1 worklog 附錄 A 的類別 G（`R:3` 多個 Agent、`R:20` P90、`R:20` P50、`R:20` Google）寫明「DOC-4 範圍、未修正」，符合 CL-DOC-2。

### 2.3 Executor 的 C-2、C-4、C-6、C-7 與 F43-R1-01

| 項目 | 裁決 | 依據 |
| --- | --- | --- |
| C-2：`src/moto_copilot/__init__.py` 第 3 行「Only the data-contract package exists so far. See DESIGN.md §9.1 for the planned modules.」（`9cc4773`，本 DA 以 `git show` 核對）已過時 | **在契約內**；不是 DOC-1 的缺陷。SPEC-DOC §2 與 §8.2 把程式中的模組說明排除在本 Spec 之外，§6.0 禁止修改 `src/`。C-8-2 的 `DESIGN.md` 部分已由 DOC-1 處理（R1 §4 AC(6)）。程式部分併入新的 tracked item **TI-DOC-CODE-1**（第 3 節） | SPEC-DOC §2、§6.0、§8.2；SPEC-APP phase acceptance §6「產物的變更控管」 |
| C-4：§9.1 新增三列（`plan/`、UI-0、M1-B Spike）的「範圍」欄是「—」 | **在契約內，接受。** DD-DOC-4 規定「範圍」欄不改；「範圍」欄表示 OC-1 §2.1 第 1 項所引用的 Must／Should 分類。這三列在 `873e37a` 的 §9.1 沒有分類，給它們 Must 或 Should 會改變 OC-1 引用的範圍（OC-1 §7），所以「—」加表下的「不新增 Must／Should」是正確的寫法。R1 已逐 cell 核對原有 15 列不變 | DD-DOC-4；OC-1 §2.1 第 1 項、§7 |
| C-6：「已實作（以合成資料測試）」以一個括號涵蓋同一句中列舉的一串模組 | **符合 ST-1，接受**（CL-DOC-3）。ST-1 要求的是範圍不被省略；同一句中一個括號緊接在明確列舉的清單之後，範圍適用於清單中的每一項，沒有省略。條件：清單中的每一項都屬 ST-1 的適用範圍，同一句或緊接的句子沒有使括號的範圍變得模糊的插入語。R1 已核對第 5、201 行符合 | SPEC-DOC §5.2 ST-1；R1 §4 AC(2)、§8 C-6 |
| C-7：Issue #43 內文末行寫「（commit 055246d）第 4 節」，SPEC-DOC §6.0 規定的引用是「第 5 節」 | **引用的轉錄錯誤，不影響任何 AC**：Spec 的路徑與 commit 唯一，DA 決定都在第 5 節，Executor 與 R1 都以第 5 節讀取。Orchestrator 依 OC-1 §4.1、D-3 更正 Issue #43 的末行為「第 5 節」，或在 run record 記錄這項差異；同時核對 #44～#46 的末行，有同樣的錯誤時一併處理（R-43-ORCH-1）。Issue 內文的雜湊改變時，run record 第 4 節記錄新舊雜湊 | SPEC-DOC §6.0「Issue 內文的組成」；OC-1 D-3 |
| F43-R1-01（Low）：worklog 寫「60 個 hunk」，`git diff -U0 0ccae48..b1249e9 -- DESIGN.md` 以 `^@@ ` 計數是 54 | **同意 R1 的 disposition**：DOC-1 Executor 在 P8 的 worklog 結案中附加更正（改為 54，或寫出可重現的另一種計數定義），不改寫既有內容。record-only（orch-default §7 P7），不改變受審 subject 的 identity，不需要 R2（R-43-1） | R1 §2；orch-default §7 |

C-5（§9.7 以文字指向，沒有錨點）與 C-8（§9.3、§13 的歷史狀態句）是資訊：C-5 由 DOC-4 知悉（R-43-DOC4-3），C-8 依 CL-DOC-1 處理。

## 3. 新的 tracked item

| ID | 內容 | Owner | Required authority |
| --- | --- | --- | --- |
| **TI-DOC-CODE-1** | 程式中過時的模組說明與註解，彙整既有項目：`src/moto_copilot/__init__.py` 第 3 行（C-8-2 的程式部分，本 record 的 C-2）、`src/moto_copilot/routes/__init__.py` 第 1 行（F-SIA-RTE-02）、`routes/coverage.py` 第 53～55 行（TI-RTE-26-1）、`app/mtc_app/page.py` 第 14～15 行與追問元件 key 的常數（TI-APP-PAGEDOC-1）、`validator/rule5.py` 的 L8、L9（R-32-DOC-3 的程式部分）。各項原本的處置（「下一個獲准修改該檔的 work item 一併處理」）不變；本項只是彙整，使 SIA 與之後的 derivation 能一次看見。修改它們不屬 SPEC-DOC；已 phase-accepted 的模組要修改時，須由 DA 在某份 derivation 內 derive，或由 acceptor 直接指示一個 Lightweight 單點修正（Bindings 第 4 節），修改後重跑完整 pytest。不是完成 OC-1 所必需 | DA | DA；單點修正需要 **acceptor** 的直接指示 |

## 4. Requirements

| ID | 對象 | 要求 |
| --- | --- | --- |
| **R-43-1** | DOC-1 Executor（P8 的 worklog 結案；record-only） | `docs/governance/records/worklog/issue-43.md` 以附加的方式：(a) 更正 F43-R1-01（hunk 數為 54，或可重現的另一種計數定義），不改寫第 34 行；(b) C-1、C-2、C-3、C-4、C-6、C-7 的處置引用本 record（CL-DOC-1、CL-DOC-2、CL-DOC-3、TI-DOC-CODE-1、R-43-ORCH-1）；(c) 寫明 RV-6 的 §9.3 部分依 CL-DOC-1 已滿足。不修改 `DESIGN.md`。Orchestrator 不另派 Executor 時，以 run record 的註記代替 (a)～(c) |
| **R-43-ORCH-1** | Orchestrator | 依 OC-1 D-3 更正 Issue #43 末行的「第 4 節」為「第 5 節」，或在 run record 記錄這項差異；核對 #44～#46 的末行並同樣處理；Issue 內文改變時在 run record 第 4 節記錄新舊雜湊。之後 DOC-2～DOC-4 的派工 pack 附上本 record 的 R-43-DOC\* |
| **R-43-DOC2-1** | DOC-2（#44） | E-4 依 CL-DOC-2：§3、§4.3、§8 以外的命中歸第三類「其他 Ticket 的區段（交 DOC-n）」，不修改；DOC-1 區段中的命中沿用 DOC-1 的分類，有改變時寫明 |
| **R-43-DOC2-2** | DOC-2（#44） | §8 的 Algorithm 1 與 §3 的歷史性段落不因 CL-DOC-1 而改寫；對照表中引用 §9.3、§9.4 時以 §9.7 為現況 |
| **R-43-DOC3-1** | DOC-3（#45） | E-4 依 CL-DOC-2：§11、§12 以外的命中歸第三類，不修改 |
| **R-43-DOC3-2** | DOC-3（#45） | §12 中引用 §9.3 的計畫或狀態時，以 §9.7 為現況，不把 §9.3 的日期性陳述寫成現況（CL-DOC-1） |
| **R-43-DOC4-1** | DOC-4（#46） | 修正 `README.md` 第 3 行「由多個 Agent 分工規劃、互相驗證」與第 20 行「P50 / P90 區間，和 Google Maps 兩輪車預估時間比較」（DOC-1 worklog 附錄 A 類別 G 的四筆），依 TI-APP-DOC-1 與 DOC-4 AC(1) 改為符合現況與已接受的 Scope Reduction 的說法 |
| **R-43-DOC4-2** | DOC-4（#46） | E-4 在 DOC-4 的 subject 上掃描兩份文件全文，**不得有 CL-DOC-2 第三類的命中**：`README.md` 與 §10 的命中修正或屬第一類，其他區段的命中沿用 DOC-1～DOC-3 的分類；任何仍是正面違規說法的命中停止並 route 至 Orchestrator（交回負責的 Ticket rework） |
| **R-43-DOC4-3** | DOC-4（#46） | C-5：README 連到 `DESIGN.md` 的章節時，只有在 GitHub 錨點的寫法可核對時才用錨點連結；不能核對時以章節編號的文字指向，並在 worklog 記 NOT VERIFIED（DOC-4 AC(5) 的連結核對照常） |
| **R-43-SIA-1** | SPEC-DOC 的 SIA | 依 CL-DOC-1 讀 §9.3、§9.4：節首的標示存在且未被刪改時，其中的日期性狀態句不是現況陳述；依 CL-DOC-2 判 SDOC-AC5（最終 subject 上沒有第三類與正面違規的命中）；TI-DOC-CODE-1 的項目不記為已涵蓋（SPEC-DOC §8.2） |

## 5. DOC-1 是否需要 correction 與 R2

**不需要。** R1 沒有 blocking finding；RS43-01、RS43-02 依本 record 裁決為 DOC-1 的實作符合契約（CL-DOC-1、CL-DOC-2），不要求修改 `DESIGN.md` 或任何文件。F43-R1-01 是 Low、record-only 的 worklog 附加（R-43-1），不改變受審 subject 的 identity（orch-default §7 P7）。所以 DOC-1 不需要 correction，也不需要 R2；本 record 是 orch-default §7 P6 所需的 routing signal determination。DOC-1 的結案仍由 Orchestrator 依 P1～P8 核對（含 R-43-1 的完成）。

## 6. 是否改變 accepted 語義；boundary；escalation

**是否改變 accepted 語義：否。**
- CL-DOC-1～CL-DOC-3 是 SPEC-DOC 的 clarification（治理 §5.3 第 2 類）：CL-DOC-1 說明 DD-DOC-1 的指向說明如何滿足 RV-6，CL-DOC-2 把 E-4 與 §6.0 之間唯一的合理讀法寫明，CL-DOC-3 說明 ST-1 的適用方式。它們沒有修改任何 AC、invariant 或 gate，沒有放寬 SDOC-AC5（全文沒有正面的違規說法在最終 subject 上仍然必須成立），也沒有改變區段分配、Ticket 依賴或高風險類別。
- 沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics；沒有新增 Must 或 Should；沒有豁免任何 audit；沒有 defer 任何 blocking finding。TI-DOC-CODE-1 只彙整既有 tracked items，不授權任何程式修改。

**Boundary：在 OC-1 boundary 內。** 本 record 沒有涉及 SPEC-DOC 範圍以外的修改。

**Acceptor：不需要。** TI-DOC-CODE-1 若要以單點修正處理，屆時需要 acceptor 的直接指示；本 record 不請求它。

**Escalation：沒有。**
- E-DA/D1 不成立。兩個 signal 各有兩種讀法，但都能由現有證據裁決：RS43-01 由 c131 第 4 節的原文（RV-6 防的是以舊句作為現況）、第 1005 行的標示與 DD-DOC-4 保留計畫紀錄的目的裁決；RS43-02 由 §6.0 的修改權限、TI-APP-DOC-1 與 DOC-4 AC(1) 的明文分配，以及 SDOC-AC5 在最終 subject 上的要求裁決。
- E-DA/D2 不成立。SPEC-DOC 的先前決定（DD-DOC-1、DD-DOC-4、E-4、§9.2 的 RV-6 歸屬）沒有被 FA ruling 推翻；R1 以 routing signal 提出、沒有作 finding，也沒有主張先前的決定錯誤，而是請 DA 說明它們的適用方式。

## 7. 受影響的 work items 與 evidence

- **DOC-1（#43）**：實作 `b1249e9` 不變；R-43-1（record-only）之後由 Orchestrator 依 P1～P8 判定結案。
- **DOC-2～DOC-4（#44～#46）**：派工 pack 附 R-43-DOC2-\*、R-43-DOC3-\*、R-43-DOC4-\*；Ticket 的 AC 不變。
- **SPEC-DOC 的 SIA**：R-43-SIA-1。
- **`derivation-spec-doc.md`**：新增 §14 Clarifications（CL-DOC-1～CL-DOC-3），以附加的方式寫入，上文不改。
- **Issues #43～#46**：R-43-ORCH-1。
- **TI-DOC-CODE-1**：新 tracked，owner DA。

## 8. 執行紀錄

讀過：`docs/governance/records/audit/issue-43-c1-r1.md` 全文；`docs/governance/records/worklog/issue-43.md` 的檔首、第 1、2、6、7 節的相關列、第 10 節、附錄 A；run record 第 5 節 frontier 與第 6 節事件 6、9；`DESIGN.md` 第 1003～1008 行與第 1030～1040 行（HEAD）；`README.md` 第 1～3、20 行（HEAD）；`decision-20261118-issue13-c131.md` 第 95～105 行（RV-6、RV-7 與 owner、時機）；`git show 9cc4773:src/moto_copilot/__init__.py` 的前 4 行；`derivation-spec-doc.md`（本 DA 先前的 derivation）。

執行：`git log --oneline -12`（HEAD `f081dd2`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；`sha256sum` 與 `git show HEAD:docs/governance/records/audit/issue-43-c1-r1.md | sha256sum`（兩者都是 `3ab562c9…aacc`）；限定在 `docs/governance/records/` 的搜尋。沒有執行 pytest（本 record 沒有修改程式或文件）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求；沒有修改程式、測試、FM-6、`DESIGN.md`、`README.md`、run record 或其他 records（`derivation-spec-doc.md` 只在檔尾附加 §14）；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-doc.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (RS43-01, RS43-02, C-2, C-4, C-6, C-7, F43-R1-01): §9.3 節首的歷史標示與指向 §9.7 已滿足 RV-6 的 §9.3 部分，第 1036 行不改，分配不變（CL-DOC-1）；E-4 對其他 Ticket 區段的命中只分類並列給負責的 Ticket，README 第 3、20 行由 DOC-4 修正，不是 DOC-1 結案的條件（CL-DOC-2）；C-2 併入 TI-DOC-CODE-1；C-4、C-6 接受（CL-DOC-3）；C-7 由 Orchestrator 更正引用；F43-R1-01 以 record-only 的 worklog 附加處理；DOC-1 不需要 correction 與 R2；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation。

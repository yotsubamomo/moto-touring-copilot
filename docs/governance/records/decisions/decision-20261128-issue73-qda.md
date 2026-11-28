# Decision record — DOC-6（#73）的 C-1～C-3

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-issue73-qda`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 261，HEAD `2141ab4`）；orch-default §7 P6（R1 之前） |
| Subject | 實作 `a5a138d`（`DESIGN.md`、`README.md`）；worklog `docs/governance/records/worklog/issue-73.md`（`769ada0`） |
| 依據 | `derivation-spec-doc.md` §5.3（DD-DOC-4）、§5.5（HR-\*）、§14 CL-DOC-7、§15.2、§15.3 DOC-6；`DESIGN.md`（`a5a138d`）§9.3 的節首說明；`decision-20261127-acceptor-authorizations.md`（D-3、D-19、D-21、D-22、D-26） |
| **結論** | 三項都在契約內；**#73 在 R1 之前不需要 correction**。C-3 另 derive 一個 Lightweight 項目 W-DOC-LIC（第二部分之前），附 D-19 適用的問題 Q-DOC-1 |

## 1. C-1：建立環境的步驟

**在契約內，不需要 correction。** §15.3 DOC-6 (4) 要求「已驗證的步驟（至少：建立環境、`pytest`、示範入口）」，同時 §15.2 要求「已驗證」的指令實際執行，而派工禁止網路。安裝套件需要 PyPI，所以這次不能重跑。HR-\* 的目的是文件不把沒有執行過的步驟寫成已驗證；Executor 的寫法符合它：安裝步驟放在新的小節「需要網路、本次沒有重新執行」，引用實際執行過的紀錄（2026-11-27 的全新環境，`issue-46.md` §8.1），並寫明 `pyproject.toml` 自那時起沒有變更。§15.3 的 (4) 讀作：建立環境的步驟以**最近一次有紀錄的實際執行**為依據，紀錄與目前的 `pyproject.toml` 相同時即可列入文件，標題照實寫明本次是否重跑。派工者在完整套件時的全新 venv 安裝，若 run record 明確記錄了安裝的指令與結果，DOC-8 可以把它加為較新的依據；本次不要求（事件 246 的紀錄沒有寫明安裝的指令）。

## 2. C-2：D-7 與 §9.3

**可以接受，不需要之後的指標。** §9.3 是 DD-DOC-4 的保留文字（計畫內容不改），節首已有 DOC-1 加的說明「本節是 2026-11-15 寫定的計畫與當時的狀態，內容不修改；各模組與實驗的現況以 §9.7 為準」（`a5a138d` 的 §9.3 第一行）。D-7、D-9 的句子寫在 §6.3 與 §9.7，讀者由這個說明就會被導到 §9.7。DOC-8 不需要在 §9.3 另加指標。

## 3. C-3：氣象署開放資料、Valhalla、Nominatim 的授權與出處

**第一部分以 NOT VERIFIED 呈現是正確的，R1 照常進行。** 本專案的紀錄中只有加油站資料（dataset 6065，W-SRC-STATIONS）與鄉鎮界線（dataset 7441，CL-WX-3）的授權紀錄；氣象署開放資料、公開的 Valhalla 伺服器與 Nominatim 的條款沒有任何紀錄，文件不能寫出沒有依據的授權或 attribution 的文字。CL-DOC-7 禁止文件 Ticket 以網路核對 URL，所以不在 DOC-6 中處理。

為了讓第二部分（DOC-8）能寫出正確的出處，另 derive：

| 項目 | 內容 |
| --- | --- |
| **W-DOC-LIC**（Lightweight） | 取得並記錄三個外部服務的使用條款與 attribution 的要求：(1) 中央氣象署開放資料平臺的使用規範與授權條款；(2) OpenStreetMap 的著作權與授權（ODbL）及 attribution 的寫法；(3) 本專案使用的公開 Valhalla 伺服器（`valhalla1.openstreetmap.de`）的使用條件；(4) Nominatim 的使用政策。每項只取它的說明頁一次（最多 6 個 GET，不重試；通用的 User-Agent；不送任何專案資料、座標或憑證）；只記錄條款的名稱、版本或日期、網址、attribution 的要求與使用限制（例如請求頻率、User-Agent 的要求），不複製條款全文。**另核對**本專案已有的使用（D-21 的 14 個 Nominatim 請求、D-22／D-26 的 18 個 Valhalla 請求、D-3 的氣象署請求）是否符合各政策；任何不符合的地方照實記錄並 route 至 DA（只作揭露，不另外送出請求）。worklog 進 git；網頁的原始內容放在 repo 外 `../doc-lic-raw/`，不進 git |
| 網路 | 只有上列服務的公開說明頁所在的主機（`opendata.cwa.gov.tw`、`www.openstreetmap.org`／`osmfoundation.org`、`valhalla1.openstreetmap.de` 或 FOSSGIS 的說明頁、`operations.osmfoundation.org`）；需要 Q-DOC-1 的授權 |
| 依賴 | Q-DOC-1 |
| Audit | 不需要另外的 audit（只有紀錄）；DOC-8 引用它時，DOC-8 的 R1 核對文字與紀錄一致 |
| 時點 | 第二階段之前或之後都可以，必須在 DOC-8 之前；與 E2 的資料工作不重疊（只寫自己的 worklog） |

**問題 Q-DOC-1（D-19 適用）：W-DOC-LIC 的網路請求**

> 文件要寫出氣象署開放資料、OpenStreetMap（經 Valhalla 與 Nominatim 使用）的授權與出處，但專案中沒有它們的條款紀錄。要怎麼做？
> - (A) Agent 取得這些服務的公開說明頁各一次（最多 6 個 GET、不重試、不送任何專案資料），只記錄條款的名稱、網址、attribution 的要求與使用限制，並核對本專案已有的請求是否符合；原始網頁放在 repo 外 (Recommended)
> - (B) 你提供條款與 attribution 的文字
> - (C) 不處理：文件維持 NOT VERIFIED

DOC-8 依 W-DOC-LIC 的紀錄寫出 README 與 `DESIGN.md` 的出處；W-DOC-LIC 沒有完成時維持 NOT VERIFIED。

## 4. 是否改變 accepted 語義；escalation

不改變：C-1、C-2 是 §15.3 的讀法；C-3 的 W-DOC-LIC 是新的 Lightweight 紀錄項目，不改變任何已接受的文件或契約。**Escalation：沒有。**

## 5. 受影響的 work items

#73（R1 照常，不需要 correction）；DOC-8（出處的依據、安裝步驟的較新依據可選）；W-DOC-LIC（新）；Q-DOC-1（新）。

Decision: #73 的 C-1（安裝步驟以最近一次有紀錄的實際執行為依據、標題照實寫明未重跑，在契約內）、C-2（§9.3 已有指向 §9.7 的節首說明，不需要另加）、C-3（第一部分維持 NOT VERIFIED；另 derive Lightweight 的 W-DOC-LIC 與 D-19 適用的 Q-DOC-1，建議 (A)）；#73 不需要 correction；沒有 escalation。

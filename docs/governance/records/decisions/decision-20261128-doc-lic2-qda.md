# Decision record — W-DOC-LIC-2 的五個事項

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-doc-lic2-qda`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 270，HEAD `4549b05`） |
| 依據 | `decision-20261128-doc-lic-qda.md`（C-1～C-10）；W-DOC-LIC 的 worklog `20261128-doc-lic.md`（`0efce61`）；W-DOC-LIC-2 的 worklog `20261128-doc-lic-2.md`（`e8a6fdb`；D-28 的 3 個 GET：#7 `wiki.osmfoundation.org` 回 301、沒有內容；#8 OSMF Terms of Use 200；#9 氣象署的使用說明 200）；W-SRC-ATTR（`d454328`、worklog `20261128-src-attr.md`，`dbf7e2c`）；D-29（Q-LIC-1 (A)） |
| **結論** | 不再送出網路請求；DOC-8 用 C-8 的後備做法；TI-LIC-UA 加一條；氣象署的請求上限維持 NOT VERIFIED，記為 TI-CWA-LIMIT；ETag 記為 Live Mode 的事項；audit 合併成一次。沒有給 acceptor 的問題；沒有 escalation |

## 1. 裁決

| # | 裁決 |
| --- | --- |
| **1** Attribution Guidelines | **用 C-8 的後備做法，不另外提問。** W-DOC-LIC-2 的紀錄顯示，W-DOC-LIC 提出的出處寫法已由取得的頁面確認（OpenStreetMap 的 copyright 頁、FOSSGIS 的說明頁、OSMF 的 Terms of Use）；再取得 Guidelines 的頁面只可能補上細節，不會改變 DOC-8 要寫的三項（標示 OpenStreetMap 與其貢獻者、表明 ODbL 並連到 copyright 頁、經 FOSSGIS 的 Valhalla 加 fixthemap 的連結）。所以 DOC-8 依已取得的頁面寫，並寫明「OSMF 的 Attribution Guidelines 頁沒有取得（請求被重新導向，依規則沒有跟隨）」。之後若產品介面（TI-OSM-ATTR、W-APP-WX）需要更細的顯示規則，由那個 work item 的 derivation 決定是否取得（屆時以 D-19 的問題提出，網址為 `https://osmfoundation.org/wiki/Licence/Attribution_Guidelines`） |
| **2** OSMF Terms of Use 與 User-Agent | **C-3 與 TI-LIC-UA 的裁決不變，另加一條。** Terms of Use 禁止的是使通訊的身分或來源被誤認；本專案送出的 User-Agent 是通用、沒有個人或專案資訊的名稱，沒有冒用他人或其他應用的身分，屬「不具名」而不是「冒名」。過去的請求已結束，照 C-3 揭露。**TI-LIC-UA 加一條**：之後若要對 OpenStreetMap 系的服務（Nominatim、FOSSGIS 的伺服器、OSM 的網站）送出請求，User-Agent 不得使用看起來像瀏覽器的字串（例如以 `Mozilla/5.0` 開頭），而且識別資訊的內容仍屬 acceptor 的決定 |
| **3** 氣象署使用說明頁連結的三份 PDF | **維持 NOT VERIFIED，現在不取得。** 本專案到目前為止對氣象署的請求數很少（W-SRC-PROBE、W-SRC-PROBE-2 與之後 W-E2-WX 的最多 10 個），遠低於任何合理的上限；不需要為了陳述而再送出請求。DOC-8 寫「每個授權碼的請求上限：NOT VERIFIED（使用說明所連結的文件沒有取得）」。記為 **TI-CWA-LIMIT**（owner DA）：產品若要在 Live Mode 中即時取得預報（W-PLN-ACQ），它的 derivation 必須先取得並記錄這些限制，再決定請求的頻率 |
| **4** ETag 的快取 | **只記錄。** 它屬檔案下載的 API；Live Mode 是否使用條件式的請求，由 W-PLN-ACQ 的 derivation 與 TI-CWA-LIMIT 一起決定 |
| **5** Audit 的範圍 | **確認合併成一次 independent audit**（取代分開的兩次），範圍：(a) `20261128-doc-lic.md` 與 `20261128-doc-lic-2.md` 的表與結論，依它們記錄的原始頁雜湊與 run record、W-E2-GEO、W-E2-ROUTE 的請求紀錄核對（D-21、D-22／D-26、D-27、D-28 的實際請求數；#7 的 301 沒有被跟隨）；(b) `20261128-src-attr.md` 與 `experiments/cwa_probe/results/ATTRIBUTION.md` 的文字與 `decision-20261128-doc-lic-qda.md` C-2 逐字相同；(c) 兩份 worklog 與兩個 decision record（`decision-20261128-doc-lic-qda.md`、本 record）之間沒有矛盾，D-29 的回答與 C-6 一致；(d) 紀錄中沒有條款的全文、私有內容、座標或憑證。不送出任何網路請求；可以唯讀 repo 外 `../doc-lic-raw/` 的檔以重算雜湊（不讀出內容、不寫進 record）。在 DOC-8 之前結案 |

## 2. 交接

- DOC-8：出處的寫法依第 1 項；氣象署的請求上限依第 3 項寫 NOT VERIFIED；過去的請求頻率與 User-Agent 依 `decision-20261128-doc-lic-qda.md` C-1、C-3 的說法；W-SRC-ATTR 的 `ATTRIBUTION.md` 與 W-E2-BANK 的 `experiments/e2/bank/ATTRIBUTION.md`（D-29）是文件引用的出處檔。
- 新的 tracked item：TI-CWA-LIMIT（第 3、4 項）。TI-LIC-UA 增加第 2 項的一條。

## 3. 是否改變 accepted 語義；escalation

不改變。沒有給 acceptor 的問題。**Escalation：沒有。**

Decision: Attribution Guidelines 不再取得，DOC-8 用後備做法並寫明沒有取得；Terms of Use 不改變 C-3（不具名不是冒名），TI-LIC-UA 加「不使用像瀏覽器的 User-Agent」；氣象署的請求上限維持 NOT VERIFIED（TI-CWA-LIMIT 交 W-PLN-ACQ）；ETag 只記錄；W-DOC-LIC、W-DOC-LIC-2、W-SRC-ATTR 合併成一次 audit；沒有問題；沒有 escalation。

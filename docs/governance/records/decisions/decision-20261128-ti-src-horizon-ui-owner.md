# Decision record — TI-SRC-HORIZON 的介面部分由誰負責

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-ti-src-horizon-ui-owner`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 258 之後）：DOC-5（#72）的 C-3（`docs/governance/records/worklog/issue-72.md`）的歸屬 |
| 依據 | `derivation-spec-src.md` CL-SRC-30 (5)（TI-SRC-HORIZON：`DESIGN.md` 的 Limitations 與介面說明）；`derivation-spec-wx.md` 第 12 節 TI-WX-APP 與第 16.3 節；`derivation-spec-doc.md` §15；`decision-20261128-spec-wx-phase-acceptance.md` 第 6 節；`app/mtc_app/results.py` 的 `render_weather` 與 `app/mtc_app/texts.py` 的 `TX_APP_WEATHER_NONE`（「這次的結果沒有逐段的天氣資料，這裡不顯示降雨機率。」） |

## 1. 問題

CL-SRC-30 (5) 要求「規則 3 只能在預報有值的期間內判定（一次觀測約為取得之後 4 天），之後是 UNKNOWN」同時寫在 `DESIGN.md` 的 Limitations 與介面的說明。DOC-5 已寫了 Limitations 的一列（§12 N-3，`63335d5`）；介面的說明屬 `app/`，不在 SPEC-DOC 的任何 Ticket 內。這一半由誰負責？

## 2. 裁決

**介面的說明併入 TI-WX-APP，在 W-APP-WX 的 derivation 中成為一項 AC；不另開 work item，也不在第二階段之前修改 `app/`。**

1. **理由**：這句說明描述的是逐段的降雨機率與規則 3 的判定在介面上的意義，只有在介面顯示天氣時才有對象。目前的介面不顯示任何降雨機率（`render_weather` 對非空的 `weather` 拒絕，畫面顯示 `TX_APP_WEATHER_NONE`），正式入口也沒有規則 3 的提供者（`app/mtc_app/backend.py` 的 `rule3` 元件缺少時不能規劃），所以現在的介面沒有會誤導的陳述。把說明與天氣的顯示放在同一個 work item（W-APP-WX）中，文字才能放在實際顯示降雨機率與規則 3 的位置，而且與顯示一起審查。
2. **W-APP-WX 的 derivation 必須包含**（記入 TI-WX-APP）：介面顯示逐段天氣或規則 3 的結果時，同一畫面有一句固定文字，說明規則 3 只能在預報有值的期間內判定、之後是 UNKNOWN，並且不把它寫成可以判定一週內的天氣；固定文字的確切內容與位置由 W-APP-WX 的 derivation 依 G3 Frozen Baseline 與 `docs/ui/UI_CR01_DELTA.md` 決定（新的固定文字需要 acceptor 確認時照 D-19 提出，附建議選項）。
3. **在 W-APP-WX 完成之前**：DOC-8（W-DOC-FINAL 第二部分）在 `README.md` 與 `DESIGN.md` §9.7 寫明「介面目前不顯示逐段的降雨機率；規則 3 可判定期間的限制見 §12」，使限制在文件中可見；不寫成介面已有該說明。
4. **凍結**：`app/` 不在 EF-6、也不在 FM-6 之內，但 W-APP-WX 屬第二階段之後的工作（`decision-20261128-spec-wx-phase-acceptance.md` 第 6 節），本裁決不使任何檔在第二階段之前被修改；R-S2 不受影響。

## 3. 是否改變 accepted 語義；escalation

不改變：CL-SRC-30 (5) 的要求不變，只指定 owner 與時點。沒有給 acceptor 的問題。**Escalation：沒有。**

## 4. 受影響的 work items

TI-SRC-HORIZON（介面部分 → TI-WX-APP／W-APP-WX；文件部分已由 DOC-5 完成）；TI-WX-APP（增加第 2 節第 2 項）；DOC-8（第 2 節第 3 項）；DOC-5（C-3 由本 record 處理，不需要 correction）。

Decision: TI-SRC-HORIZON 的介面部分併入 TI-WX-APP，由 W-APP-WX 的 derivation 以固定文字的 AC 處理（第二階段之後）；在那之前 DOC-8 在文件中寫明介面不顯示降雨機率；不修改 `app/`、EF-6 或 FM-6；沒有 escalation。

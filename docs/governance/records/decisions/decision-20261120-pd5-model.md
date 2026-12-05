# Acceptor decision — PD-5：LLM 模型選定為 Claude Sonnet 5.5

| 欄位 | 內容 |
| --- | --- |
| 決定者 | **acceptor（專題負責人）**，2026-11-20 在對話中回覆：「選 Sonnet 5.5」。本檔由無角色的主 session 轉錄（Bindings §3.5），轉錄者不取得任何 authority |
| 對應的待決事項 | PD-5「LLM 供應商與模型」（`DESIGN.md` §13.1 待決事項表；期限 M2 11/30）。供應商先前已定為 Anthropic |
| 依據 | W-C3 第二次真實 API 執行（`experiments/llm_smoke_test/results/c3-real-2026-11-20-run2.json`，commit `fdff1d0`）。worklog 為 `docs/governance/records/worklog/20261120-c3-smoke.md`；independent audit 為 R1 `audit/20261120-c3-smoke-c1-r1.md`（BLOCKING，治理紀錄缺口）與 R2 `audit/20261120-c3-smoke-c1-r2.md`（PASS） |
| 結論 | Planner 使用 **`claude-sonnet-5-5`** |

## 1. 依據的證據（摘要，詳見 worklog 第 9 節）

| 模型 | 是否達標（`meets_bar`） | Smoke L2～L6 | Dev P1～P4 | 估計花費 |
| --- | --- | --- | --- | --- |
| `claude-sonnet-5-5` | 是 | 全部通過 | 全部通過 | US$0.243 |
| `claude-haiku-5-5` | 否 | 全部通過 | P1 8/9 | US$0.014 |
| `claude-opus-5-5` | 未測（依程式規則：已有模型達標就停止） | — | — | — |

證據的限制：
- 工具是模擬的，每個案例只重複 3 次，樣本很小。
- 花費是依 token 數估算的，不是帳單。
- 這不是 E1／E2 的結果，也不是產品驗證。

## 2. 這項決定**不**涵蓋的事項

- **C3 整體還沒有 PASS**：氣象署授權碼還沒申請（acceptor，RB-3）。
- **API 預算**：開發、Demo 與 E2 的 API 支出都沒有授權（RB-4；`DESIGN.md` 中整體預算上限 US$30 是「暫列」）。G-PLN 的實作與測試在新的支出授權之前，只能使用 mock 或不呼叫 API 的測試。
- **文件同步**：`DESIGN.md` 中 PD-5 寫的「尚未選定」等文字沒有在此修改，留給 G-DOC，或由 acceptor 另行指示。

## 3. 給後續 derivation（G-PLN）的技術須知（不是裁決）

Sonnet 5.5 的 API 行為與舊模型不同，G-PLN 由 DA derive 時需要納入：
- 不接受 `thinking: {type: "disabled"}`；要關閉思考，只能用 `{type: "between_tools"}`，而且 effort 須在 `high` 以下。
- 不接受強制的 `tool_choice`（`any`／`tool`）；只能用 `auto`，搭配 `strict: true` 或 structured outputs。
- effort 的預設值是 `high`，各等級的意義已重新校準。
- 安全分類器可能以 `refusal` 停止；是否使用 server-side `fallbacks` 要另外決定，因為 fallback 會讓別的模型回答，與「使用一個指定模型」的設計可能衝突。

Decision (acceptor): PD-5 — Planner LLM = `claude-sonnet-5-5`（2026-11-20）。

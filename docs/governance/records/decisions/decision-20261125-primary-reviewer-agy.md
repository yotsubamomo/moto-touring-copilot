# Acceptor decision：自 12 月起以 agy 擔任 `primary_reviewer`

| 欄位 | 內容 |
| --- | --- |
| 決定者 | **acceptor**（專題負責人），2026-11-25 在主 session（`4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）提出與回答。本檔由主 session 轉錄（Bindings §3.5），轉錄者不取得任何 authority |
| 起因 | acceptor 原文：「codex 在12月後會變成chat/codex共用 我要調整專案的primary reviewer ，預計換成使用agy  ，在繼續之前確認這個」 |
| 現況 | Bindings m3 的 O-6 授權 Codex 為 `primary_reviewer` 的 preferred mapping（第 3.3 節）；Claude path 為 R-PR（Opus 5.5／`high` → Fable 5.2／`high`）。Codex 目前因 usage limit 在 2026-11-26 17:38 之前不可用（Run 5 事件 7） |
| 主 session 的查證（2026-11-25） | 本機有 `agy` 1.5.16（`C:/Users/yotsu/AppData/Local/agy/bin/agy`）。它支援非互動的 `--print`、`--model`、`--effort`、`--mode`、`--sandbox`、`--output-format stream-json` 與 `--log-file`。`agy models` 列出 Gemini 4 Neon／Carbon／Argon／Hydrogen、Gemini 3.8 Flash、Claude Opus／Sonnet 5.5 與 GPT-OSS 120B 等 model。**以下事項 NOT VERIFIED，留給 qualification probe 確認**：agy 是否留下可核對每一回合實際 model 與 effort 的紀錄；檔案存取能否限制在 audit worktree 內；非互動模式下自行寫 record 需要哪些權限設定 |

## 1. acceptor 的回答（原文，來自主 session 的選項提問）

| 問題 | 回答 |
| --- | --- |
| 從什麼時候開始用 agy | 「12 月起才換」 |
| 固定用哪個 model | 「gemini-4-neon-medium」 |
| 資料外送與費用 | 「授權，範圍同 O-6」：只送追蹤中的 repo 內容與 bounded pack；私有資料（`data/`、GPX）與憑證一律不送；用量計入 acceptor 的 Google 方案，不動用 Anthropic API 額度（RB-4） |

## 2. 這項決定的效果與還沒有生效的部分

1. **到 2026-11-30 為止規則不變**：Bindings m3 仍然有效。Codex 在 11/26 17:38 恢復可用後，`primary_reviewer` 回到 Codex；不可用時依 R-PR 走 Claude path。
2. **改用 agy 需要新的 Bindings 版本 m4**。m4 要做三件事：
   - 新增一個 override（暫稱 O-7），以 agy、`gemini-4-neon-medium` 擔任 `primary_reviewer` 的 preferred mapping，2026-12-01 起生效；
   - 移除 O-6（Codex）；
   - 依 Profile v2.4 §5 的 Codex 段，寫明呼叫機制、model 與 effort、binding 證據、存取紀錄與 self-written record 的方式。

   m4 須經 acceptor 針對其 commit 接受才生效。
3. **qualification probe**：m4 接受之後、第一次正式派工之前，做一次 qualification probe，結果記在 `binding-verification.md`。未通過前，`primary_reviewer` 解析為 Claude path（Opus 5.5／`high`）。
4. **effort**：model id `gemini-4-neon-medium` 本身指定 Medium，與 m3 的 Primary Claude path（`high`）不同。這是 acceptor 的選擇，m4 照此記載。實際觀測到的 effort 以 probe 為準。
5. **diversity**：Gemini 與 Executor（`claude-opus-5-5`）不同 vendor。本專案仍不宣告 diversity 關係（Bindings §5），audit record 的 (b) 欄照實記載 model。

Decision (acceptor): 2026-12-01 起以 agy（`gemini-4-neon-medium`）擔任 `primary_reviewer`，資料與費用範圍同 O-6；須以 Bindings m4 落實並通過 qualification probe。

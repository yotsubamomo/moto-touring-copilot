# Acceptor decision — UI Delta Gate（UI-0 Mock-data Skeleton）：PASS／ACCEPTED

| 欄位 | 內容 |
| --- | --- |
| 決定者 | **acceptor（專題負責人）**。本檔由無角色的主 session，依 acceptor 在 2026-11-20 對話中的明確指示（「請依既有治理將此裁決寫入適當的 Gate／Run Record，保留證據路徑及裁決依據」）轉錄（Bindings §3.5）。轉錄者不取得任何 authority，本檔的判斷全部屬於 acceptor |
| 裁決日期 | 2026-11-20 |
| 對應的 gate | UI Delta Review（`DESIGN.md` §9.6；OC-1 §4.2；AB-8 的另一項證據）。`decision-20261118-spec-ui0-phase-acceptance.md` 把它列為 **UDR**，未進行，owner 是 acceptor |
| 受檢對象 | `app/ui0_mock_app.py` 等 UI-0 Skeleton（Issue #12、SPEC-UI0 v1，已 phase-accepted），以及修正 commit `54aa0c3`（branch `ui0-primary-color-theme`） |
| 結論 | **UI DELTA GATE — PASS／ACCEPTED**；UI-0 Mock-data Skeleton 正式 ACCEPT |

## 1. 經過

1. **UI Delta Review 的操作驗證**（2026-11-20）。acceptor 先檢視初始畫面，再指示以實際瀏覽器做 8 項操作驗證。
   - 驗證在 HEAD `fb80af8` 上進行，證據是 `docs/review/ui-delta-review-20261120/README.md` 與其 25 張截圖。
   - 發現一項偏離：主要按鈕是紅色 `#C53948`，不是 G3 規範的 `#1E40AF`。
2. **第一次裁決：ACCEPT WITH FIXES。** 唯一的 Blocking Finding 是主要操作色偏離 G3 Design System。acceptor 要求最小範圍修正，不增加完整的 review cycle。
3. **修正**（Lightweight work item，`gov-executor`）。
   - 修正 commit：`54aa0c3`（設定與回歸測試）。
   - 紀錄 commit：`f368c7e`、`9f5daba`（worklog `docs/governance/records/worklog/20261120-ui0-primary-color.md`）。
   - 驗證證據：`docs/review/ui-delta-review-20261120/fix-primary-color/README.md`，以及 Before／After 截圖與色碼量測 JSON。
4. **最終裁決：PASS／ACCEPTED**，見第 2 節。

## 2. 裁決原文（acceptor，2026-11-20）

<<<
Acceptor 最終裁決：
UI DELTA GATE — PASS / ACCEPTED
裁決日期：2026-11-20。
已檢視 ui-delta-review-20261120.zip，包含 UI-0 原始瀏覽器截圖、fix-primary-color/README.md、修正前後截圖及色碼量測 JSON。
確認事項：

1. 唯一的 Blocking Finding（主要操作色偏離 G3）已修正。
2. Streamlit primaryColor 為 #1E40AF，符合 G3 UI_DESIGN.md。
3. 主要按鈕、Radio、Tabs 與焦點色已一致。
4. FEASIBLE／PASS、CONDITIONAL、INFEASIBLE／FAIL、UNKNOWN 及模擬資料的狀態色保持不變。
5. 接受提供的 375 px、對比及回歸測試證據。
6. 原有 Low 與 NOT VERIFIED 項目維持，不擴張驗收結論。
7. UI-0 Mock-data Skeleton 正式 ACCEPT，UI Delta Gate PASS。

請依既有治理將此裁決寫入適當的 Gate／Run Record，保留證據路徑及裁決依據。
Evidence ZIP SHA-256：
c71e844a995cefc21cd9b7e7d7c70f1d3a5907522ef1215d8d756cdf71a6104e
下一階段：

* G-APP 的 UI Gate 阻擋正式解除。
* 可以依 OC-1 與現行 Bindings 啟動 G-APP Derivation 與 Formal Implementation。
* 正式 UI 須接入真實後端並完成自己的驗收，不得將 Mock-data Skeleton 的 PASS 當成正式整合 PASS。
* 不修改 G3 Frozen Baseline。
* 不需要再安排本次 UI Delta 的額外審查。

本裁決沒有授權 Push、PR、Merge、私有資料存取或新增 API 支出。
>>>

## 3. 證據與裁決依據

| 項目 | 位置與識別 |
| --- | --- |
| acceptor 檢視的 ZIP | `docs/review/ui-delta-review-20261120.zip`，SHA-256 `c71e844a995cefc21cd9b7e7d7c70f1d3a5907522ef1215d8d756cdf71a6104e`（acceptor 提供）。轉錄者重算本機檔案的雜湊，**與 acceptor 提供的值相同**。ZIP 內有 44 個檔案，逐檔 SHA-256 都和證據資料夾中的同名檔案相同。ZIP 本身沒有放進 git（與資料夾重複），留在工作目錄，未追蹤 |
| repo 內的證據資料夾 | `docs/review/ui-delta-review-20261120/`：UI Delta Review 的 25 張截圖與 `README.md`；`fix-primary-color/` 下有修正前後各一組截圖、4 份色碼 JSON 與 `README.md` |
| 證據資料夾的檔案清單與雜湊 | `docs/review/ui-delta-review-20261120/SHA256SUMS.txt`（44 個檔案）。清單檔本身的 SHA-256 是 `619d62e2a1608ea2e5a4001ab8060bdd2a8f4ce82a63189ba59b18b847e0bd3a`。其中 `README.md` 是 `d16e1e7b…2733`，`fix-primary-color/README.md` 是 `b8cc3638…c354`。清單列出的 44 個檔案就是 ZIP 的 44 個檔案（逐檔相同）。另有兩個由 hook 寫入的 `receipts.jsonl`，原本被誤放在這個資料夾中；它們不是證據，已移回 repo 根目錄的 receipt 紀錄（該路徑已列在 `.gitignore`） |
| 修正 | `.streamlit/config.toml` 的 `[theme] primaryColor = "#1E40AF"`；回歸測試 `tests/test_streamlit_theme.py`；pytest `4791 passed` |
| 修正的工作紀錄 | `docs/governance/records/worklog/20261120-ui0-primary-color.md`（Lightweight；依 Bindings §5 未要求 independent audit，所以沒有 audit PASS） |

## 4. 維持不變的事項（acceptor 確認事項第 6 項）

- **NOT VERIFIED 的項目**：見 `docs/review/ui-delta-review-20261120/README.md` 第 4 節。這次裁決沒有把它們改成 PASS。
  - 路線錯誤 11b～11g 的個別畫面，以及沒有截圖的情境；
  - 作業系統原生檔案對話框中只用鍵盤多選 GPX（K3-B／NV-C）；
  - 日曆彈窗在其他瀏覽器、作業系統與輔助技術上的行為；
  - 實際的手機裝置。
- **非阻擋事項**：追問後表單不回填行程型態（O-1），acceptor 接受為非阻擋事項，沒有修改。
- **既有的 Low 與 tracked items**：沒有因本裁決改變，包括 C-5～C-7 與 SPEC-UI0 phase acceptance 列出的其他項目。

## 5. 對之後工作的影響（依裁決原文）

- **G-APP**：UI Gate 的阻擋解除（`DESIGN.md` §9.6：UI Delta Review 通過之前不開始正式的介面與後端整合）。G-APP 可以依 OC-1 與現行 Bindings 進行 derivation 與 Formal implementation；何時啟動由 acceptor 指示。
- **正式 UI 的驗收**：正式 UI 必須接入真實後端並完成自己的驗收。Mock-data Skeleton 的 PASS 不等於正式整合 PASS。
- **G3 Frozen Baseline**：不修改。
- **本次 UI Delta**：不再安排額外審查。
- **沒有授權的事項**：push、PR、merge、私有資料存取、新增 API 支出（RB-1、RB-4、RB-7）。

Decision (acceptor): UI DELTA GATE — PASS / ACCEPTED（2026-11-20）。UI-0 Mock-data Skeleton 正式 ACCEPT；G-APP 的 UI Gate 阻擋解除；Low 與 NOT VERIFIED 項目維持。

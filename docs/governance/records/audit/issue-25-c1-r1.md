# Issue #25 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`；acceptor 接受 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-RTE v1 §3、§4.1、§4.3–4.6、§4.9–4.10、§6.0、§6.2、§13 → Issue #25；另含 R-25-1、CL-RTE-1／3／4 的三份 decision records |
| Subject | 此專用 worktree 的 detached HEAD `93861554605026afb5d84280ec46c24eb40a6fae`；BASE `2b18295f4bc04ce8e537928e653a32ab99420542`；implementation commit `8cc1e7a70824128a6ecdd49c4c89579f186337f1` |
| Audit kind | **Ticket independent audit, R1, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`（Codex） |
| 日期 | 2026-11-20 |
| Issue 來源 | 派工 pack 的 verbatim body；其識別雜湊 `36cb0e9cdf86ebdcd7642829deada8e46bcaa3027ef826d61d40c10037ecc984` 與 run record §4 一致。本次未向 GitHub 取得或重新核對遠端 body |

## 1. Assurance：independence 與 model observation 分開記載

| Assurance | 滿足方式與證據邊界 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，只收到本次 bounded pack；未繼承 Executor 對話、推理或結論。worklog 中的 PASS、DONE_WITH_CONCERNS 與 concerns 均當作待查主張，以下由原始程式、契約、git 與自行執行的檢查形成判斷。 |
| Verifiable binding | 依 Bindings m3 §3.3(1)、(3)，由 **dispatcher** 核對本次全部 rollout turn_context，將 session、實際 model／effort／sandbox、record hash 及存取紀錄核對結果記入 `run-20261118-oc1-run3.md` 的本次 #25 R1 dispatch／binding event。此 subject 的派工定位是該 run §5 frontier 第 14 列（第 89 行，「R1 進行中」）及 §6 **事件 95**（第 192 行，Executor 回收與本次 R1 的前置事件）。目前 snapshot 的事件表止於 95，**尚無本次 R1 binding 回收事件可引用，不虛構事件編號或觀測結果**；dispatcher 採用本 record 前須追加該 event 並依 §3.3 核對，未完成前不得把 binding gate 記為已通過。Reviewer 未讀 worktree 外的 rollout 或登入資訊。 |
| Autonomous access | 自行讀取此 worktree 的契約、完整新增程式與測試、依賴介面、git diff／log，執行完整測試與額外合成探測；未受限於 Executor 摘要。未讀取、列出或搜尋私有資料或憑證，沒有存取其他 checkout。 |
| Self-written record | 本檔由本次 Codex 自行撰寫，是唯一新增的檔案；未修改 implementation、tests、契約或既有 record，未 stage／commit。dispatcher 只能依 Bindings 原樣回收及核對 hash。 |
| Model observation | Executor：run §6 事件 95 記錄 agentId `a267c3c7341a6b040`，全部 211 則 assistant 訊息的觀測集合只有 `(claude-opus-5-5, high)`。Primary：本 session 是 **Codex**；本次完整 runtime model／effort 的正式證據由上述 dispatcher event 承載，不能用 qualification probe 或先前 #24／#26 的 model 取代。**no model diversity claim**。 |

Bindings m3 與 qualification 的既有有效性見 `project-bindings.md` §8.2(7)、`binding-verification.md` 第 17、18 列；它們不單獨證明本次 assignment binding。

## 2. Findings 與判定邊界

**沒有 blocking implementation finding，亦沒有另列的 non-blocking implementation finding。** 下節 Q-DA-25-01 是契約語義的 routing signal，依治理 §4.2 不作 implementation finding，不自行增加 requirement 或指示改變雜湊範圍。

此判斷不等於 Ticket completion、SPEC-RTE phase acceptance、AB-1／6／10／13 全部 PASS 或 release authorization。尤其 orch-default §7 P6 的 design-question decision，以及本次 dispatcher binding，仍須各自完成。

## 3. Q-DA-25-01：AC(8) 的「任何一座沿線站不同」與 RC-3 明定雜湊範圍

- **來源／證據**：`derivation-spec-rte.md:91`（RC-3）與 `:228`（§6.2 AC(8)）；`checkpoints.py:506`；worklog D-25-10、C-25-2；Reviewer 額外探測 A4。
- **觀察**：同一份合成路線、相同 `station_snapshot_version`、相同站代號與名稱，把站沿線移動 10 m 而仍落在同一邊界，兩次輸出的 `checkpoints` 與 `catalog_version` 完全相同。輸入的站位置確實不同；原因是 RC-3 的列舉範圍不含站的原始座標，並非 hash collision。
- **歧義**：若 AC(8) 的「站不同」涵蓋原始座標的任何差異，便不能同時滿足 RC-3 的明定公式；若指生成的 checkpoint 內容不同，現實作符合。RC-4 也未在此定義「站座標變動時呼叫者必須更換 station_snapshot_version」的可驗收前提，不能由 Reviewer 或 Executor 補上。
- **Required authority／owner：Design Authority**。請以 decision record 確定 AC(8) 的適用範圍與 RC-3／RC-4 的關係；若要改變公式，須由 DA 確定契約變更與後續實作／驗證範圍。本 record 不代選方案。
- **Disposition**：Orchestrator route DA（P6）；現階段只確認 RC-3 的實作與明確的版本測試成立，**不把 AC(8) 的廣義文字無條件標 PASS**。這不是要求 acceptor 核准一般實作，也不授權新 cycle。

可重現的核心條件：以 0°N、0°E 附近公式產生的 4 km 東向單向折線（每 50 m 一點），同站先在沿線 1000 m、再在 1010 m；`station_ref = SYN-AUDIT-A`、`name = Synthetic Audit`、`station_snapshot_version = SYN-AUDIT-v1`、`category_scheme = curv-tercile-80-250` 不變。兩者皆經真實 `build_catalog`，未替換版本計算或 RTE-1。

## 4. Scope、來源與 git 核對

已讀：root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3、qualification 紀錄；生效治理 v2.2 §2.2–2.3、§3.8、§4.1–4.7；impl-default v2 §6–7、orch-default v2.2 §6–7；OC-1；SPEC-RTE（尤其 RC／FP／WP／CN、共通 E-1–E-7、§6.2 與 §13）、三份 CL-RTE decision records、高風險定義 §3、§5；run §6 事件 72–95、worklog 全文。對照 `DESIGN.md` 的路線資料流、契約 2 與依賴，SPEC-001 §2、7.11 及 S21／38／41／81，SPEC-R1 CL-R1-5／7 與共用介面。

程式核對包含 `checkpoints.py` 全 577 行、`test_routes_checkpoints.py` 全 1360 行、`routes/__init__.py`、RTE-1 `segmenting.py`、RTE-3 `coverage.py` 的輸入保護與公開包裝、`routing/source.py` 的 AdoptedRoute／Leg、`routing/adoption.py` 的 nearest_on_shape、`routing/canonical.py`、契約 schema／validate_route_catalog、GeoPoint，以及測試的合成 helper。依賴只讀，不重開已結案 Ticket。

實際指令及結果：

| 指令／檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`；`git rev-parse 2b18295` | 與檔首兩個完整 SHA 一致。 |
| `git log --oneline 2b18295..9386155`；`git log --format='%h %s' --name-only 8cc1e7a..9386155` | 只有 implementation `8cc1e7a`、worklog `22d98a1`、run record `9386155`；後兩筆只改 records。 |
| `git diff 2b18295..9386155`，另以 `--stat`、`--numstat`、`--name-status` 及各檔來源逐段核對 | 五個檔案；2204 insertions、1 deletion。run record +2/-1、worklog +261、__init__ +4、checkpoints +577、新測試 +1360。大型 diff 輸出截斷部分以磁碟原始檔分段讀完。 |
| `git diff 2b18295..9386155 -- src/moto_copilot/routes/__init__.py` | 恰增一行 import、三行 __all__，保留舊匯出。 |
| `git diff --name-only 2b18295..9386155 -- src/moto_copilot/contracts/ src/moto_copilot/ingest/ src/moto_copilot/pace/ src/moto_copilot/routing/ src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py src/moto_copilot/routes/coverage.py experiments/ DESIGN.md README.md docs/spec/ docs/ui/ prototype/` | 空輸出；禁止路徑與 FM-6 全部未動。沒有執行 experiments 腳本。 |
| `git diff --name-status 2b18295..9386155 -- tests/` | 只有 A test_routes_checkpoints.py；既有測試零變更。 |
| `git diff --check 2b18295..9386155` | exit 0、空輸出。 |
| `git ls-files --eol -- src/moto_copilot/routes/checkpoints.py tests/test_routes_checkpoints.py`；Python 以 `git show 9386155:<path>` bytes 算 SHA-256 | 兩檔皆 i/lf、w/crlf；worktree 正規化 CRLF→LF 後與 git blob 相同。Blob SHA-256 分別為 `266f3f11d99534644d6bef2fcd9d7d83b8a25a2ade57c736f0eed184c805a792`、`a085f0d43ab7f2b53ae74b283ca2b4246478f4e63c22a0cb0f045374fa7b8633`，與 worklog 相符。 |
| Python 在記憶體檢查 `git ls-files -z`，僅輸出 release-gate 禁止路徑計數 | `tracked release-gate prohibited-path count = 0`；未存取那些路徑或輸出其名稱。docs/src/tests 下無額外 AGENTS.md／CLAUDE.md。 |
| `Get-Content -Encoding UTF8 -LiteralPath <上述明確檔案>`、指定 docs/src/tests 路徑的 `rg -n` | 契約、實作、測試與 evidence 逐項交叉核對。初次 PowerShell Get-Content 未指定 UTF8 顯示亂碼，後以 UTF8 重讀；沒有以亂碼作判斷。 |
| 環境檢查：Python `Path(sys.executable).is_relative_to(Path.cwd())` 與 PYTEST_DEBUG_TEMPROOT 解析位置 | 兩者皆 True；使用 PATH 上的 `python`，未改 temp 設定、未以其他 checkout 的 interpreter 執行。 |

## 5. 自行執行的 tests 與補充探測

| 指令 | 實際結果 |
| --- | --- |
| `python -m pytest -q` | **4716 passed in 223.63s (0:03:43)**，exit 0。 |
| `python -m pytest -q -rxX` | **4716 passed in 219.15s (0:03:39)**，exit 0；無 xfail／xpass／skip 結果。 |
| `rg -n 'pytest\.mark\.(skip\|skipif\|xfail)\|pytest\.(skip\|xfail)\s*\(\|unittest\.(skip\|skipIf\|skipUnless)\|skipTest\s*\(' tests/`（實際使用 regex alternation） | 無命中，rg exit 1 表示沒有 match。另以 Python ast.parse 掃描 tests/**/*.py 的 skip／skipif／xfail／skipIf／skipUnless／skipTest Attribute 候選，結果 `[]`。 |
| Python AST 檢查 checkpoints.py 的 import 與 call | 只有標準庫、contracts、ingest.geometry、routing、routing.adoption、segmenting 的宣告匯入；禁止的 I/O／log call 清單 `[]`。與 AC(9) 的 AST 及隔離子行程 import 測試互相核對。 |
| `rg -n -g 'test_ingest*.py' -g 'test_routing*.py' '^def test_.*(privacy\|anchor\|trim\|holdout)' tests/` | 找到既有裁切與開檔前拒絕 holdout 的測試（如 test_ingest.py:41、test_ingest_cli.py:104），於全套通過。第一次把 wildcard 放在檔名參數的查詢因 Windows glob 語法失敗，已改以上 -g 查詢；失敗查詢不當作證據。最後另一次附帶查詢的候選 tests/test_routing_key.py 不存在，未據此作任何測試覆蓋主張；同次 rg 成功確認模組說明位於 checkpoints.py:51。 |

額外執行一次 PowerShell here-string `@'…'@ | python -`，只在記憶體建立合成值，未新增腳本或測試檔。沒有使用現有測試 helper 產生預期結果。輸出與判斷如下：

| ID | 探測與結果 |
| --- | --- |
| A1 | 暫時在該獨立 process 以 projection seam 給 d = nextafter(200, -∞)、200、nextafter(200, +∞)，fuel checkpoint 數為 1、1、0，PASS；finally 還原該 process 內函式。 |
| A2 | 真正 nearest_on_shape 投影，公式生成站在直線旁 199.9／200.0／200.1 m，數目 1／1／0，PASS。這只證明合成幾何上的邊界行為。 |
| A3 | 對回傳內容獨立組 RC-3 scope，以 hashlib.sha256(canonical_json(scope).encode('utf-8')) 重算；版本相同，validate_route_catalog == []，原輸入 station dict 未變，PASS。Canonical encoder 依契約重用；hash 不呼叫產品 _catalog_version。 |
| A4 | 同站沿線 1000→1010 m，仍對同一邊界，checkpoint 與版本相同。這是 Q-DA-25-01 的事實證據，不標成 AC(8) 廣義要求通過。 |
| A5 | list 子類的 __len__ 拋 caller-made CatalogError、迭代先 yield 合格站再拋 KeyError；一般呼叫與 caller 自己的 except 中各一次。皆為確切 CatalogError，訊息／repr／args／vars／格式化 traceback 無合成秘密字串，cause/context 都 None，未回傳部分結果，PASS。 |
| A6 | 同一 leg 去後沿原折線返回，站對兩次經過同距，恰有一個 checkpoint 且取最早的沿線位置，PASS。 |

## 6. AC(1)–(9)、DD 與 caller exceptions 的逐項核對

下表測試均在 `tests/test_routes_checkpoints.py`，已讀實際 assertion，並由上列完整測試自行執行。

| 條款 | Evidence／判斷 |
| --- | --- |
| AC(1)、RC-1／2／4 | :188 的 Snapshot Mode 測試與 :203 的 synthetic GPX bytes 測試，各參數化 one_way／round_trip；:160 核對 route 欄位與 validator == []。:214、:224 拒絕 target_gpx 給 name、routing 缺或空 name；:230 核對 snapshot_id 來源一致性。四個來源／型態組合及 source_trip_id null 均成立。 |
| AC(2)、S38、CN-1 | :290、:300；恰一 turnaround，after_seg_count = n_out，單向無 turnaround。實作 checkpoints.py:486。 |
| AC(3)、S21、FP-5／6 | :309、:321；同站雙 leg 各一個、ref 同而 id 不同、位置在各自範圍；僅去程近時只有一個，另測只近回程。 |
| AC(4)、FP-2–5 | :332 的 199.9／200.1、:346 的 0 m freeway、:353 最近一次經過；:367、:380、:395、:408 核對邊界、精確同距取後、首末邊界；:418 winding route oracle。A1／A2 補核對 200 m 包含，A6 補同距多次經過取最早。實作 :450、:460 符合，無把 station 的實際位置補成額外 checkpoint。 |
| AC(5)、S81、CN-1–4 | :435 同邊界 fuel 在 waypoint 前；:445 折返的去程／turnaround／回程次序；:461、:468 start 最先、end 最後且連號；:484 CP100、:492 999 可用／1000 拒絕；:502、:512 同 leg 的 s/ref 與 waypoint 輸入序；:519 打亂清單結果完全相同、:534 busy round trip。排序鍵含 phase、kind、s/ref 或 waypoint index，合法 station_ref 唯一，清單順序不成為隱藏 tie-breaker。 |
| AC(6)、S41、WP-1–4 | :558 每方向每指定 waypoint 一個、名稱保留、station_ref null；:572 端點不搬移；:603 拒絕偏移、倒序／相等 s、缺／多／錯鍵、錯型別或缺欄位；:609 來回需兩方向、:616 回程對回程檢查、:624 target_gpx 給任何 waypoint 容器均錯誤。實作 :414、:460，不略過、不重排、不推導回程清單。 |
| AC(7)、FP-1 | :680 的 30 種損壞輸入，各放合格站前後；包括 duplicate／空 ref、非有限／越界座標、非 bool freeway、空 name、缺任一欄位、freeway／遠離路線但損壞者。:687 合法型別，:696 容器，:703 空清單與漏傳參數，:711 其他欄位不讀。實作 :386 在投影前完成全部 station 檢查，錯誤不回傳任何目錄。 |
| AC(8)、RC-3 | :757 格式／精確 scope hash；:763 重複一致；:767 scheme、snapshot version、沿線站增減／名稱／ref／映至另一邊界各異；:787 所有 station 排列版本不變；:793 無 checkpoint 的站不在 scope；:799 路線名稱／waypoint 改變版本。A3 獨立重算通過。**AC(8) 廣義「任何站不同」的完整性待 Q-DA-25-01，不能由此測試表替代 DA 裁決。** |
| AC(9)、DD-RTE-1／3 | :1280 固定錯誤不帶座標；:1308 AST 禁 pace／experiments／HTTP、檔案與 logging；:1335 隔離 interpreter import 未載 pace 或網路／logging 模組。實作 import :79–89 及所有 call 已讀；沒有 HTTP、file I/O、log 或 pace 反向依賴。 |
| DD-RTE-2 | :807 將 validator 結果設成帶合成秘密的 violation 時仍拋固定 self_check_failed、不帶 violation 原文、不回傳；:539 的最後一步自我核對後才建回傳物件。 |
| R-25-1、CL-RTE-1／3／4 | :963 的 assert_clean 核對確切 CatalogError、固定 reason、str/repr/args/vars/格式化 traceback 無值、cause/context None；:975 run_both 在正常與 caller except 兩種情境執行。:1021 station 15 例、:1048 waypoint 12 例、:1206 共 13 個入口 × 10 種例外（含 caller-made CatalogError／SegmentingError／子類／已有 cause/context）。:1222 Mapping 內吞 KeyError 後公開協定呈現缺欄位仍報錯；:1229 模組自己的錯誤在外層 except 也斷鏈；:1251 非 Exception 的 BaseException 透傳。A5 補序列長度與部分迭代。 |
| caller exception 的程式路徑 | :186 _call 把 reader 的任何 Exception 換成新的確切 CatalogError；:209–261 先複製成內建值，後續比較／排序／hash 不持有 caller 子類；:386／414 的所有讀取在 guard 中；:524 公開入口捕捉模組錯誤後 :159 detach 並在同一 handler 重拋。原 caller 自建模組錯誤不會因型別而直接放行。判準是 CL-RTE 後置條件與 whole-build failure，沒有另設 reason 分類要求。 |
| 公開介面與既有功能 | :815 新 dict 與 repr 不含座標、:829 子類複製、:1347 匯出保留；source route 先複製，再對同一份 geometry 切段與投影；RTE-1／3 及既有 B1／R1／E1、test_routes_pace_eta 均隨全套通過。 |

## 7. E-1–E-7 與 H-2／H-3／H-4 的最低核對

| 項目 | 結果與限制 |
| --- | --- |
| E-1 | worklog:69 起保存 4716 passed 的完整進度輸出（220.35 s，-p no:cacheprovider）；本次獨立以派工要求的兩條命令重跑，結果見 §5。沒有 skip／xfail。 |
| E-2 | worklog:145 起有逐 AC 與 R-25-1 對照；實際 assertion 與執行結果見 §6。其 AC(8) 全 PASS 主張的語義邊界須依 Q-DA-25-01 處理。 |
| E-3／H-2：來源 | 新測試 :76、:105、:111 的公式以 0°N、0°E 為基點；路線 helper 來自 test_routing_engine.py:96 起及 routing_synthetic.py，均有可追溯的合成生成方式。ID、站名、時間與 snapshot 都是合成；未見真實騎乘資料、住家位置或真實站資料混入新增 diff／紀錄。 |
| E-4／H-2：外送 | 新測試 :64 autouse 封鎖 socket／create_connection／getaddrinfo；SnapshotStore 僅測試暫存目錄，快照產生用 FakeEngine，讀回拒絕 transport；target GPX 用合成 bytes。產品模組不做 I/O 或請求。沒有發出網路請求、沒有實際第三方路線服務驗證。 |
| E-5 | git 範圍核對與完整既有 suite 均通過。FM-6 未變；不重凍結 E1，也不修改其方法或程式。 |
| E-6／H-2：隱私 | index 禁止路徑計數 0；固定錯誤、斷鏈與 repr 有測試。目錄仍含契約 2 的 segment 終點座標，DD-RTE-3 允許且要求 caller 決定保存；未把它說成已裁切或可公開。歷史裁切／錨點代換不是本票功能；既有裁切測試在全套通過，本票沒有新增從家址產生請求或讀取 GPX 檔案的路徑。真實隱私效果 NOT VERIFIED。 |
| E-6／H-3、E-7 | checkpoints.py:51 明寫 200 m 與最近邊界是未以真實站／路線核對的 MVP 設定，包含分隔島／平行道路限制；freeway 值來自站資料欄位，不稱道路主管機關驗證。沒有把合成測試數字當成真實表現，沒有 pace 準確度、P90、官方警特報或 E1／E2 實測的新增宣稱。worklog 狀態維持 self-verification，未冒充 audit。 |
| E-6／H-4 | 缺欄位、錯型別、失敗協定、偏移超界、順序錯誤、來源不允許 waypoint、無法切段、validator 失敗、>999 全有明確 error 測試；不略過損壞站，即使它在 freeway 或不沿線。國道站絕不投影。休息指定位置的 waypoint 不重排、不搬移；FuelPlan／油量／Planner 規則關卡不屬本票，未聲稱已驗收。 |
| Executor 突變主張 | worklog E-6 的 56 mutants／54 caught 是 Executor 的 self-verification 主張，原始逐項 evidence 在 worktree 外；本次不讀、不重演或把它當成獨立 audit。必要的行為 evidence 來自實際程式閱讀、全套測試及 A1–A6，詳 §9。 |

## 8. C-25-1–C-25-8 的獨立 disposition

| Concern | 判斷與 owner |
| --- | --- |
| C-25-1：輸入容器 | 範圍 (a) 明含輸入型別與檢查；FP-1／WP-1 要求清單、欄位與方向鍵，未要求接受任意 iterable 或 attribute-only record。list／tuple of Mapping 的選擇已在模組說明公開，未拒絕契約明定必須接受的容器，判為契約內 HOW。G-SRC／G-PLN 的 DA 在 TI-RTE-SRC-1／PLN-1 承接時遵守此介面；若要擴增公開介面，另由 DA 定義。無本票 correction 要求。 |
| C-25-2：站位置變更而版本相同 | 事實成立；RC-3 實作符合，AC(8) 廣義文字未能直接消除歧義。**route Design Authority：Q-DA-25-01**，不由 Reviewer 接受 Executor 的限縮為既定語義。 |
| C-25-3：builder = rte-1 | 與 RC-3 明文完全一致，無 implementation defect；本票名稱 RTE-2 不足以推翻公式。不要求改成 rte-2。未來要改的 authority 是 DA，須處理版本影響；owner DA（C-25-3 已有提醒），不是本 record 新增 gate。 |
| C-25-4：可變 dict | 契約 2 接受 dict，未要求深度不可變；每次建立是新紀錄，版本在建立當時正確。caller 修改後不再對應原 hash 的限制成立，owner RTE-4 Executor／G-PLN DA，應在整合中遵守已建立目錄的版本語義；本票無改 immutable 的要求。 |
| C-25-5：兩種錯誤 | 正常壞 route／scheme 可為 SegmentingError；壞 station／waypoint 及 caller 讀取例外轉為確切 CatalogError。契約沒有規定整個 build_catalog 只能單一 error class，CL-RTE-1 的 station／waypoint 路徑後置條件成立。owner RTE-4 Executor，在整合時處理兩者；非 blocking。 |
| C-25-6：額外保護與 type 判斷 | AdoptedRoute 不在 CL-RTE-1(4) 最低要求內，但只對它先作 plain copy，並未改 get_route 的普通回傳值；type 判斷拒絕偽造 __class__ 物件，合法內建型別／子類複製有正向測試。判契約內 hardening。CL-RTE-4 沒有要求固定的診斷分類，不以 reason 分類創造問題。無需 DA 才能保留此行為。 |
| C-25-7：極大門檻 | :357 在 RTE-1 的其他 Exception 後以固定 unsegmentable_route 收斂；:280 測 400／5000 位門檻，fail closed。未改既有 segment_route，R1-24-N01 的原 owner DA 與直接呼叫限制仍在；不宣稱替 RTE-1 關閉該 follow-up。 |
| C-25-8：真實站與門檻 | NOT VERIFIED；NV-RTE-1／2 本來就在排除／外部授權範圍，不阻擋合成行為驗證。owner acceptor（網路／RB-7）及 G-SRC DA，見 §9。 |

## 9. NOT VERIFIED 與後續 authority

| ID | 未驗證內容／原因 | Required authority／owner |
| --- | --- | --- |
| NV-25-REAL | 真實站資料能否提供 on_freeway、station_ref 的來源，200 m、最近邊界對應及真實路線表現（NV-RTE-1／2）。未取得資料集、未連網、未讀任何私有騎乘資料；合成測試不代表真實有效性。 | **acceptor**（取得資料／網路指示、RB-7）；G-SRC Design Authority 定義 adapter 與資料來源。 |
| NV-25-MUT | Executor scratchpad 的逐 mutant 結果不在此 worktree，未讀取；不把 54／56 宣稱為本次重現。 | Executor／Orchestrator 如需使用該主張，應提供允許範圍內的原始 evidence；本次既有行為驗證不依賴它。 |
| NV-25-BIND | 本次 R1 全期間 runtime binding、rollout access audit 與原樣 record 回收 hash 尚由 dispatcher 回收；本 subject 尚無對應 R1 event。未存取 worktree 外證據。 | **dispatcher／Orchestrator**，依 Bindings §3.3 追加本次 R1 binding event，核對後才能正式採用；不得以本 record 自稱代替。 |

Q-DA-25-01 須由 DA 裁決，Executor worklog 結案更新須反映其處置。SPEC-RTE 的跨票整合、Spec Integration Audit 與 phase acceptance 仍另行進行。本次未 stage、commit、push、呼叫 GitHub、操作憑證或執行 experiments 腳本；唯一交付為本 audit record。

Verdict: PASS


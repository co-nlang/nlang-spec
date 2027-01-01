# ENGINE_SYNC — 參考引擎符合性與交付紀錄

> **文件角色（2026-08-13 釐清）**：本檔起於 n.pest／SPEC_14 同步清單，後來成為
> 參考引擎的 append-only 交付史。它回答「哪一版做到了什麼、當時量到什麼」，
> **不回答下一弧做什麼**。現行施工排序只在 [`WORK_QUEUE.md`](WORK_QUEUE.md)。
>
> 文中的「掛帳／殘留／下一弧」是**當時的發現紀錄**，可能已被後續版本修掉或改變
> 前提；搜尋命中不得直接升為待辦。每次新結案仍追加在本檔，但新發現必須另進
> `WORK_QUEUE` Inbox，經現版重現與依賴判定後才取得排序權。

> 2026-07-05，SYNTAX 全系列定稿 pass 的產物；同日引擎同步（RECONSTRUCTION 15），
> 2026-07-06 #16 收尾——**#1–#16 急切引擎範圍全數完成**。SPEC_14 為權威；
> `nlang-tools` 全套測試綠（89 suites，rustc 1.96.1）。殘留＝memo Stage 4+／快照語法另案（F2 已結案 2026-07-07）。
> 引擎側提交於 nlang-tools `local` 分支，待使用者 merge review。

## 完成狀態（2026-07-05／06）

| # | 項目 | 狀態 |
|---|---|---|
| 1 | meet/cmp 優先序（& 比 cmp 緊，反 C） | ✅ `join{cmp{meet{add}}}` |
| 2 | cmp_op 加 `<=>`（最前）與 `=`（`!=`後） | ✅ 文法＋AST（`Probe`／`LatticeEq`）＋最小求值（見下） |
| 3 | structural 雙角 `<<expr>>` | ✅ 含 `to_nlang` 列印同步 |
| 4 | 結構化前綴（八種合法；`%@a` 拒收） | ✅ |
| 5 | tuple ＋ `list_sep`（`,`/`;`、尾隨可省） | ✅ `ExprKind::Tuple`；求值＝**定長密封**數字鍵 Combo——密封只及 arity，`%effect` = 元素**聯集**（原 max；effect_union 弧 2026-07-23 遷集合半格；效應屏蔽為 Cocoon 專屬，2026-07-06 裁決；SYNTAX_04 §2.5） |
| 6 | L7 infix logic（`a /f b`） | ✅ desugar 為 `Apply(Apply(/f, a), b)` |
| 7 | ternary 分支 `pipe ? pipe : pipe` | ✅ 裸鏈式三元已拒收 |
| 8 | unary_op 僅 `!`（W1-1） | ✅（前次已完成） |
| 9 | multiline `\"""` 跳脫 | ✅ |
| 10 | field_key 移除 interp_str（tag 鍵保留） | ✅ |
| 11 | path 清理（anchor_current／meta_key 移除） | ✅ |
| 12 | order_relation 移出 `{}`／`{{}}` | ✅ 裸序位鏈只住 `#{}`；語料已遷移（見下） |
| 13 | poset_lit `#{}`／order_op／`=` 同序位 | ✅ `ExprKind::Poset`；求值產 ValRelation＋`%rank` |
| 14 | apply 護欄 !add/!mul/!cmp | ✅（權威反向採納，前次） |
| 15 | mul_op !ident 護欄 | ✅（前次） |
| 16 | **`$` 語義（interpreter 層）P1–P5** | ✅ **急切引擎範圍內完成（2026-07-06）**——P1/P2/P4/P5 經稽核為結構上已成立（`context_value` 僅在 pipe／dispatch 設定；`sub_context` 隔離＝管道不透明）；P3 補上：自由 `$` 無綁定觀測 → `_\|_` `%cause: #no_context`（新 `BottomCause::NoContext`，原為靜默 `Top`）。測試 `tests/context_dollar_test.rs`（13 項，含 tuple 效應透明與 `{...t}` 顯式拆封）。**殘留＝惰性半邊**：急切引擎在 evolve 期即坍縮開放項，銜尾蛇向量 `v: <<_.>> \|> <<_.>>`／`v.w.x.a` 待 call-by-observation 引擎（GUIDE_03 工作流；Thunk 機制已存在但主要欄位路徑走急切 `FieldKey::Path` 臂） |
| 16a | **惰性引擎半邊 Stage 1+2**（call-by-observation） | ✅ **完成（2026-07-07）**——Stage 1 機械刀（略）。Stage 2 語義刀（略）。**殘留＝Stage 3 綁定傳播**：... |
| 16b | **惰性引擎半邊 Stage 3**（綁定傳播，C 案活引用晚綁定） | ✅ **完成（2026-07-07）**——交付 `705bfb1` + 驗收修 `db83eb8` + 整治 `272b180`。**F1 ✅**（deref 再入供 `$` 框架：`resolve_path_internal`／`force_recursive` 在 Ref 解引用處 scope `ctx.context_value`，`probe_v_w_x_a_yields_logic` unignore 後綠）。**⟵ 2026-10-15 Q-089 撤除 F1**：解參照綁 `$` 無規格依據（`SYNTAX_07` §2 #4 綁的是座標內容）；正典 `v.w.x.a` 改由「管道穿過引用時在施用當下讀它、照 P1 綁輸入」＋「活引用上的計算存成語法」成立。**F2 ✅ 結案（2026-07-07，`97a0bcd`）——但根因與整治回函所稱不同（量測定案）**：OOM 真兇是驗收探針自身的 `contains_horizon` 助手（`all_fields_iter()` 產擁有權克隆，對視界深度嵌套鏈遞迴＝O(depth×size)，峰值 15.6GB）；引擎側（含 pre-Arc）本就正確——視界 ~253 deref／depth 251 觸發、observe 快速返回有界鏈（實測 1.2s／峰值 ~440MB）。`sub_context` 深拷貝之說**未經量測、經 stash 對照實驗證偽**。`Arc<ComboVal>` root 改造仍保留＝真實效能收益（每次 thunk force 免一次全宇宙深拷貝；「測試 mutate root 受阻」實為 path_test 4 行 `Arc::make_mut`）。599 綠。新驗收探針 `probe_v_full_stdlib_root_hits_horizon_no_oom`（stdlib 重根）。**F3 衛生筆記**（Ref×非 Top 具體值 unify 走 force 路徑＝A 案快照；現行語法不觸發，延遲或規格裁決留白）。全 workspace 89 suites 綠（Stage 3 6 acceptance + 3 probe 全過）。**惰性化完成定義（`v.w.x.a → "Logic"`）達成 ✓**。殘留＝memo Stage 4+／快照語法。 |
| 16c | **觀測 memo Stage 4**（force 層 memo，019 tier 策略） | ✅ **完成（2026-07-08，驗收含代修）**——交付（`8a00b4d`＋`2b2e524`）：4a tier 分類器（`Tier`/`RhsForm`/`classify_tier`/`has_free_dollar`）搬家 `nlang-parser::tier`、`oo::nlint` 改 re-export；4b `Ouroboros.force_memo`，key＝(expr CAID, frame CAID, context CAID|#open, root CAID)，C/M memo、Q/U 旁路，Route A 三守衛同款，`force(Ref)` 永不 memo；4c 三探針（fuel 命中遞減／Q 不跨觀測／Bottom 不入）。**驗收（2026-07-08，`8229676`）：工單 4c 開四支探針、交付缺兩支紅線，其一揪出 soundness bug 並代修**——memo key 的 context 分量僅取 thunk 自身槽，漏觀測方動態綁定（F1 deref 框架恰走此分量）：`v.w.x.a`（框架綁定 "Logic"）之後直接 `w.x` 命中同 key，框架結果被端給開放觀測（應 `#no_context`）。修法：**有效綁定**（`thunk.context ∨ ctx.context_value`，§11.2 同式）一次計算、key 與 call_ctx 共用。另代修：root CAID 每 force 深拷貝全宇宙重算 → `EvalContext.root_caid()` 惰性快取；還原被刪的 P1/P3 註解；GUIDE_03 §11.3 實作註記（工單預裁決 5，交付未做）補上。evolve 失效紅線交付即過。`stage4_redline_test.rs` 入永久套件。604 綠。殘留＝Stage 5（C₀ 永久化＋KV、Route B dirty-DAG、Q 單觀測局部快取）。（附註：交付側 spec 提交 `7c2b1db` 為**空提交**，記錄僅存在於 commit message——16c 列由驗收方補建。） |
| 16d | **觀測 memo Stage 5**（Route B 每座標失效） | ✅ **完成（2026-07-08，驗收含代修）**——交付（`13f6464`）：5-pre staged 閘門；5a `dep_collector`（root/staged 讀取記錄＋`force(Ref)`＝`"*"` 萬用依賴＋巢狀傳播）；5b `MemoEntry{value,deps}`＋反向索引＋`invalidate_coords`（evolve 逐座標）＋commit/load/refine 全清；C₀＝空依賴天然永久。**預置紅線 R1/R2/R3（`019c40c`）un-ignore 全綠——探針預置制度首戰生效。****驗收（`fe4522b`）**：儀器化量測揪出一個實測洞——engine 內部語境（`eval_context`：unify 合併）以純淨系統根＋無收集器參與 memo，插入 deps=∅ 偽永久條目（refine 期條目擾動 4→6 實測；閘門後純移除 4→3）。修：`EvalContext.memo_enabled`，`eval_context()` 關閉。另兩項縱深防禦（誠實標注）：HIT 時 entry.deps 上浮外層收集器（架構必需；三次對抗構造皆無法武裝失效——快取值內嵌未 force thunk、其條目獨立失效，固化窗比模型窄）；Named-prefix evolve 雙形式推座標（實測 `/name:` 走 Quoted/Path 臂，本臂為防禦）。p1/p2 探針入永久套件（迴歸守衛；反事實不武裝已註記於檔內）。609 綠。**Route B 核心經 dep-trace 驗證**：transformer thunk 收集 {t}→反向索引→失效→重算新鮮。（附註：交付側 spec 提交 `e6c8e7d` **再次為空提交**——工單明文要求非空自查後仍違反；16d 列由驗收方補建。） |
| 17 | **元素位 spread splice**（`[...xs, y]`／`(...xs, y)`） | ✅ **完成（2026-07-06）**——parser 修根因：`"..."` 字面量不產 pest pair，舊 builder 的 `=="..."` 檢查永不成立、三點被靜默丟棄（`ExprKind::Spread` 在元素位從未被建出；欄位位走 `FieldKey::Quoted("...")` 標記別路故倖免）。求值：splice＝取來源數字鍵公開欄位按序重編；效應釋放（SPEC_03 §3.1）；無殼值（原子≅`{%val: x}`）貢獻零元素；底（runtime／字面量兩種表示）坍縮整容器；tuple 結果保持密封。測試 `spread_splice_test.rs`（9）＋ parser 迴歸 |
| 18 | **管道代數律**（`|>` ＝ 疊加 monad 的 Kleisli bind；docs/discussion/018） | ✅ **完成（2026-07-06）**——範疇論拆解 session 的定律表對引擎驗證，抓到兩處違規並修復：(a) **可加性破口**——態射形態 × 疊加輸入 → `_|_`；轉換器形態 `$` 綁整個疊加非逐支；combo 疊加 × 轉換器 → `_|_`（SPEC_07 §4「疊加態平等演化」明文）。修法：Pipe 頂層對 Union 逐支走完整右值處理（各自綁 `$`）、`apply_morphism` 入口同樣分配、⊥ 支剪枝／全 ⊥ 坍縮／單支解包；(b) **原子形態 passthrough**——`5 |> #ok` 回傳 `#ok` 而非 `_|_`（form 3 應為強制交集）。修法：else 臂改走 unify。測試 `pipe_laws_test.rs`（10 項定律：可加性×4、零、單位×2、合成、原子交集×2） |
| 19 | **Parser fuzz／golden-AST 掃描** | ✅ **完成（2026-07-09 交付、2026-07-10 驗收通過）**——交付（`08c0fd5`＋`2885ed7`，第三方模型）：`golden_ast.rs`（SYNTAX_01–12 §4 全向量＋拒絕類，形狀指紋 `shape()`）；`fuzz_roundtrip.rs`（xorshift 種子固定 800×depth3，AST→to_nlang→re-parse 等值）；`roundtrip.rs` 語料＋印表機冪等；`strip_spans`／優先級感知 `to_nlang_prec`。**修蟲 8 隻**：`Rule::range` 未建 AST（文法收、parser 吐 Unexpected rule）；`@{}` 空 anon_set（SYNTAX_02 §8 prose 早已裁 ≡`_|_`，文法未跟上）；`expr_toplevel=SOI~expr~EOI` 堵尾隨靜默丟棄（`a <=> b <=> c` 舊為靜默截斷）；印表機 TypeAnnotation 左右顛倒＋印 `:` 非 `@`、Float 去小數（`1.0`→`"1"` 再 parse 成 Int）、Apply 負參缺括號、Parent 路徑缺 `.`、Lens 點形式坍 Path。**驗收（重跑＋diff-read＋量測）**：102 套 640 綠 0 敗（3 ignored 皆既存已知議題）；Stage 4/5＋Atom(Top) 紅線原樣；交付方**無空提交、自帶 ROADMAP 記帳兩筆**（三個交付模型中紀錄紀律最佳）。**CAID 注意（驗收補帳）**：Thunk bn_serial 序列化走 `expr.to_nlang(0)`（`bn_serial.rs:78`／`lib.rs:952`）——印表機正規化＝**含 Float／純虛複數／TypeAnn／新括號策略之表達式，其 thunk 舊 CAID 已變（一次性合法差異）**；force-memo `expr_caid` 冷啟（無害，行程內快取）。**衍生案**：Atom(Bottom) 吸收律 ✅ 結案（見下「`Atom(Bottom)` 吸收律修正」；探針 `e7d2fcb`→unignore）。殘留：Range／`@{expr}` 無求值臂 → 萬用臂 ⊥Conflict 靜默（需語義裁決）。Spec 側文法行 `anon_set = "@{" ~ expr? ~ "}"` 同步 SPEC_14 §2.4＋SYNTAX_04 §1。 |

## 同步時發現的權威修正（已寫回 SPEC_14）

1. **apply 護欄不足（SPEC_14 §2.3）**：原 `!add_op !mul_op !cmp_op` 擋不住 `a /f b` 的
   `/f` 被 juxtaposition 吞為運算元（apply L6 比 infix L7 緊）。補 `!logic_infix`。
   代價已註記：以態射為 apply 運算元須括號 `f (/g)`。
2. **裸錨定路徑**：SPEC_14 §2.4 的 `path` 本就允許零段的 `_.`（根宇宙）；引擎原要求至少
   一段導致 `<<_.>>` 不可解析。引擎拆出 `anchored_path`（錨定＋可選段），置於 primary 的
   `atom` 之前——順帶讓 `_.x` 正確解析為 Root 路徑（原為 `Lens(Top, x)`）。權威無需改。
3. **complex_lit 缺右邊界護欄（2026-07-06）**：`"-"? ~ "i"` 分支無守衛，任何 `i` 起首的
   識別碼（`io`／`it`／`input`）在值位被拆成「複數 `i` ＋ apply」→ `_|_`。三分支尾端補
   `!(XID_CONTINUE | "-")`（含 `-` 與 kebab 一致：`i-1` 是識別碼）。SPEC_14／SYNTAX_02
   §4.10 同步。由 tuple 效應測試（鍵名 `io_thing`）意外挖出——語料此前無 `i` 起首值位識別碼。

## 引擎側附帶事項

- **解析深度**：16 層優先權遞歸下降在 debug 測試執行緒（2 MiB）對深巢程式（如
  `test_enum_auto_number.n`）臨界溢位；`parse_program`／`parse_expr_only` 已改在專用
  64 MiB scoped thread 執行（API 不變）。
- **求值層最小語義（部分實作，待 SPEC 完整化）**：
  - `<=>`：數值／字串直接比；tag 依 `%rank` 比（poset 無錨點時隱式封箱：source 種秩 1，
    SYNTAX_10 §4.7）；同 poset 無序資訊 → `#un`。**未實作**非嚴格聯集態（`#lt | #eq`）
    與跨容器 `_|_` 判定（需容器歸屬追蹤）。
  - `=`：暫為非塌縮結構等值（原子比 kind、忽略 rank/effect）；真格論相等（互 `<=`）待做。
  - poset `=` 同序位：`compute_ranks` 以等式傳播已知秩（不進 BFS 邊）。
- **列印修正**（`to_nlang`）：AnonSet 原誤印 `#{…}`（與 poset 撞名）→ 改 `@{…}`；
  Structural 單角 → 雙角。**CAID 注意**：若有舊 canonical 輸出留存，含 `@{}`／`<<>>`
  的程式其 canonical 字串已變。
- **語料遷移**：`tests/unit/test_enum.n`、`tests/unit/test_enum_auto_number.n`、
  `tests/pending/test_enum_auto_number.n` —— `{ #a < #b }` → `#{ #a < #b }`；
  鏈式三元加括號（SYNTAX_12 §4.1）。
- **新測試**：`crates/parser/tests/spec14_sync.rs`（12 項：反 C 優先序、兩家族比較、
  `<<>>`、前綴、tuple 四方、infix、三元、跳脫、鍵規則、poset、釘死邊界、深巢迴歸）。
- **`Atom(Top)` 么元修正**（2026-07-08，`nlang-tools` 引擎側，commit 見下）：字面量 `_`
  原求值為 `Value::Atom(AtomKind::Top,…)`，而 unify 的么元臂只匹配 `Value::Top` 變體 →
  `_ & x`、`t:{flag:_}` 後 refine 皆 `_|_ Conflict`（Top＝meet 么元格律被破）。修法＝
  **求值端正規化**：`eval.rs` 的 `ExprKind::Atom(Top)` 與 `lib.rs` `resolve_path` 的 `_` 臂
  一律回 `Value::Top`；`unify_internal` 另加 `Atom(Top)` 別名臂（縱深防禦，手構形態仍存），
  該臂**重入 `Value::Top`**而非 `other.clone()`，以保 `Atom(Top) & Union` 與 `Value::Top`
  同走 do_unify 的 sort/cap 正規化（忠實別名）。**CAID 注意**：`_` 的表面回印不變（兩拼寫
  都印 `"_"`），但 bn_serial 位元由 Atom 路徑改為 `Value::Top → 0xFF`——**含 `_` 的程式其
  舊 CAID 已變（合法差異）**。工單：`meta/`外部 `docs/atom_top_unify_handover.md`；探針
  `crates/interpreter/tests/atom_top_unify_probe_test.rs`（3 支，驗收後 unignore 全綠）。
  非目標：Top/Bottom 雙拼寫的*全面*正規化仍未做（complement 等路徑仍可產 `Atom(Bottom)`，
  靠 unify 別名臂；見下）。
- **`Atom(Bottom)` 吸收律修正**（2026-07-10，`nlang-tools`，對偶 `Atom(Top)`／04df5c4）：
  字面量 `_|_` 原求值為 `Value::Atom(AtomKind::Bottom,…)`，而 `eval_binary_cmp` 的吸收早退
  只匹配 `Value::Bottom` → `_|_ == _|_`→`#true`、`_ == _|_`→`_`（違 SYNTAX_06 §4.1 黑洞／
  「與無比較皆衝突」）。發現路徑：parser `@{}` 經萬用臂恰回 `Value::Bottom(Conflict)`，
  同一位置的 `_|_` 卻不吸收。修法＝**求值端正規化**（`eval.rs` `AtomKind::Bottom` →
  `BottomCause::Conflict.into()`；`resolve_path` 的 `_|_` 臂同）＋ unify 別名臂重入
  `Value::Bottom(Conflict)`（忠實別名，同 5b501e5 模式）。宣告空底因選 Conflict，與
  `@{}`／萬用臂同物，content_hash 對齊。探針 `bottom_spelling_probe_test.rs`（`e7d2fcb`
  預置 2 活＋4 紅）unignore 6/6 綠；workspace 0 敗。**CAID 注意**：`_|_` 表面回印不變，
  bn_serial 由 Atom 路徑改走 `Value::Bottom`（含 cause 位元）——**含字面 `_|_` 的程式舊
  CAID 已變（合法差異）**。
  **驗收（2026-07-10，含代修 `26b31fb`）**：修法本體照預裁決、探針一字未弱化 ✓。但對抗
  量測抓到**回歸**——正規化讓 `Value::Bottom` 抵達 `LatticeEq` 的吸收早退，而 `=` 是
  **不塌縮不吸收**家族（SYNTAX_06 §4.1）：`_|_ = 3` 基線 `#false`（worktree 對照量測）→
  修後 ⊥；`_|_ = _|_` `#true` → ⊥（基線的正確靠的正是同一隻 Atom 漏洞——修好吸收側就
  拆了誤打誤撞的另一側）。代修＝`LatticeEq` 臂 ⊥ 作運算元（空集）：(⊥,⊥)→`#true`、
  (⊥,x)→`#false`，stash 反事實武裝確認。順帶立案：`<=` 極值端（`_|_ <= x` 恆 `#true` 等，
  SYNTAX_06 §4.2）**基線與修後皆違反**＝從未實作（`<=` 與 `==` 共用 `eval_binary_cmp`
  的 ⊥/⊤ 政策，兩家族需拆），非本輪回歸——3 紅線探針預置（`26b31fb`，見 ROADMAP §3）。
  終態：workspace **103 套 648 綠 0 敗 6 ignored**（3 既存＋3 新紅線）；活護欄 8 支
  （含 `=` 家族 2 支新無回歸線）。**協議教訓入檔：修法移動兩家族邊界時，探針須同時釘
  住邊界兩側**——本案預置探針只釘了吸收側，非吸收側的無回歸線是驗收期才補的。
- **Range／`@{e}` 求值**（2026-07-10，工單 `docs/range_eval_handover.md`；裁決 nlang-spec
  `c3c7cdd`）：`a..b`＝閉閉區間集合（非迴圈）；`Value::Range`＋eval 臂（界 force 於觀測期，
  變數界免費）；`@{e}` 透明 eval；`@{}` 仍 ≡⊥。unify：原子∈區間（含閉端／步進）＋無步進
  交集（空⊥、單點→原子）；步進∩步進→⊥（CRT 另案）。parser 缺界預設 `#_|_`/`#_`（TagStart/
  TagEnd，修正 Top 撞規格）。bn_serial `TAG_RANGE = 0x18`（合法新增，先前全 ⊥ 無 CAID）。
  探針 `range_eval_probe_test` 7＋`range_bounds_probe` 3 unignore 全綠。workspace **666/0/3**。
  防火牆：`~%List./range` 半開、吸收／cmp 套件不動。
  **驗收（2026-07-10，含代修 `b3f9316`）**：探針斷言等同、golden 改動恰為授權三條、
  memo_soundness/reflection 各 +1 為窮舉 match 機械臂（非弱化）、核心真值表與 BigInt
  步進（含負差）手驗正確。**對抗量測抓到一洞並代修**：`range_unify` 的 `(Range, _) →
  Conflict` catch-all（L168）搶在 Union 分配（L213）之前——`(1|7) & 1..3` 實測 Conflict，
  應為 `1`（SPEC_07 §4 疊加態平等演化）；`5b501e5` 同族（早臂搶走下游正規化的運算元）。
  代修＝catch-all 改讓位（decline → None）：Union 分配、Thunk 強制、Combo 錯配交回既有
  機制；修後 `(1|7)&1..3`→`1`、`(1|2)&1..3` 保疊加、`1..10 & {a:1}` 仍誠實 Conflict。
  stash 反事實武裝確認；分配護欄入永久套件。終態 **667/0/3**。**臂序教訓（第二次同款）**：
  unify 加早臂時，必查 Union/Thunk/Ref 等「由下游機制服務」的運算元類是否被搶——
  catch-all 預設應為 decline 而非 Conflict。角落註記：`..10..2`（錨點起點＋步進）交付
  採稠密射線語義（無網格原點則步進不設限），未在裁決內，暫收（重開條件＝真實使用）。
- **集合家族 cmp 極值端（SYNTAX_06 §4.2）**（2026-07-10，工單 `docs/cmp_extremes_handover.md`）：
  `<`/`<=`/`>`/`>=` 與 `==`/`!=` 共用 `eval_binary_cmp` 的 ⊥/⊤ 吸收早退 → 極值端從未
  實作（`_|_ <= 5`→⊥、`5 <= _`→`_` 等）。修法＝按 `CmpOp` 分流：Eq/Ne 吸收一字不動；
  集合家族先 force 兩側、collapse 後走極值表（Lte 真值表；Gte≡Lte 鏡像；Lt＝嚴格子集；
  Gt 鏡像），有限值路徑不變。回傳一律 `#true`/`#false`，永不吸收。`Atom(Top/Bottom)`
  殘形若抵達此處視同極值（complement 等路徑；不擴修）。探針 `cmp_extremes_probe_test.rs`
  （`09ec048` 預置 5 紅＋3 活）unignore 8/8 綠。workspace **656 過 0 敗 3 ignored**
  （工單目標吻合）。**非目標防火牆**：`3 <= 5` 仍 `#true`（§4.10 子集語義另案）。
  **驗收（2026-07-10，重跑＋diff-read＋量測）：通過，零代修**——症狀表 10/10、防火牆
  全守、對抗加測含**計算得 ⊥**（`(1 & 2) <= 5`→`#true`——極值判定在 collapse 後，
  非僅字面量）與 `_ < 5`/`5 > _`→`#false` 一致性。探針斷言逐條比對等同（頭註被壓縮，
  斷言未動）。**驗收附註（交付未記）**：家族拆分後 `==`/`!=` 兩側必求值——不再於
  LHS=⊥ 時短路 RHS（結果值不變，fuel 成本變；n/ 無短路語義承諾，屬合法差異）。
  五案模式註記：紅線釘目標側＋活護欄釘不動側＋預裁決含鏡像禁抄——首次零代修交付。

**#16 實作時發現的規格角落（2026-07-06，已釘入 SYNTAX_12 §4）**：
`tuple |> {結構轉換器}` 正確坍縮 `_|_ #missing_key`——tuple 是密封數值 Cocoon，結構演化
的合併語義不得對其新增欄位；`$.0`／`$.1` 位置輸入因此**配態射演化**（`(1,2) |> (p -> $.0 + $.1)`）。
兩條規則各自成立，交點行為此前無家。

**文件側遺留**：~~QUICK_REFERENCE 重生成~~ ✅（2026-07-07 依 SPEC_14 定稿版全表重生成：
運算子表 16 層全同步（`<=>`/`=`、負號移除、雙角 `<<>>`、tuple/poset 字面量、護欄註記、
cmp 不可鏈式、`@` 結合性修正）；前綴八式；`%rank`/`%max_lifting_depth` 補入元欄位；
`#no_context`/`#out_of_horizon`/`#order_conflict` 補入因果標籤；導航表補 SYNTAX_00–12
與 APP_07；範例更新（safe_div 改分派表式、新增 poset/tuple 範例））。

## Range 語義補完(2026-07-11)

比較節遷移驗證曝光四缺口;E1–E3 已結案(工單 `docs/range_gaps_handover.md`),
E4 另單。

- **✅ E1 型別標記 × Range**:`validate_value` 對 Range 驗非錨點界(錨點 TagStart/
  TagEnd 放行);界不改寫(PassWithProjection 仍回原 Range)。`@int & 6..`→`6..#_`。
  **驗收代修 `2991096`**:交付版 unify 早臂為 marker×ANY,搶佔 Union 分配——
  `(10|20) & @int` 基線 `10 | 20` → 交付後 ⊥(worktree 反事實 da6c05c 證實;
  **5b501e5 臂序蟲族第四例**,工單明文預裁 DECLINE 仍被違反)。修:早臂只擁有
  marker×Range,其餘 DECLINE 落回既有下游臂;永久護欄
  `guard_union_x_type_marker_distributes` 追加。
- **✅ E2 分派鍵含 Range**:(1) `apply_single_rule` 認 `%val` 常值(態射則再 apply);
  (2) `resolve_pattern` 對含 `..` 鍵 `parse_expr_only`→Range;(3) `filter_minimal`
  比 **pattern** 精化(`p_i & p_j == p_i`⇒j 非極小);(4) `apply_morphism` 對
  pattern 表(`%morphism` 且有非數字非 meta 鍵、無 `%builtin`/`%rules`)走
  `dispatch_morphism`——排除 curry 數字鍵(防 `math.add` 部分套用被盜)。
- **✅ E3 Range 正交補(meet 語境)**:`try_meet_not_range` 辨 AST `!(e)` 且 e→Range
  →成員否定(Union 分配);standalone `!(range)` 仍 ⊥(無閉形式,fmt v2 凍結)。
- **✅ E4 `@Name` nominal 引用(2026-07-11 結案,零代修——第二例)**:交付
  `9db9090`+驗收 `52353d1`。解析順序改:內建保留集(from_name≠Unknown)→標記
  (不可遮蔽,活釘);其餘 `@Name` 走正常查找鏈(lazy/record_dep;prefix-alternates
  之故,裸名定義亦可被 `@Name` 引用——既有跨前綴機制);查無→Unknown 標記直通。
  deref 即值:密封 `{{}}` 經 deref 保 SPEC_03 窮盡 schema;`@float` 投影穿透模板;
  遞迴型別頂層 force+欄位 thunk 可終止。**README 門面範例端到端首次通過**
  (README 容器已修 `{{}}`→`{}`,spec `3e7773f`)。觀測面 CAID 位移(標記→定義值,
  合法);bn_serial 未動。校準附帶收穫:`10&(@X|@Y)` 舊為 `10|10` 直通不去重,
  今經分配收斂為 `10`(通用 Union 去重仍另案)。**遺留**:use-before-def 靜默直通
  (演化時序語義+Unknown 直通疊加;「引用永不定義之 @Name」lint → 想法 D Tier 1)。

**驗收(2026-07-11,驗收方;交付方 5355ef7 曾自我宣告結案——結案權在驗收方,
本節為修正版)**:通過,一件代修(`2991096`,上述臂序回歸+revert 非目標區
假前提編輯:`strip_plain_quotes` 系列——註解宣稱 to_string_plain 加了引號但
該函數從未被改,開發殘留)。探針 26/26(25+1 驗收護欄)、workspace
**693 過 0 敗 3 ignored**、`dispatch_test` 原樣綠、CLI 對抗掃全對。
已知角落(不修):`try_meet_not_range` 對 `!(非Range) & x` 雙重求值 inner
(fuel 重複計費;spec 無 fuel/次序承諾,合法差異)。探針軸修正一處
(`assert_union_plain` plain→to_nlang)= 開單方校準 bug,交付方忠實修復。
E4 記錄補回:README 門面範例 `~payload & @Adult` 因此不 enforce;裸名模板
`T: {…}` 則正確坍縮——nominal 解析未接線,件級大,獨立工單。

**引擎 v0.2.0-beta.2 定版(2026-07-11)**:nlang-tools top `1bbe4b6`,tag
`v0.2.0-beta.2`(squash dev;tie-back 照拓撲)。內容 = E1–E4 弧線全量
(708/0/3、108 套);REAL_05 L1-05 合規向量自此可執行、SPEC_03/06/07 分派
範例與 README 門面範例全部落地。積極 commit 方針:引擎側今後每完成一個
語義弧線即 squash 定版(user 裁示 2026-07-11)。

## 合規矩陣曝光之引擎缺口(2026-07-11;已結——見下方 L2-17 結案條)

- **L2-17 發散偵測缺席**:`a: a + 1` 觀測 `a` 現得 **`_`**(自指查無 → 開放項
  → Top)——應 ⊥ `#divergent`(REAL_05 §2 L2 義務「循環偵測」)。`_` 屬
  **宣稱萬有的靜默錯**類(同 5b501e5 家族的嚴重度,不同機制)。修法方向:
  thunk force 週期偵測(觀測中 thunk 重入 = 自指)。
- **⊥ 印出 `%cause` 標籤**(nit):現以人話註解印因果(如 free-$ P3 註解),
  conformance runner 的 cause 比對因此暫為 SHOULD。統一印 `%cause: #tag`
  後可升 MUST(L3 前必須)。
- 兩件可併一張小工單;探針即 conformance 語料(L2-17 已在庫,#divergent
  斷言待引擎)。

- **✅ L2-17 發散偵測 + ⊥ %cause 列印(2026-07-12 結案,零代修——第三例)**:
  交付 `3db91f1`,驗收全套重跑 **718/0/3**、探針 10/10、conformance **45/45**
  ——**裸核門檻(REAL_05 Level 2)首次全綠**。機制三層:`in_flight`
  (thunk content-hash 重入)+ `force_coord`/`computing`(公開座標重入;
  `~` 私有與固態值不設閘,HOF 免誤殺)+ evolve 期欄位座標標記;open-miss
  Top(非字面 `_`)具體化為 Thunk,互指環才活得到 force 期偵測。⊥ 顯示
  `_|_ (%cause: #<tag>)`(to_nlang + to_string_plain 對齊 `#tag`);
  bn_serial 未動(Bottom hash 走 cause 判別字,查證屬實)。`#divergent`
  可入 force memo(工單預授權)。
  **行為變更(有意,配套)**:`unify_combo` 對 Top&⊥ 存單欄 ⊥ 綁定——
  欄內衝突(`a: 1 & ""`)從 evolve 期報錯改為演化成功、觀測該座標得
  `_|_ (%cause: #conflict)`;雙邊真衝突(staged 與 incoming 皆非 Top)
  仍中止演化。座標級 ⊥ ∈ 格,裁為誠實化;conformance 雙通道判定兩式皆容。
  **宣稱修正(記錄,非代修)**:交付訊息稱「forward refs survive」——
  bare 前向引用(`out: a` 先於 `a: 5`)交付前後皆 `_`,無迴歸亦無改善;
  具體化只服務環偵測。前向引用解析(演化序不敏感)另案。
  驗收加測五向量全綠:發散 memo 兩次觀測穩定、發散不污染鄰座標、
  同 content-hash thunk 順序使用不誤觸、線性鏈、菱形共享依賴。
  活釘邊界全數保持:factorial 120、未定義名 `_`、`#fuel_exhausted` 不改判、
  free-$ `#no_context`、環×Union `_ | 1`(Top 分支維持開放)。

**引擎 v0.2.0 定版(2026-07-12)——首個裸核版**:nlang-tools top `bde3025`,
tag `v0.2.0`(squash dev;tie-back 照拓撲)。內容 = L2-17 弧線(發散偵測
三層 + ⊥ %cause 顯示 + Top&⊥ 單欄綁定)。**定版驗證於 tag 所在 commit
實測**:718/0/3(109 套)+ conformance 45/45 + `oo --version` = 0.2.0。
VERSIONING §3 之「無 pre-release 標 = 通過 REAL_05 矩陣」自此有第一個實例;
規格 v0.2.0 ↔ 引擎 v0.2.0 對位完成。(定版過程一則環境註記:WSL2 對
/mnt/d 的 target/ 寫入曾連續 I/O error 5,`cargo clean -p` 後復原——
非程式碼問題,重驗全綠後才上 tag。)

- **✅ bare 前向引用解析(2026-07-12 結案,零代修——第四例)**:交付
  `f9dd657`,驗收 736/0/3、conformance **47/47**(L1-26/27 前向引用
  = SPEC_03 交換律可執行化)。兩層修:(1) 引擎——L2-17 的 path 環守衛
  不再把 thunk **指向**的路徑標進 `computing`(淨刪除;保留檢查的語義
  轉為「引用正在 force 中的祖先座標」=真環,自環由 in_flight
  content-hash 收口)——bare-path 引用鏈(`out: mid`/`mid: base`/`base: 1`)
  誤殺 #divergent 根除;(2) CLI——`run_one_shot` 改為全檔全欄 evolve 完
  → 統一 store-put(CAID 目的保留)→ observe,逐欄過早固化根除,跨檔
  前向引用同修。對抗矩陣:欄位重排等價、鏈入環/鏈旁環/三跳環/裸自指
  判定全對。REPL 與 `oo evolve` 逐步語義明文不動。真環 ⊥ 側活釘
  (`a: b`/`b: a`)全程未鬆。

**引擎 v0.2.1 定版(2026-07-12)**:nlang-tools top `d654fdb`,tag `v0.2.1`
(前向引用弧線;736/0/3 + conformance 47/47 於 tag 所在 commit 實測)。

## 開單中(2026-07-12):Union 冪等去重 + R4 use-without-def lint

雙子單(nlang-tools `docs/union_dedupe_lint_handover.md`,探針 10 紅+15 活):
A. SPEC_01 join 冪等律落地——結構等值去重、保首次出現序、不動既有排序、
   bn_serial 不動(觀測面位移合法);L1-28 已入語料,收案 = **48/48**。
B. R4 lint(oo/nlint 零引擎變更):檔內永不定義之名(裸名/`& @Name`)Warn;
   前向引用已合法化不得誤報;保守寧漏勿誤,8 支活釘即法律。
開單校準附帶收穫:**float 顯示怪癖**——`1.0` 之 to_nlang 印 `1`
(`1 | 1.0` 印 `1 | 1`);遺留隊列,另案。

- **✅ Union 冪等去重 + R4 lint(2026-07-12 結案,一件代修)**:交付
  `0b0a788` + 驗收代修(nlang-tools dev:多參態射誤報修 + 護欄)。
  A:`value::normalize_union`(平坦化=結合律 + 結構等值首現保留 + 單倖存
  坍縮)接上七個建構出口;unify 分配改先去重後 cap;排序未動;
  `PartialEq` 含效果標記,同值異效果不併;oml De Morgan 單欄包裝人工物
  一併修正(列帳)。conformance **48/48**(L1-28)。
  B:R4 use-without-def Warn(nlint 零引擎變更)。**代修**:多參態射
  `x y -> …`(Apply 形參數位)第二參數誤報——`collect_param_names` 增
  Apply 臂;開單方共責(活釘只釘單參)。全語料掃:conformance 48 檔
  零 R4;examples/tests 僅真陽性(`/add`、`/set_y`——舊 fixture 類,
  R4 反哺為語料清理清單工具)。驗收終態 **762/0/3**(761+護欄)。

**引擎 v0.2.2 定版(2026-07-12)**:nlang-tools top `c063db1`,tag `v0.2.2`
(Union 冪等 + R4 lint 弧線;762/0/3 + conformance 48/48 於 tag 所在
commit 實測)。單日三定版(v0.2.0 裸核 → v0.2.1 → v0.2.2),每弧線
一版的節奏成立。

## 語料清理曝光之引擎缺口(2026-07-12;已量測,待裁決/派單)

.n 語料清理(11 件舊期望歸零,unit 65/0、integration 7/0;R4 掃描歸零)
過程中曝光三個新缺口 + 一個既有隊列項的量測補充:

- **G1 combo 等值破損(兩家族)**:綁定後完全相同的 combo,`x == y` 與
  `x = y` **皆 `#false`**(`x: {a:1}` / `y: {a:1}`;重排亦同;原子/列表
  正常)。而 `normalize_union` 對相同 combo 正確去重(`{a:1}|{a:1}` →
  單支)——洩漏在 **cmp 求值路徑**,非 `ComboVal::PartialEq` 本身。
  疑向:cmp 之 collapse 拿到的 combo 內欄仍為帶 span 之 Thunk / 或身分軸
  欄位滲入。**需裁決 + 派單**(SYNTAX_06 對 combo 等值的預期行為順帶釘死)。
- **G2 `/` 前綴柯里定義全滅** → **已重新診斷並解體(2026-07-12,見下
  「G2 重診斷」節)**。原帳範圍錯誤:`/` 從來不是變因;真因 = G2-M
  多參糖未去糖 + G2-S root 內建 `/add` 撞名毒宇宙 兩蟲疊影。不撞名
  `/` 定義(`/myadd`、`/assert_eq` 顯式柯里)全形態正常。原「內層態射
  被吞為鍵 `y`」證據為誤讀——那是柯里吃掉一參後的**正確**剩餘態射。
- **G4 union 去重 × 導航**(去重案後續件,不翻案):meet 後全支存活並
  去重為單 combo 時,display(force_recursive,已掛 normalize)見單支,
  **路徑導航拿到去重前 Union** → `#invalid_path`。單支存活(衝突殺支)
  之導航正常。修向:導航/force 路徑補 normalize 掛點。
- **G3 補量測**(既有隊列:runaway cause 精化):`(/recursive 1).%type`
  → `#conflict`(期 `#divergent` 或 `#fuel_exhausted`)。

語料側全部以繞道處理並逐檔標注(欄位斷言繞 G1、裸名定義繞 G2、
衝突殺支繞 G4);test_canonical 移 pending 等 G1/G3。

## G2 重診斷 + 工單開出(2026-07-12)

開單前偵察推翻原 G2 帳載。逐項量測後 G2 解體為三個獨立缺陷:

- **G2-M 多參糖未去糖**:`x y -> body`(SYNTAX_11 §表格明釘「柯里化
  多參數(空白分隔,自動柯里化)」= 合法)解析為 `Morphism{param:
  Apply(x,y)}`,eval 打包規則鍵退化 → 分派永不命中。**裸名與 `/` 同壞**
  (`aeq 5 5` → `_`;`5 |> aeq 5` 默默回傳 `5`)。裁定:AST 建構期摺疊
  為巢狀 Morphism(僅葉子全裸單段路徑之 Apply 鏈)。
- **G2-S root 內建影蓋毒宇宙**:root 頂層規則軸**恰有一個**內建座標
  `/add`(math.add 閉繭)。使用者 `/add:` 定義 evolve 靜默成功,毒發於
  observe 入口 `unify(root, staged)`(閉繭缺 `%rules` → MissingKey ⊥)
  → **全宇宙觀測皆 ⊥ #conflict、無路徑、exit 0**(對照:資料軸衝突
  於 evolve 即死、帶名、exit 1)。裁定:root 座標單調演化,unify = ⊥
  即於 evolve 邊界帶名報錯。
- **G2-C 原子×態射繭之 `%val` 吸收**:do_unify Atom×Combo 臂無條件塞
  `%val`,`/add: 7` 令閉繭長新鍵無衝突。裁定:combo 為態射
  (`is_morphism`)時 → ⊥ #conflict;非態射 combo 吸收行為保留(已釘)。
- **G5(新缺口,本單範圍外)**:tuple 參數 `((x, y) -> …)` 解析正確
  (`Morphism(Tuple[…])`)但引擎分派側解構**未實作**——全應用形態 `_`
  (juxta / pipe / inline 皆試)。SYNTAX_11 規則 4 明釘其合法。另擇期派單。

語料當時全滅真相:斷言庫用多參糖(G2-M)+ 範例慣用 `add` 這唯一撞名字
(G2-S),兩蟲疊影誤判為「`/` 全滅」。教訓:**最小重現須做變因隔離
(裸名對照組 + 換名對照組),單一例證不得概括成類**。

工單:tools `docs/g2_shadow_multiparam_handover.md`;預先提交探針
11 紅門(interpreter 10 + CLI 1,今日全紅實測)+ 12 釘(今日全綠)。
conformance 增 **L1-29**(多參柯里,開單時紅 = 工單門)、**L1-30**
(`/` 定義應用,即綠入法):現況 49/50。

**G2 三件結案(2026-07-12,零代修第四例)**:模型 #3 交付 `05e62ca`,
驗收 `60cdf44`。G2-M = parser `fold_multiparam`(僅摺裸單段 Path 之
Apply 鏈,tuple/多段葉不摺,AST 反例實測);G2-S = `universe.evolve`
寫入座標對 **root** 值 unify=⊥ 即 Err(大聲 Evolution Conflict,
staged×staged 舊路徑不動);G2-C = do_unify Atom×Combo 加 morphism
guard(非態射 `%val` 吸收保留,已釘)。量測:探針 23/23、workspace
**785/0/3**、語料 72/0、conformance **50/50**。對抗邊界(混合鏈柯里、
行內部分應用、參數遮蔽、`~%Math` 影蓋不變、R4 掃描零旗)全淨。
觀察在案:`~x y ->` 亦摺(pk 抽取本剝前綴,行為等價);G2-C guard
整顆 clone 判定(低效非錯,perf 波再收)。遺留:G5 tuple 解構、
G1、G4、`~%` 系統軸影蓋靜默(本次量測確認交付前後一致,另議)。

**引擎 v0.2.3 定版(2026-07-12)**:top `8d97c4f`(squash G2 弧 + 語料
清理),tag 於實測 commit(workspace 785/0/3、語料 72/0、conformance
50/50 皆於 tag 目標重測)。tie-back `1d9e184`。

## G5 工單開出(2026-07-12):tuple 參數位置解構

現況量測:`((x, y) -> …)` 解析正確(`Morphism(Tuple[…])`),eval 打包
pk 抽取對 Tuple 落 `_` fallback,`apply_single_rule` 只綁 `it`/`0`/鍵名
→ `x`/`y` 從未入 scope → 全應用形態回 Top。柯里×tuple 嚴格對偶
(SYNTAX_09 §2)今日已健康(`(x y -> x) (3,5)` 整包綁 x,雙面已釘)。
裁定:R-P 打包(全裸單段 Path 之 Tuple 參數 → 規則附 `%params` 元資料;
巢狀/混形不動)+ R-B 綁定(tuple 形 combo、arity 精確,敗 → ⊥
#conflict;`it`/`$` 整包綁定保留)。工單 tools
`docs/tuple_destructure_handover.md`;探針 8 紅門 + 7 釘(已校準)。
conformance 增 **L1-31**(開單時紅 = 工單門):現況 50/51。

**G5 結案(2026-07-12,零代修第五例)**:模型 #3 交付 `8de3144`,驗收
`27d84fe`。eval 打包 Tuple 臂(規則鍵 `"(x, y)"` + `%params` 閉繭)+
apply_single_rule 解構(force 後驗 data 軸恰 `0..k-1`、精確 arity,敗
→ ⊥)。量測:探針 15/15、workspace **800/0/3**、語料 72/0、conformance
**51/51**。對抗邊界:巢狀 tuple 守門未偷跑、**Union 引數分配先於分派
→ 逐支解構**(`((1,2)|(3,4)) |> tf` → `3 | 7`)、Unit 拒絕、重複參名
後者勝(=柯里遮蔽對偶)、`it` 參名顯式勝。觀察在案:tuple 形判定僅
驗 data 軸(帶他軸而 data 吻合亦過,罕見形,不改);參名 `it` 遮蔽
整包(規格未著墨,留跡)。

**引擎 v0.2.4 定版(2026-07-12)**:top `09ef211`(squash G5 弧),tag
於實測 commit(800/0/3、72/0、51/51 皆於 tag 目標重測)。tie-back
`d897002`。

## G4 重診斷 + 工單開出(2026-07-12):Union 路徑導航

原帳「去重 × 導航」**範圍錯誤**(臂序蟲族之外的第三次帳載修正——變因
隔離教訓再驗)。反事實:同向量於 v0.2.2 行為與今日全同,去重是紅鯡魚
(衝突殺支縮成單倖存才「能導航」)。真相:**任何真多支 Union 的路徑
導航皆 ⊥ #invalid_path**——`navigate_segments`(lib.rs:1380)只有
Combo 臂,Union 落 catch-all。從未實作。
裁定(SPEC_07 平等演化、觀測投影逐支泛函):逐支導航(單值基準已釘:
開放缺欄 → `_`、原子 → ⊥)→ ⊥ 支剔除;全 ⊥ → ⊥ #invalid_path(今日
catch-all 恰同判,已降釘看守);倖存過 normalize_union;**Top 缺欄支
保留**(誠實疊加 `_ | 2`,鏡照單 combo 開放世界)。
工單 tools `docs/union_nav_handover.md`(`5c28a08`);探針 6 紅門 + 7 釘
(校準時發現 all-⊥ 案今日即綠 → 降釘,紅門淨 6)。conformance 增
**L1-32**(`({a:1}|{a:2}).a` → `1 | 2`;開單時紅 = 門):現況 51/52。

**G4 結案(2026-07-12,零代修第六例)**:模型 #3 交付 `fef564c`(宿主機
中途崩潰,恢復後補 commit;驗收方於同內容全套實測),驗收 `c8bc908`。
navigate_segments 加 Union 臂:單段逐支投影(尾段外層續走)、⊥ 支剔除、
全 ⊥ → #invalid_path、normalize_union、Top 缺欄支保留。量測:探針
13/13、workspace **813/0/3**、語料 72/0、conformance **52/52**。對抗
邊界:支內 Union 攤平(`1 | 2 | 3`)、導航結果續管道(`2 | 3`)、混深
多段逐段匯總(atom 支於第二段正確剔除)。federation 語料之 G4 繞道
(衝突殺支)可於下次語料波改回全支存活斷言。

## G1 裁定草案(2026-07-12,待批)

病灶釘死:cmp 拿**未固化** combo,Thunk 等值比 AST(含 span、符號拼寫)
→ 行內字面量 `{a:1} == {a:1}` 都 #false;混血塌縮 `(3 & {note}) == 3`
亦 #false。草案 tools `docs/g1_combo_equality_ruling_draft.md`:
R1 `=` = 固化後外延結構等值(六軸+closed+relations,巢狀同關係,與
去重同一等值 = 引擎唯一等值,效果參與);R2 `==` 塌縮後仍非原子 → ⊥
#conflict(不得默默 #false),混血塌縮後照原子家族;R3 固化防火牆
(span/拼寫不得影響語義)。待批決策點:Q1 `==` 誤用 ⊥ vs 併 `=`;
Q2 效果參與與否。批准後 L1-33~36 入庫 + 開單。
鄰區另案:`<`/`<=` on combo(§4.10)、cmp × Union 分配。

## v0.2.5 定版 + G1 裁定批准入法 + 工單開出(2026-07-13)

**引擎 v0.2.5 定版**:top `d4cc816`(squash G4 弧),tag 於實測 commit
(workspace 813/0/3、語料 72/0、conformance 52/52 皆於 tag commit 重測)。
dev tie-back `d21f1b2`。

**G1 裁定批准(使用者,2026-07-13)**:Q1 = `==` 遇不可塌縮 combo →
**⊥ #conflict**(大聲失敗);Q2 = 效果標籤**參與** `=`(與去重同一
等值關係,全引擎唯一等值);Q3 巢狀遞迴同關係(無爭議)。入法:
SYNTAX_06 §4 #11(`=` 固化後外延結構等值)/#12(`==` 家族誤用 ⊥;
混血塌縮後照原子家族)/#13(固化防火牆:span/拼寫盲)+ §2 規則 3、
§4 #5 #6 交叉引用。conformance 增 **L1-33~36**(字面量 `=`/綁定名
span 盲測/`==` 誤用 ⊥/混血塌縮 `==`),校準:**開單時四紅**(今日皆
#false),矩陣 52→**56**。工單 tools `docs/g1_combo_equality_handover.md`
(探針 `combo_equality_probe_test.rs`,紅門+釘照例預先提交校準)。
病灶地圖:cmp 求值路徑固化缺失(eval 側),非 PartialEq;
`normalize_union` 的結構等值已正確 → 修法方向 = cmp 借同一關係。

**探針校準記錄(2026-07-13)**:紅門 11 全紅、釘 14 全綠。兩件校準
發現:(a) `h != 4` 今日恰好 #true(combo≠atom 誤打誤撞)→ 按規降釘
(修後須經裁定路徑同判);(b) **新缺口 G6**:混血節點**觀測**今日印
全 combo(`{ %val: 3, note: "n" }`,run/observe 兩路皆然),SYNTAX_06
§4 #6 明文「觀測 `x` → `1`(讀 `%val`)」——規格-引擎歧異,另案
不併 G1(變因隔離);探針以 `pin_hybrid_observe_current_full_print`
凍結今日顯示,防 G1 交付順手改,G6 裁定後解凍。

**G1 結案(2026-07-13,零代修第七例)**:模型 #3 交付 `f5e71fc`,驗收
`c37bca1`。`=` 兩側 force_recursive 後走全引擎 PartialEq(原子特判臂
移除 → effect 參與);`==`/`!=` 局部剝 `%val`、無 `%val` → ⊥ #conflict
(吸收檢查在剝殼前);span 盲落關係層(Code/Thunk without_spans,
cmp 與 dedupe 同一關係)。語料 4 斷言 `==`→`=` 合法改拼(list 非塌縮)。
量測:探針 25/25、workspace **838/0/3**、語料 72/0、conformance
**56/56**。對抗:`!=` 誤用不依值皆 ⊥、混血雙側剝殼、家族對偶
(`= 3` #false vs `== 3` #true)、v0.2.5 反事實無未申報移動。

**引擎 v0.2.6 定版(2026-07-13)**:top `309ce3f`(squash G1 弧),tag
於實測 commit(838/0/3、72/0、56/56 皆重測)。dev tie-back `da6af2c`。

**G6 歧異面全量測(2026-07-13,v0.2.6)**:病灶單根——值語境塌縮只認
**純包裝**(`is_pure_wrapper`:僅 `%val`+`%`-meta 欄),混血(帶非-%
資料欄)不塌。三個症狀面 vs 兩個健康面:
| 路徑 | 規格(§4 #6 及其蘊涵) | v0.2.6 實測 | 判 |
|---|---|---|---|
| 觀測整體 `x` | `1`(讀 %val) | 印全 combo | **歧** |
| `x + 1` 算術 | 2(值語境讀 %val) | ⊥ #conflict | **歧**(鄰接) |
| `x \|> inc` 管道 | 2 | ⊥ #conflict | **歧**(鄰接) |
| `x.name` 導航 | "Alice" | "Alice" | 合 |
| `x == 1` | #true | #true(G1 剝殼) | 合 |
| 純包裝 `1 & {%note:"m"}` | 塌 | `1` | 合 |
裁定面待定:「讀 %val」只管觀測顯示,還是一切值語境統一律(觀測+算術
+apply)?若統一(推薦),修法 = G1 `atomic_family_operand` 的一般化
(值語境塌縮 helper),落三點:觀測投影、math 運算元、apply 強迫。
CAID 無虞(bn_serial 非 to_nlang)。

**G6 裁定批准 + 工單開出(2026-07-13)**:使用者裁**統一值語境律**,
並點出對偶:今日觀測 x 的全 combo 輸出正是 `<<x>>` 該給的。入法:
SYNTAX_06 §4 #6 值語境統一律(觀測遞迴/math/應用衍生/原子比較讀
`%val`;導航/`=`/結構態/普通 combo 不塌)+ SYNTAX_07 §4 #6 混血兩態。
補量測:`<<x>>` 今日已回全節點(結構態半邊本來就對)、`x |> (p ->
p.name)` 今日綠(引數全節點傳遞須保住——防綁定點剝殼越權)、
`<<literal>>`/結構別名今日全節點(三支結構釘)。conformance 增
**L1-37~39**(觀測/算術/管道;開單時三紅),矩陣 56→**59**。工單
tools `docs/g6_hybrid_collapse_handover.md`(8 紅門+10 釘已校準;
G1 檔臨時顯示釘同 commit 退役,案移 G6 檔)。修法地圖:eval_math
:796 collapse 只解純包裝 → helper 一般化;顯示塌縮放觀測投影層、
勿進 to_nlang(結構態同用);Ref 中介 = 結構視角。

**G6 結案(2026-07-13,一件代修;七連零代修止)**:模型 #3 交付
`ce7a2cc`,驗收代修 + 紀錄(tools dev)。實作:`value_context_operand`
一般化(math+原子 cmp 同 helper)、管道/應用零改動衍生通過、觀測投影層
`project_value_context`(遞迴,不進 to_nlang)、結構態 = Ref 不強迫 +
`<<非路徑>>` 之 `%structural`/`%node` 標記(刻意非純包裝 shape 防 merge
剝除)。**代修**:標記擋導航——`lit.name` 回歸 `_`(v0.2.6 反事實
`"Bob"`)→ navigate_segments 解包標記 + 代修釘。量測:探針 19/19、
workspace **856/0/3**、語料 72/0、conformance **59/59**。超單記帳:
math 看穿結構視圖(`<<lit>> + 1` → 2,合統一律);G2 釘改寫意圖保全
接受(探針修改權在驗收方,補規)。**相容性**:舊宇宙存檔之結構字面量
無標記 → 新引擎坍縮顯示(語義重讀;fmt 位元格式未變,合法差異)。
遺留另案:`<<x>>` 元欄材料化、原子 pattern × 混血 dispatch、
混血聯集支序(v0.2.6 已然 `2 | …`,非 G6 移動)。

**引擎 v0.2.7 定版 + 版號綁定(2026-07-13)**:top `acaa6cf`(squash G6
弧 + 版號綁定),tag 於實測 commit(856/0/3、72/0、59/59 皆重測;期間
宿主磁碟滿,清 target/debug 後重測,非代碼因素)。dev tie-back `e35da39`。
**`oo --version` 自此綁 git tag**(crates/oo/build.rs:`git describe
--tags --always --dirty=+`,submodule-aware gitdir 解析,HEAD/refs/tags/
packed-refs 變更觸發重建;無 git 時退 CARGO_PKG_VERSION;oo Cargo.toml
同步 bump 為切版步驟)。tag commit 上實測 `oo v0.2.7`;非 tag 建置誠實
顯示 `v0.2.N-<ahead>-g<hash>[+]`。切版協議新增末步:tag 後重建並驗
`oo --version` == tag。(舊帳:v0.2.2 起 Cargo.toml 版號漂移至此修正。)

## G3 重診斷 + 裁定草案(2026-07-13,待批)

帳載範圍修正(第五次):G3 非「runaway cause 精化」——**視界抹除**。
量測鏈:runaway/裸名/同引數皆 ⊥ #conflict、座標自指 #divergent 正確、
⊥ 引數過 apply 原因保全、**平場 4000 項加法也 #conflict**(轉換通用,
與 runaway 無關)、4000 元素 list 正常(燃料死點在 math 鏈)。根因:
預設策略 Blur → 耗盡產一等視界值 `Value::Blur`(SPEC_08 #blur 快照,
顯示/CAID 皆已實作)→ **值語境消費點無 Blur 臂**:eval_math catch-all
鑄 ⊥ #conflict(視界→衝突,身分抹除);原子 cmp 漏到結構比默默 #false
(G1 同謊言類)。草案 tools `docs/g3_blur_erasure_ruling_draft.md`:
R1 值語境 Blur 吸收律(原樣傳出,不得改寫本體地位)/R2 cause 誠實
(runaway = #fuel_exhausted;#divergent 保留偵測案)/R3 meta 觀測回
BlurCause。待批:Q1 吸收 vs 降轉 ⊥(推薦吸收);Q2 test_canonical 期望
= #fuel_exhausted(推薦)vs 舊註 #divergent。鄰區另案:同引數偵測升級、
預設燃料量級、`=`×Blur、timeout 禁 blur(已法)。

**G3 裁定批准 + 工單開出(2026-07-13)**:使用者按推薦裁(Q1 吸收傳播、
Q2 #fuel_exhausted);執行者工程補充採納(引數載體/消費者拆清——
綁定/force 邊界只量測一筆不預設大改;helper 不擴權,Blur 短路在呼叫前
與 Bottom 短路並列)。入法 SPEC_08 §3.2.2(值語境吸收/引數載體/cause
誠實/meta 回 BlurCause)+ REAL_04 表註。conformance 增 **L2-21/22**
(runaway %type、平場 %cause;開單時兩紅),矩陣 59→**61**。工單
tools `docs/g3_blur_erasure_handover.md`(9 紅門+6 釘已校準;釘含
L2-17 #divergent、⊥ 短路保全、`=`×Blur 現況凍結;Strict 路徑交付
自測義務)。工單自本張起明文:**全部探針檔皆紅線**(G6 教訓補規)。
test_canonical 出 pending 併入本單(G1+G3 雙阻塞已除;== 改 = 、
期望改 #fuel_exhausted)。

**G3 結案(2026-07-13,零代修第八例;協議違規註記第二次)**:交付
`2811437`,驗收紀錄 tools 工單檔。吸收臂:math/原子 cmp/一元/`<=>`/
Apply 兩側/apply_morphism 入口(⊥ 先 Blur 後、helper 前);R4 meta 回
BlurCause;深度門改報 FuelExhausted(R3 法理;舊 StackOverflow→
Divergent Strict 映射成死臂,清理另案);oo CLI 主執行緒 64MiB。
量測:探針 15/15、workspace **871/0/3**、語料 **74/0**(test_canonical
出 pending)、conformance **61/61**。Strict 驗收方獨立穿鏈自測綠。
對抗:值語境全吸收;`big.name` 導航 × Blur → ⊥ #invalid_path(座標
語境,法未涵蓋,**另案候選**)。協議:divergence 釘遭單方遷移
(內容追認、程序違規第二次;下次直接計代修)。遺留另案:nav×Blur、
`=` 家族×Blur、Union×Blur、同引數偵測、死臂清理、預設燃料量級。

## 視界參數劃家裁定(2026-07-13,已批)

使用者裁:**規範家 = `~%Config`**(名字不換),欄位裸名、單次觀測
全域生效、引擎必實作;**節點級 `%fuel` 等降級為參考性提示非硬性**
(使用者修正:`%` meta 本有引擎彈性,第三方實作 per-node 不違規;
採納者把實際生效參數入 blur CAID → 單引擎決定論不受影響,跨引擎
一致性僅在 ~%Config 面保證)。入法:SPEC_08 §3.1 增訂(規範家+降級
條款+轉發代數未立法聲明)、SPEC_09 §6 字典注記、SYNTAX_08 特徵表
例外注記+範例改標。背景:引擎 ~%Config 已存在(註解誤稱出處
SPEC_09 §6——該節原是 % 欄位字典,未立過 ~%Config)、無任何
per-node 讀取;`~%Engine.state.strategy`+`/set_strategy` 與
`~%Config.%strategy` 雙家並存。**引擎收斂單待開**(G3 後):欄位
`%fuel`→`fuel` 裸名化、策略併一家、節點視界提示 lint(想法 D 儀器)、
conformance 向量(觀測 ~%Config.fuel = 10000)。

**config 收斂單開出(2026-07-13)**:工單 tools
`docs/config_home_handover.md`。施工面:欄位裸名化(含 `%max_depth`→
`max_unification_depth` 對齊字典)、補 `max_lifting_depth` 佈線、策略
三家併一(`~%Config.strategy` 初始 + `/set_strategy` 活 ctx 覆蓋保留 +
`~%Engine.state.strategy` 死展示欄移除)、R5 節點視界提示 lint(想法 D
儀器第二件)。探針 7+3 紅門、3+3 釘已校準;L2-23 紅(今日 `_`,
`%` 欄名被 meta 軸吞)。工單頭明文:釘因新法必紅 → 停下報驗收方,
單方遷移計代修。

**config 收斂弧結案(2026-07-14,零代修第九例)**:交付 dev
`7763bb3`、驗收 `daa0ba7`。七欄裸名(genesis+eval_context 同步;
`%max_depth`→`max_unification_depth` 對齊字典)、`max_lifting_depth`
佈線(32,EvalContext 欄位首次可配置)、策略三家併一
(`~%Config.strategy` 初始 + `/set_strategy` 活 ctx 覆蓋保留註解補明 +
`~%Engine.state.strategy` 死展示欄移除,語料/測試零引用)、R5 節點
視界提示 lint(七名、三鍵形 Named+Meta/Path/Quoted 皆掃、寧漏勿誤
——%kind/%fmap 等真特徵零誤報;想法 D 儀器第二件)。SEED_CONFIG
CAID 隨欄名更新(系統軸運行時注入,無存檔宇宙依賴)。驗收獨立重測:
探針 10/10+6/6、workspace 887/0/3、語料 74/0、conformance **62/62**
(L2-23 關門);對抗邊界:`~%Config.%fuel` → `_`(乾淨斷開)、
`~%Engine.state.strategy` → `_`、R5 對抗形全正。genesis_test 期望
遷移已申報且非探針檔——合規,無協議違規。

**引擎 v0.2.9 定版(2026-07-14)**:top `ceb08db`(squash config 收斂弧 +
oo 0.2.9 bump),tag 於實測 commit(887/0/3、語料 74/0、62/62 皆重測;
tag 後重建 `oo --version` = `oo v0.2.9` ✓)。dev tie-back `4a696aa`。

## Blur 邊界裁定(2026-07-14,已批)

G3 只立值語境;座標語境與集合家族當時明文排除,本次量測收口。
量測歧異面(v0.2.9):導航 `big.name` → ⊥ #invalid_path(僭稱知道
路徑無效)、`bigA = bigB` 同文異綁定 → **#false**(兩快照 CAID 異,
但真值皆 4000——「確定不等」被量測證偽)、聯集導航 blur 支被靜默
剔除(`({a:1}|big).a` → `1`,視界痕跡消失)、`%caid` 不可導航。
健康面:`&` 吸收、`|` 一等分支、`c.x` 儲存透明、`big = big` → #true
(force memo 同快照)、%cause/%type R4。

裁定:SPEC_08 §3.2.2 增 **#5 座標語境吸收**(非 meta 段導航原樣傳出;
聯集 blur 支存活,僅 ⊥ 支剔除)、**#6 `=` 二段律**(同 CAID → #true
=觀測決定論,必入法否則與聯集去重裂成兩關係、G1 唯一等值破功;
其餘吸收左優先,不得 #false)、**#4 擴 `%caid`**(快照身分全可判
比較 `x.%caid == y.%caid`,使用者提案;`===` 否決=一概念一拼法;
細化款不另立——%caid 路線已覆蓋需求)。`==` 雙 blur 只傳左側 cause
=既有 G3 法不動(兩側 cause 各自可由運算元 meta 觀測,打包=鑄新值
違 R1)。`<`/`<=`×blur **不入法**:量測示連 `1 <= (1|2)` 都 ⊥
#conflict——序判定於 combo/union 全域未實作(§4.10 佇列),blur
非變因(G2 變因隔離教訓);釘現況。

向量 L2-24~27(L2-25 開單時即綠=法釘;三紅=工單門);矩陣 62→**66**。
協議註記:G3 釘 `pin_lattice_eq_blur_current_behavior`(凍結 #false,
明文另案解凍)之遷移**由驗收方執行**於開單 commit,非模型 #3。

**Blur 邊界弧結案(2026-07-14,一件代修)**:交付 dev `646269d`、
驗收+代修 `ceaef12`。navigate_segments 非 meta Blur 吸收+%caid 臂;
LatticeEq 二段律(⊥ 段原封、同 CAID #true、餘左優先吸收);聯集
導航零改(blur 支投影自然存活)。**驗收代修**:交付吸收臂跳出段
迴圈——內聯 `big.name.%cause` 回整 #blur、綁定拆步回 #fuel_exhausted,
導航合成性(x.a.b ≡ (x.a).b)破;代修改續迴圈+釘(紅門只測綁定形
=驗收方設計盲點,記取:**雙拼法語境須兩形皆釘**)。終態:探針
21/21、workspace 907/0/3、語料 74/0、conformance **66/66**。對抗
邊界:`⊥ = blur` 兩向 #false(⊥ 空集運算元讀法,預裁;重開候選)、
%caid 無過度擴權、雙 blur 聯集不誤去重。**既有債曝光**:⊥ 非 meta
導航同樣跳出段迴圈(內聯/綁定兩形歧異+回覆形制不一)——另案
nav×⊥ 合成性。

## ⊥ meta 觀測整流 + `#invalid_path` 廢止(2026-07-14,已批)

nav×⊥ 合成性弧量測後擴為四面(全引擎追法,法源俱在):
**F1** ⊥ 臂跳出段迴圈(conflict/invalid_path/divergent 三因同形,
與 Blur 代修同蟲異臂);**F2** `%cause` 引擎回診斷 combo
(%expected/%found/%involved/%message/%type,**無 %val**)且
`<<路徑>>` 同形——違 REAL_04 §1(Cocoon 含 %val,直接觀測坍縮
標籤)+SYNTAX_08 §4 #3;修法=補 %val,G6 投影自動歸位;
**F3** `b: 123` 之 `b.%cause` → ⊥ #invalid_path,違 SYNTAX_08 §4 #2
(應 `_`;combo 缺欄早回 `_`,只有原子走 catch-all 中毒);
**F4** `#invalid_path` 身世查清:未立法(REAL_04/TAG_REGISTRY 皆無,
G4 裁定文誤沿用引擎拼法)→**廢止**。四鑄點分流:導航 catch-all
(原子/Top)→ `_`(原子資料軸可 `&` 混血擴欄=開放,用戶原始設計
「% meta 欄與一般欄同律預設開放」);未坍縮 %cause → `_`(同一刀);
`^` 溢出 → `#out_of_horizon`(TAG_REGISTRY §1 正典早備,含修復建議);
聯集全 ⊥ 支 → REAL_04 §4 主因果(G4 條款修訂:`({a:1}|7).a` 由 `1`
改 **`1 | _`** 誠實疊加;G4 三釘/門由驗收方遷移)。CAID parse
(lib.rs:1543)留待 cause 正典審計。BottomCause **變體只增不刪**
(fmt v2 凍結;InvalidPath 留存量讀取、停鑄;OutOfHorizon 附尾新增)。

**同日曝光記帳(不併案)**:私有軸未實施(`p.~s` → `1`,SPEC_04 §61
應 ⊥ #private_access_violation);G4 惰性 ⊥ 支未剔(`{a:(1&2)}|{a:(3&4)}`
導航回雙 ⊥ 聯集——剔除只認即時 Bottom,thunk 漏);`^` 錨定解析
於觀測語境未接(scopes 僅態射派發時填,有效 `^.a` 也 ⊥;改標後
即為誠實 #out_of_horizon,解析補全另案);cause 正典審計(BottomCause
13 變體 vs REAL_04 全表)。

向量 L2-28~31(四紅=門);矩陣 66→**70**。

**⊥ meta 整流弧結案(2026-07-14,一件代修)**:交付 dev `81dd138`、
驗收+代修 `085fe9a`。F1–F4 本體全對(⊥/Blur 雙臂續迴圈、cocoon 補
%val+防剝殼墊欄、catch-all 開放、OutOfHorizon 附尾、主因果防禦臂
=量測不可達仍留)。**驗收代修**:交付為滿足相遇序紅門移除 unify
無條件 tropical 排序 → `(1|2) = (2|1)` #false,SPEC_01 交換律在 `=`
判定層破(%id/CAID 無恙);**共責**——驗收方 `1 | _` 門與 G4 `_ | 2`
釘在任何全序排序下聯合不可滿足(教訓:**跨弧釘門要做可滿足性
聯檢**)。代修=Union PartialEq 改多重集分支等值(集合觀),顯示
保留相遇序(canonical 顯示序記帳待議)。帳實不符註記:交付表格
排序鍵說法與實際 diff 不符(內容無害,紀錄紀律一筆)。疣:cocoon
`_: _` 墊欄結構態可見(REAL_04 調和案清理)。終態:探針 26/26、
workspace 930/0/3、語料 74/0、conformance **70/70**。

**引擎 v0.2.10 定版(2026-07-14)**:top `0d97df1`(squash Blur 邊界
+⊥ meta 整流+聯集多重集等值 + oo 0.2.10 bump),tag 於實測 commit
(930/0/3、74/0、70/70 皆重測;tag 後重建 `oo --version` =
`oo v0.2.10` ✓)。dev tie-back `c10a6b3`。

## 私有軸實施裁定(2026-07-15,已批)

量測(v0.2.10):私有軸**全面反轉**——外阻全通(`p.~s`/兄弟偷看/
`_.~x` 皆洩漏)、內通全斷(**規格自身 factory 範例**回 `_`:裸名
`~key` 於 combo 內不經作用域鏈解析;唯根層活著,因根欄位直接在
scope)、態射捕獲 ⊥ #conflict(`_`+3)、`~.` 錨 parse error(文法
不存在)、外部顯示全裸(`~s: 1` 直接躺在顯示)。

裁定:**Q1 幾何內外判準**(§3.1 #5 入法)——裸名=作用域鏈=內部
人;點段 `.~key` =外部定位=⊥ #private_access_violation(含
`_.~key`;內部人恆有裸名,規則無例外)。**Q2 觀測投影剝除**(§3.1
#4 入法,本弧唯一新法)——顯示(坍縮+結構態)剝 local 軸;CAID/
`=` 六軸照舊(eq/%id 釘今日即綠證實 local 已參與內容身分)。
**Q3 值捕獲**——body 裸 `~key` 經定義閉包 scope 解析。**Q4 `~.` 錨
廢止**(§2.2)——用戶考證設計史:最初 `~`≈$HOME、`.`≈路徑分隔、
`^`≈`..`,故 `~.a ≡ ~a` 純冗餘且誘發 `~.~a` 之問;一概念一拼法,
拿掉;文法不含=引擎天然合規,補 parse-error 釘防未經裁定復活。

**陷阱(工單釘)**:`~%Name` 系統軸鍵同樣以 `~` 開頭——剝除與
點段封鎖**必須豁免 `~%` 前綴**(L2-23 `~%Config.fuel` 向量在門口
守著);語料 test_entropy 根層 `~c`/`...~c` spread =裸名路線,須
不受影響。

向量 L2-32~35(四紅=門);矩陣 70→**74**。bottom_meta 釘
`pin_private_axis_current_behavior`(凍結 `p.~s` → 1,明文另案)
之遷移**由驗收方**於開單 commit 執行。

**私有軸弧結案(2026-07-15,零代修第十例)**:交付 dev `dc1a807`、
驗收 `9cf5a52`。外阻=Combo 臂攔 `~` 段(`~%` 豁免);內通=
`seal_defining_scope`(定義 combo 作 scope frame 注入 Thunk 閉包;
local 空跳過防公有 Thunk 等值污染);捕獲=frame+pipe RHS Thunk
固化(Ref 不強迫=Stage 3 晚綁定);剝除=strip_local_axis 移動式
遞迴接 G6 投影雙路。對抗全正:遮蔽 11/雙 frame 13/系統軸完好/
閉包 frame 已剝、私值不現身(`~s` 僅以識別字現於 %code AST debug
顯示=原始碼非 local 軸)。終態:探針 19/19、workspace **948/0/3**、
語料 74/0、conformance **74/74**。**既有債曝光記帳**:spread 滲出
(外部 `{...p, peek: ~s}` 取得秘密副本——spread×私有未立法,外洩
原語另案)、`--observe` 根私有=內部人讀法(記錄)、%code 裸印
Rust Debug AST(顯示疣另案)。

## spread 私有保全開單(2026-07-15;引擎追法,法=SPEC_03 §3.1 既有)

量測:spread 無條件搬運六軸——外部 `q: { ...p, peek: ~s }` 取得
local 軸副本,q 封 frame 後 peek 讀到秘密(=外洩原語;v0.2.10 時
副本已搬但讀不到,私有軸弧的 seal 使其可讀)。SPEC_03 §3.1 私有
保全條款明文:外部展開排除 `~` 欄。內外判準=SPEC_04 §3.1 #5 幾何
路線(目標 combo 現於當前 scope 鏈=內部)。`&` 合併不動(六軸
unify 為值層法;字面量另行 seal,`(p & {peek2: ~s}).peek2` 今日
即 `_`,釘現況)。向量 L2-36/37 紅=門、L2-38 綠=法釘;矩陣 77。

**同場曝光記帳(不併單)**:(1) **展開碰撞未依法交集合併**——
`{a:1, ...{a:2}}` → `{a:2}` 覆寫,SPEC_03 §3.1 明文應交集 `a: 1&2`
(資訊單調性);另案。(2) **態射體內根名解析**——
`give: (x -> {...p})` 外呼 g.a → `_`(v0.2.10 為 ⊥ #conflict,
非本弧回歸,兩版皆壞形不同);另案。

**spread 私有保全弧結案(2026-07-15,零代修第十一例)**:交付 dev
`6a06716`、驗收 `f2cee89`。`spread_target_is_insider`(嚴格 PartialEq
+退階 local 值等+五軸鍵集——安全論證:偽內部人須已持有秘密,無
資訊增益)+ `...` 臂外部跳過 local 軸,最小刀。對抗全正:偽造兩形
各拿回自己的值、雙重展開徹底斷鏈、等值兩向乾淨。終態:探針 11/11、
workspace **959/0/3**、語料 74/0、conformance **77/77**。

**引擎 v0.2.12 定版(2026-07-15)**:top `b6da107`(squash spread
私有保全弧 + oo 0.2.12 bump),tag 於實測 commit(959/0/3、語料
74/0、77/77 皆重測;tag 後重建 `oo --version` = `oo v0.2.12` ✓)。
dev tie-back `628696e`。

## 展開碰撞交集合併開單(2026-07-16;裁定已批:Q1 因果傳播/Q2 重複鍵同律/Q3 前向引用另案/Q4 循環攔直接形)

量測(v0.2.12,九病五健):**C1 碰撞=全面後者覆寫**——欄後展開
`{a:1,...{a:2}}`→2、展開後欄→1、§3.1.1 自例 status→#error、
range 覆寫(法定 5..10)、union 覆寫(法定 2)、meta 鍵同、路徑鍵
`{a:{x:1}, a.y:2}`→a={y:2}(x 丟失);**C2 原子展開**回空(法定
`{%val: v}`);**C3 ⊥ 展開**被靜默吞(法定整目標塌 ⊥);**C4 循環
展開**自身形靜默吞、祖先形失控巨型展開至燃料(法定 ⊥ #divergent)。
健康面:List 展開、Top no-op、cocoon 解封+目標開放保全、同值碰撞、
`{...{a:@int}, a:5}`→5(巧合綠:覆寫恰等交集)。根因單一:spread
臂與欄建構全走 IndexMap extend/insert 覆寫;非 Combo 展開源被
`if let Combo` 靜默略過。

裁定四款:**Q1** ⊥ 展開因果傳播(SPEC_03 §3.1 修訂舊文「標記
#conflict」——⊥-meta 整流後鑄新因=視界抹除;帳載修正);**Q2**
純字面量重複鍵同律交集(SPEC_03 §1.1 新增「重複鍵合併」=平行定義
退化形;重複字面鍵 lint 提示另議=想法 D 儀器候選);**Q3** 前向
引用×spread(`{...later}` 後定義→欄缺失;spread 建構期 eager)
**另案記帳**,本單凍結現況;**Q4** 循環檢測義務=直接名引用形
(建構中名棧),別名繞道交燃料視界兜底(記錄現況)。

向量 L2-39~42 四紅=工單門;矩陣 **81**。陷阱釘校準:enum `#{}`
關係種子×顯式欄沿現行、Blur 展開源勿動(量測記錄現況即可)。
工單 `docs/spread_collision_handover.md`(tools dev)。

**展開碰撞弧結案(2026-07-16,零代修第十二例;協議違規一筆=
交付紀錄缺席,驗收方代記)**:交付 dev `af2e989`、驗收 `b9e0249`。
`merge_field_into`(碰撞鍵 unify 交集、非碰撞鍵保惰性)全寫入點
接入;原子殼 `{%val: v, _: _}` 墊欄防剝(同 ⊥ cocoon 手法);⊥
展開 cause 原樣傳播;C4 復用既有 `ctx.computing` 零新狀態。對抗
全正:list 碰撞同律 ⊥、雙原子展開衝突/冪等淨、**別名繞道
`al: a`+`{...al}` → ⊥ #divergent 超單改善**(v0.2.12 靜默吞)。
終態:探針 25/25、workspace **984/0/3**、conformance **81/81**、
語料非 pending 78/0(pending 5 敗既有,tag 反事實同形;口徑漂移
註記:帳面舊值 74=同套件早期計數,invariant=0 敗)。**既有債
記帳**:祖先加欄變體/深層循環未攔=燃料兜底族;insider 自展開
整體顯示=無限結構;**Blur 展開源靜默 no-op**(視界痕跡被抹,
與 Q1 精神張力,另案候選);G6 on_shell 分支五面反事實中性。
違規成因補註(用戶證言):任務完成當口觸發上下文壓縮——環境
切斷非怠惰,違規照記、情節從輕。

**引擎 v0.2.13 定版(2026-07-16)**:top `158bdb0`(squash 展開
碰撞弧 + oo 0.2.13 bump),tag 於實測 commit(984/0/3、語料非
pending 78/0、81/81 皆重測;tag 後重建 `oo --version` =
`oo v0.2.13` ✓)。dev tie-back `f87a408`。

## 詞法作用域開單(2026-07-16;引擎追法,法=SPEC_04 §2.1 既有,零新裁定)

量測(v0.2.13,六病六健):**公有 combo 詞法鏈全斷**——兄弟欄
裸名 `c:{k:5, d:k+1}` → c.d=`_`、鏈式兄弟 `_`、態射體讀 holder
兄弟欄 `_`(含 spread 形)、巢狀 holder `_`、非根祖先提升
`w:{k:5, c:{d:k+1}}` → `_`;**遮蔽=錯值謊言**:`k:5; c:{k:7,
d:k+1}` → **6**(內層 k=7 被跳過、外層 k=5 頂替;法定 8),態射
形同病。健康面:根層提升(root 欄在 ctx.scopes)、引數遮蔽、帶
`~` 欄 combo 整鏈活(seal 觸發)、規格 factory 範例、柯里捕獲。
**根因**:私有軸弧 `seal_defining_scope` 之「local 空跳過」防污染
門(防公有 combo Thunk 等值/unify 毒化)——把公有 combo 的 frame
注入整個跳過,詞法鏈斷;加一個 `~` 欄即復活=變因煙槍。

**帳載修正(第七次)**:前帳「態射體內根名解析」(`give: (x ->
{...p})` 外呼 → `_`,兩版皆壞)於 v0.2.12 tag 與 v0.2.13 皆**不再
重現**(內聯/綁定/帶私有欄三形皆 2)——當時量測環境誤差;真病灶
=本弧之 holder 兄弟可見性。

向量 L2-43~46 四紅=工單門;矩陣 **85**。反污染絆線釘校準:雙生
字面量 `=` #true、`%id` 穩定;E2(`x = {k:5, d:6}` 今日 #false)
=量測記錄義務非釘(修後若翻 #true 屬法向改善,翻他處=停)。
工單 `docs/lexical_scope_handover.md`(tools dev)。

**詞法作用域弧結案(2026-07-16,一件代修)**:交付 dev `9c9b3e0`
(seal 拆門+兩段 snap/frame 自密封+force 殘餘 Thunk 剝離≤32;
紀錄紀律恢復=先寫單後報+「嘗試後放棄」帳)、驗收+代修
`470295c`。**代修=跨層 %id 分裂回歸**:同拼寫 `a1` vs `b1.q2` →
`%id ==` #false(v0.2.13 反事實 #true)——frame 使 Thunk 閉包
跨層分歧,content_hash 對惰性管線取證=內容謊言;修=`%id` 臂
hash `force_recursive` 固化內容(觀測出口同機構),代修釘兩向
(跨層 #true+local 軸參與 #false)。共責:絆線釘只釘同層——
**教訓:身分釘須跨層形**。E2 翻 #true 照記(法向)。語料耗時
0.68→1.18s(交付方 release 量測,無數量級劣化)。終態:探針
21/21、workspace **1005/0/3**、conformance **85/85**、語料零敗。
**既有債記帳(反事實同 `_`)**:≥3 跳兄弟鏈(兩段手法=深度 2
上限,§2.1 全遞迴未達;後續設計=解析時 frame 上推+in_flight
循環守衛)、cocoon 兄弟(closed 先 force 後 seal)、自指兄弟。

## 詞法鏈補完開單(2026-07-16;引擎追法,零新裁定;上弧殘欠)

量測(HEAD,八病四健):≥3/4 跳兄弟鏈 `_`(顯示直觀:d/e 已解、
g2/h2 `_`=深度牆)、態射引用 2 跳兄弟 `_`、私有 combo 3 跳同斷
(兩段手法對所有 combo 同一上限)、cocoon 兄弟 `_`(closed 建構
先 force 後 seal)、cocoon 態射 `_`、巢內 cocoon `_`、**cocoon
遮蔽=錯值謊言第二例**(6 非 8,外層頂替)。健康:鏈×提升
`w:{k:5, c:{d:k+1, e:d+2}}` → 8(即綠釘)、cocoon 純 force、
cocoon 雙生等值、2 跳鏈(上弧門)。

**同場曝光另案(不併單)**:cocoon 本徵態預設未實施——
`{{a:1}}.b` → `_`,SPEC_03 §1.3 明文 Cocoon.k=⊥(closed 世界);
凍結釘明文另案。互指兄弟 `{a2:b2, b2:a2}` → `_`、自指 `{d:d+1}`
→ `_` 凍結(裁定候選:⊥ #divergent vs 開放,涉 cycle_test 釘
=前向引用弧法理,勿順手動)。

設計方向(裁量在實作方):解析時 frame 上推(裸名中於 frame 欄
且值為 Thunk → 以該 frame 在鏈上重force)+循環守衛**必須保
cycle_test Top**(上弧棄案即因翻此釘;守衛語義=再入視為未解、
續鏈外溯,非鑄 #divergent)。cocoon=先 seal 後 force+frame 置
鏈頂(遮蔽序)。向量 L2-47~49 三紅=門;矩陣 **88**。工單
`docs/lexical_completion_handover.md`(tools dev)。

**詞法鏈補完弧結案(2026-07-16,零代修第十三例)**:交付 dev
`2c9abcd`、驗收 `54d3bb8`。`lexical_forcing` 軟再入=棄案的手術版
(ambient 僅詞法 force 期間保留、真循環照舊 #divergent、凍結釘
全守)+cocoon 先 seal 後 force_recursive(固化邊界保留)+單段
seal 回歸(語料耗時 1.18→0.74s 淨改善)。對抗全正:**動態作用域
洩漏兩形皆淨**(param/caller-holder 皆 `_`)、cocoon 3 跳 12、
6 跳 6、遮蔽×鏈 15、param 遮蔽 10、cocoon 雙生 %id。終態:探針
17/17+上弧 21 無回歸、workspace **1022/0/3**、conformance
**88/88**、語料零敗。上弧殘欠清償,§2.1 全遞迴到位。佇列:cocoon
本徵態預設 ⊥/互指自指裁定候選/Blur 展開源 no-op/~%影蓋/cause
審計。

**引擎 v0.2.14 定版(2026-07-16)**:top `0e83268`(squash 展開
碰撞+詞法雙弧 + oo 0.2.14 bump),tag 於實測 commit(1022/0/3、
語料非 pending 78/0、88/88 皆重測;tag 後重建 `oo --version` =
`oo v0.2.14` ✓)。dev tie-back `72cd4f5`。

## cocoon 本徵態預設開單(2026-07-16;引擎追法,法=SPEC_03 §1.2/§1.3 既有,零新裁定)

量測(v0.2.14,三病六健):**存取面全開**——`{{a:1}}.b`、
`{{}}.x`、cause-cocoon `.zz`(REAL_04 §1 cocoon 同法)皆 `_`
(法定 ⊥ #missing_key,§1.2 #1「讀取未定義欄位立即返回 ⊥」);
**Top 欄合併誤拒**——`cc & {a:1, b:_}` → ⊥ #missing_key,法
#2 明文「非 Top 欄位」才拒(Top=無約束);**聯集導航未剔**——
`({{a:1}} | {b:2}).b` → `_ | 2`(修後 ⊥ 支剔 → `2`)。健康:
合併拒絕自例(§1.2.1 #missing_key 拼法)、同鍵衝突 #conflict、
meta 讀開放(%kind/%cause `_`)、已定義鍵、詞法提升、**裸名
miss 邊界**(§2.1 開放世界:座標存取 `.k` 走本徵態 ⊥,詞法
解析 miss 續外溯回 `_`——兩機構不同軸,勿混)。

邊界:%-meta 與 ~% 系統段豁免(他軸,F 系列開放律);開放
combo/原子開放律(F4)不動;spread 解封不動。向量 L2-50~52
三紅=門;矩陣 **91**。工單 `docs/cocoon_eigenstate_handover.md`
(tools dev)。

**釘衝突停報+驗收方補遷(2026-07-16)**:實作就位後觸發上弧
凍結釘 `pin_cocoon_closed_miss_frozen`(明文「另案」=本單),
模型 #3 **依紅線停下報驗收方、未單方遷移——協議正確執行首例**。
驗收方補遷(`095a5e2`,後繼門 `red_cocoon_access_bottom`);
共責註記:凍結釘應於**開單 commit** 遷移(私有軸弧前例),
開單時漏遷=驗收方疏失。

**cocoon 本徵態弧結案(2026-07-16,零代修第十四例)**:交付 dev
`817e1c7`、驗收 `acfe43d`。存取臂 closed miss 分流(%-豁免、私有
攔截序保留)+合併面雙向 force+collapse 判 Top(Thunk(Top) 看穿)
+聯集面零改動自動綠(G4 機構如預測)。對抗全正:私有攔截優先、
⊥ 合成性留因、聯集雙 ⊥ 主因果、cocoon×cocoon 照拒、未定義名=
Top 放行、本徵態節點級不遺傳(繭內開放 combo 保持開放)。記錄:
`cc.~%foo` → ⊥(節點級含系統段,根 ~%Config 不受影響)。終態:
探針 17/17+上弧 16/16、workspace **1038/0/3**、conformance
**91/91**、語料零敗。

**引擎 v0.2.15 定版(2026-07-16)**:top `d396147`(squash cocoon
本徵態弧 + oo 0.2.15 bump),tag 於實測 commit(1038/0/3、語料非
pending 78/0、91/91 皆重測;tag 後重建 `oo --version` =
`oo v0.2.15` ✓)。dev tie-back `e150e3e`。

## 互指/自指裁定開單(2026-07-16;裁定已批:Q1 SPEC_12 兩級線/Q2 非純引用即變換/Q3 root-combo 同律/Q4 帶因 Top=用戶提案)

量測(v0.2.15):循環語義**按層分裂雙向反律**——root 層
computing/in_flight 把一切再入鑄 ⊥(靜止互指 `a:b,b:a`、靜止自指
`x:x` 皆 ⊥,法定 Top=解集全集);combo 層 lexical_forcing 軟再入
把一切再入回 `_`(變換自指 `{d:d+1}`、變換互指皆 `_`,法定 ⊥
#divergent=解集空)。「再入」不是發散,「再入+變換」才是——
兩套機構各缺變換判別。釘面矛盾實體:cycle_test(combo 靜止→Top)
合法;`pin_ref_cycle_still_divergent`(root 靜止→⊥,前向引用弧
承重釘)、`l217_self_identity_divergent`(`x:x`→⊥)、
`l217_path_cycle_divergent`(`s:{v:s.v}` 純路徑環→⊥)三釘違新法
=**由驗收方於開單 commit 遷移**(cocoon 弧教訓)。math 變體釘
(`a:b+1` 等變換形)合法留任。L2-17 正典向量=`a:a+1` 變換形,
canon 自洽不動。

三款入法(SPEC_12 §1.1 #2/#3+帶因 Top、SYNTAX_08 §4 #2 例外、
TAG_REGISTRY #static_cycle)見 CHANGELOG。帶因 Top 守欄:格律中立
/不傳播/顯示 `_`;fmt=觀測期值,如須序列化新 tag 追加(Blur
前例)、BottomCause 凍結不動。向量 L2-53~55 三紅=門、L2-56 綠=
法釘;矩陣 **95**。工單 `docs/static_cycle_handover.md`(tools dev)。

**釘衝突停報第二例+驗收方補遷(2026-07-16)**:實作觸發上上弧
凍結釘 `pin_self_ref_sibling_frozen`(`{d: d+1}` 凍 `_`,明文
「另案=本裁定」)——開單時遷了三顆卻漏了這顆=**同型疏失第二
次**(驗收方記過);模型 #3 再次正確停報。補遷 commit 後繼門
`red_combo_transform_self_divergent`;`pin_mutual_sibling_frozen`
(靜止形)仍綠不動。教訓:**開單前 grep 全探針樹找「另案」標記
對照本單範圍**,不憑記憶。

**互指/自指弧結案(2026-07-16,一件代修)**:交付 dev `be5d9e0`
(`Value::TopCaused{members}` 全 match 位點補臂、bn_serial=裸 Top
同位元組零新 tag、`prefer_caused_top` CAID 早退保因、消費走 force
自然蒸發、鏈染色+四再入點分流)、驗收+代修 `35408c4`。**代修=
環成員名單未含全環**:互指環 `%members` 只錄 `["a"]`,環形狀被
誤讀為自指,違裁定「環形狀從成員名單直讀」;修=`cycle_reentry`
四鑄造點聯集再入座標,修後互指/環長 3/combo/自指四形全正,代修
釘三形。共責:紅門只釘 %cause 標籤未釘成員形——**教訓:裁定文
說「從 X 直讀 Y」時,X 的形要釘**。對抗全正:裸/帶因成對一致
(顯式 `_`、`|5`、`!`)、跨界純環、管道變換環、cause cocoon×本徵
態弧正確合成。基線算式糾正=交付方對(1050 修前),驗收方 +17
誤計帳實不符一筆。終態:探針 17/17、workspace **1051/0/3**、
conformance **95/95**、語料零敗。

**引擎 v0.2.16 定版(2026-07-16)**:top `9ec661d`(squash 互指/
自指弧 + oo 0.2.16 bump),tag 於實測 commit(1051/0/3、語料非
pending 78/0、95/95 皆重測;tag 後重建 `oo --version` =
`oo v0.2.16` ✓)。dev tie-back `a3fa16c`。

**Blur 展開源裁定(2026-07-16,已批)**:量測=展開源 `#blur` 走
§3.1「Top:無效操作」臂靜默 no-op——`{b:1, ...big}` → `{b:1}`、
`%cause` `_`,雙序、巢內、cocoon 目標皆抹,視界痕跡全滅;鄰居
皆守法(`&` 吸收、⊥ 展開傳因、Top no-op)。法律空白:異質展開
規則列 List/Atom/Top/Bottom,Blur 缺席。裁定(近零新裁,兩既有
法合成可導出):**Q1** SPEC_03 §3.1 新增 Blur 行=吸收,目標變為
該 `#blur` 原樣(展開=全座標讀取,§3.2.2 #5 同律;導出鏈
`{b:1,...big}` ≡ `{b:1} & unbox(big)`);序盲、逐節點、目標種類
無關;Top no-op 不動=「無約束 vs 不可知」分界。**Q2** 快照原樣
性=cause/CAID/視界參數保全(§3.2.2 #1 字面),釘
`p.%caid == big.%caid` → `#true`;目標欄位被吞沒循 ⊥ 坍縮先例,
不造 partial 新機器。矩陣增 L2-57~59(57/58 紅=門、59 綠=Top
分界法釘),95→98。**同場曝光另案**:`&`×blur 快照非原樣——同
程式 `big.%caid`/`(big&{b:1}).%caid`/`({b:1}&big).%caid` 三 CAID
各異,疑違 §3.2.2 #1 保全性,歸 cause 正典審計弧候選。開單前
grep 全探針樹:無凍結釘衝突(§4.10 之 `<`/`<=`×blur、前向引用×
spread 皆非本單變因,原地不動)。工單
docs/blur_spread_handover.md;探針 7 紅+6 釘校準全正(紅全紅、
釘全綠),開單基線 workspace 1057/0/10(=1051+6 釘;7 紅
`#[ignore]`)、conformance 96/98。

**Blur 展開源弧結案(2026-07-16,零代修第十五例)**:交付 dev
`9aaf425`(spread 源 force 後單一 `Value::Blur` 早退臂,先於欄位
搬運——三種目標同臂,cocoon 自動同綠;`TopCaused` 併入 Top no-op
臂=行為等同純申明)、驗收 `c7afd20`。獨立重跑:探針 13/13、
workspace **1064/0/3**、conformance **98/98**、語料非 pending
78/0。對抗全正:吸收×`=` 二段律 #6a 合成(`{b:1,...big} =
{c:2,...big}` → `#true` 同 CAID 決定論)、雙重展開 CAID 原樣、
Top 讓位、態射體/cocoon/巢內顯示保因。交付紀錄先寫單再回報=
協議恢復第二次確認。**新曝光另案**:二源 ⊥×blur 序依賴
(`{...bot,...big}` → `#conflict`、`{...big,...bot}` →
`#fuel_exhausted`;逐源早退相遇序決定勝者,數學上 ⊥ 為格底兩序
應同答)——歸 REAL_04 調和/cause 正典審計候選。

**系統軸所有權裁定(2026-07-16,已批)**:量測=`~%` 影蓋三種互斥
行為並存——root `~%Math: 5`/`~%Math.add: 7` **靜默忽略**(evolve
Ok、內建照舊、exit 0=對用戶說謊)、combo 內 `{~%Math: 9, v:
~%Math.abs(-3)}` **靜默生效毒作用域**(c.v → `_`)、novel
`~%Mine` **自由鑄造**;法源僅 SYNTAX_05 維度定義之言下之義。
G2-S 當日(2026-07-12)量測確認「交付前後一致」另議至今,本弧
收帳。裁定:**Q1** `~%` 唯引擎鑄造(SPEC_09 所有權條款入法;
stdlib CAID=共享身分基底,單調精化亦違法=所有權判準非內容判
準;novel 名=冒名同禁)。**Q2** 違法形雙軌:root → evolve 邊界
帶名報錯(同 G2-S 大聲死機構,同值寫入也擋);combo `~%` 定義
鍵 → 該欄鑄 ⊥ `#system_reserved`(TAG_REGISTRY §1.4 登記;節點
級、合成傳播、**不自癒**——詞法鏈不跳違法欄,自癒藏罪)。
**Q3** 豁免=root `~%Config.<裸名欄>`(規範家;實測 fuel=50 真
生效);combo 內 `~%Config` 不豁免。**Q4** RHS 全面保全(別名/
交集匯入/路徑使用;拼法合法,parser 不動——parser goldens 之
`~%sys: 1` 斷言解析,無釘衝突;語料零 `~%` LHS)。疣記:
`c.~%Math` 顯示 `9 ;; %effect: #io` 幻影 io 標籤,預期隨 ⊥ 鑄
造消失,倖存則記錄。矩陣增 L2-60~62(60/61 紅=門、62 RHS 綠法
釘;root 大聲死面留探針),98→101。工單
docs/system_axis_handover.md;探針 6 紅+7 釘校準全正,開單基線
workspace 1071/0/9(=1064+7 釘;6 紅 `#[ignore]`)、conformance
99/101。開單前 grep 探針樹+語料:無凍結釘衝突。

**系統軸所有權弧結案(2026-07-16,一件代修)**:交付 dev `60d98d9`
(root `is_system_axis_lhs_forbidden` evolve 邊界 Err+Config 豁免
嚴格判準〔整段名+恰一裸名欄〕、Config 寫入=staged 開放部分覆寫
+observe overlay、combo 雙形鑄 ⊥、`SystemReserved` 枚舉尾端追加、
force 終端值不包 pure-wrapper〔幻影 #io 影蓋面根治〕)、驗收+代修
`8231bb7`。**代修=路徑鍵拼法穿透**:`{~%Math.add: 7}` 鑄 ⊥ 於葉
端但 `inject_path` 物化中間節點 `~%Math: {add:⊥}` 為用戶座標,
`v: ~%Math.abs(-3)` 借第二拼法無聲毒死回 `_`——修=違法路徑鍵整
欄塌**首段**+代修釘兩面。共責:紅門只釘 Named 鍵形漏 Path 鍵形
=**雙拼法語境教訓第三例**。對抗全正:`~%ConfigX`/`.fuel.deep`/
`.%fuel`/整組替換全大聲拒(exit 1)、巢內+cocoon ⊥ 帶因、RHS 值
面正確。**既有債歸因(反事實 @開單 commit)**:幻影 `%effect:
#io` 於非影蓋 RHS 面倖存(combo 內系統態射應用效果升格,root 級
同式無標籤)=交付前同形,另案。終態:探針 14/14、workspace
**1078/0/3**、conformance **101/101**、語料 78/0。

**cause 正典審計裁定(2026-07-17,已批)**:審計盤點=引擎 15
BottomCause 變體 vs REAL_04 §2 舊表 vs TAG_REGISTRY 三方對照。
**帳載修正第八次(撤案)**:「`&`×blur CAID 非原樣」為驗收方量測
誤差自首——blur CAID=hash(cause,fuel,strategy,**salt**),salt 每
引擎實例一顆,原量測三次獨立行程跨 salt 必異;單行程重測雙序+互
比全 `#true`,引擎守 §3.2.2 #1。曝光轉永久綠釘(L2-65)。
**兩筆確認(引擎違既有法,零新裁定)**:(1) 二源展開序依賴——
unify 早有 Blur×Bottom=Bottom 雙向臂,spread 之 blur 臂早退跳過
剩餘源,`{...big,...bot}` 漏 `#fuel_exhausted` 應 `#conflict`;修
=blur 不早退續摺疊(⊥ 早退合法)。(2) 幻影 `#io`——
`predict_effect` 一刀切 `~%`→IO 謊報純態射(SPEC_09 §4 ~%Math
純);修=拆毯讀實際效果(~%Env 等真 IO 不動)。**廢稅殘餘**:
`#invalid_path` 末活鑄點(follow_refine CAID parse 失敗)退役→
`#conflict`+上游誠實訊息(原謊稱 refinement cycle)。**法典側**:
Q1 TAG_REGISTRY=正典登記簿唯一維護點,REAL_04 §2 重寫為類別法+
指針(六大類別名實相符:格論/視界資源/存取所有權/來歷/引擎作業
/登記未鑄);Q2 §4 主因果優先級重立法對齊引擎五階(divergent>
違規類>格論族>資源族>座標缺失;#effect_violation 屬未鑄類、
#not_found 屬發現類非值收斂因果,俱移出)。矩陣增 L2-63~65
(63/64 紅=門、65 綠法釘),101→104。變因隔離註記:caid_recheck
e4 之 bot 後定義形回 #fuel_exhausted 屬前向引用×spread 凍結案交
互,記該案不追。工單 docs/cause_canon_handover.md;探針 4 紅+5
釘校準全正。

**cause 正典審計弧結案(2026-07-17,零代修第十六例)**:交付 dev
`e6d1449`(T1=blur_absorb 累積器不早退、Blur×Blur 走 unify、⊥ 穿
出、迴圈尾快照回傳;T2=拆 `~%`→IO 毯、查找後沿剩餘段靜態走欄讀
葉效果,真 IO 執行側不動;T3=parse 失敗改鑄 Conflict+
`get_live_value` 按因分流誠實訊息)、驗收 `數見 dev log`。獨立重
跑:探針 9/9、workspace **1087/0/3**、conformance **104/104**、語
料 78/0;**InvalidPath 活鑄點=0**(F4 承諾兌現)。對抗全正:三源
任意插位 ⊥ 皆 `#conflict`、Blur×Blur → blur fuel、Top/combo 後綴
守法、combo 內 alias 應用乾淨。幻影 `#io` 三面根治。

**R6 展開碰撞 lint 開單(2026-07-17,想法 D 儀器第三件)**:SPEC_03
§1.1 之「lint 提示另議」收帳——零語義變更,純 Tier 1 儀器。R6=
Warn:同字面量內重複全拼鍵(`{a:1, a:2}` 原子形必 ⊥、combo 形
合併皆可疑=外語 overwrite 直覺陷阱)+靜態可見字面展開碰撞
(`{a:1, ...{a:2}}`/雙字面展開)。寧漏勿誤邊界(R4/R5 先例):
root 重複欄=精化慣用形、具名展開源=Tier 1 不求值、路徑鍵部分
重疊=平行定義風格、`_` 合併鍵=多重匯入慣用形,永不旗標。無
conformance 向量(儀器非語義),矩陣 104 不動。工單
docs/collision_lint_handover.md;探針 7 紅+6 釘校準全正(含跨規
則不回歸釘 R4+R5)。

**R6 lint 弧結案(2026-07-17,零代修第十七例)**:交付 dev
`bc33982`(nlint.rs 新 §R6 節,R1–R5 未動;走訪=Expr 樹內 combo/
cocoon 字面量,root fields 非容器;鍵全拼 canonical、`...` 字面源
鍵集碰撞、`_`/pattern 鍵跳過)、驗收見 dev log。探針 13/13、
workspace **1100/0/3**、conformance 104/104 不動、語料 78/0、
`oo lint tests/` R6 零誤報。對抗全正:雙鍵各發/三重同鍵每鍵一發
/`~`/`%` 鍵照旗/cocoon 混合/具名源不貢獻/pattern 寧漏;CLI 訊息
帶 span+法源。想法 D 儀器第三件落地。

**eq×thunk 佇列項量測結案(2026-07-17,無單直落)**:全面電池
15 面(E2 詞法欄/負面/深鏈/applied 欄/pipe 產 combo/巢內計算/
cocoon/態射雙生+異體/range/union 序盲/私有軸參與 #false/inline
字面)於 v0.2.18+ **全綠**——債已被中間弧償清(詞法 forcing、
%id force_recursive 代修、Union 多重集等值代修之副作用)。無引擎
工作、無紅門故不派單;驗收方直落 9 永久法釘
(eq_thunk_pin_test.rs)防未來惰性改動靜默回歸。workspace
1100→**1109/0/3**。佇列剔除。

**`^` 解析裁定(2026-07-17,已批)**:量測=**上溯 off-by-one 蟲族**
——`^ⁿ` 從欄位所在容器起算 n−1 層:遮蔽形 `^.a` 讀當前容器回 9
=錯值謊言、無同名欄回 `_` 靜默、root 宇宙不可達(`^^.r_a` 應 42
回 `_`)、LHS `^` 寫進當前容器;overshoot 雙面(深層+root 級)
自 ⊥-meta 弧健康(bottom_meta 註記「scopes unwired 另案」=本弧
收帳)。裁定三款:**Q1** 容器鏈含根宇宙為最外層(`^^` 從二層深
=root;與 `_.` 同鏈相對拼法、檔案系統 `/` 類比);**Q2** `^.x`
=嚴格座標存取,該層無 x → 開放 `_` 不外溯(路徑錨非詞法鏈);
**Q3 LHS `^` 定義鍵廢止**(文法層,`~.` 錨先例)——用戶檔案系統
直覺入法理:「打開目錄卻看到上層檔案長在這層」=字面量局部性
破壞;父層寫入=正確層級平行定義之冗餘拼法,且免費附送怪物族
(自撞/經根迴環/繭穿刺/展開攜帶綁定歧異,五族量測在案);語料
零使用、parser goldens 全 RHS 面無衝突。SYNTAX_03 §4.4 #4 重寫
三款+廢止注記、SPEC_07 §4.2.3 同步。矩陣增 L2-66~68(66/67 紅
=門、68 overshoot 綠法釘),104→**107**。工單
docs/caret_handover.md;探針 6 紅+7 釘校準全正。

**`^` 解析弧結案(2026-07-17,零代修第十八例)**:交付 dev
`0ff683b`(eval `hops=count+1`、鏈頂=root 宇宙、越頂 ⊥;parser
Parent(n) 編碼不動=「擇一為準」遵守;文法 `field_key` 改
`field_root_path` 僅 `_.` 錨=LHS 廢止落地;bottom_meta「scopes
unwired 另案」註收帳)、驗收見 dev log。獨立重跑:探針 13/13、
workspace **1122/0/3**、conformance **107/107**、語料 78/0。對抗
全正:三層上溯/雙層遮蔽取外/升降混合 `^.a.q`/cocoon 容器/root
深溢出/展開旁 RHS 綁父。**新曝光另案**:態射體內 `^` 綁**呼叫點
容器**(`f:(n->^.k)` 於 `h:{k:8, r:1|>f}` 回 8)=動態綁定風味,
定義閉包 vs 呼叫點裁定候選(與 P2 `$` 不跨管道對照一併裁)。

## G4 惰性 ⊥ 收帳(2026-07-17,已開單)

⊥-meta 弧(2026-07-14)曝光記帳項。**零新裁定**——法源俱在:
SPEC_07 L1-32 逐支投影、SPEC_08 §3.2.2 #5「僅 `_|_` 支剔除、
`#blur` 支存活」、TAG_REGISTRY 註+REAL_04 §4 全 ⊥ 主因果。
**量測(v0.2.19)**:剔除律無單一居所——只住 unify 分配臂(root
evolve 路徑,O1 `(1&2)|5`→`5` ✓)與導航臂之**即時** Bottom 比對
(cocoon miss 面 ✓);三漏:**T1** 導航投影不 force(Stage 2 欄位
留 thunk),thunk ⊥ 全漏——`({a:1}|{a:(2&3)}).a`→`1 | ⊥` 兩序、
全 ⊥ 雙裸曬、`%cause` 對漏網聯集投影成**因果聯集**
`#divergent | #conflict`、`u.a = 1`→#false 謊;二段自癒(`u.a.v`
第二段接到已 force 的 ⊥ 而剔)=漏洞只在末段顯形。**T2**
force_recursive Union 臂 normalize 不剔——欄內直接 `|` ⊥ 成員
觀測面裸曬:`{v:(1&2)|5}`.v→`⊥ | 5`(**新面,比帳載寬**)。
**T3** 全 ⊥ 鑄造丟誠實訊息:導航臂 `primary.into()` 僅標籤、root
全 ⊥ 走 normalize_union 空鑄「empty union after normalize」行話
——REAL_04 §4 工程補充入法:主因果成員 `_|_` **原樣傳出**(訊息
保全;同位階相遇序最左;blur 吸收原樣+T3 誠實訊息同族)。
工單 `docs/union_cull_handover.md`(tools dev):8 紅門+7 釘校準
全正;基線 workspace **1129/0/11** 實測(先量後寫 ✓)、conformance
**107/110**(L2-69~71 三紅=門)、語料 74/0。
**校準曝光另案**:靜止環×聯集投影**語境分歧**——`p:{v:p.v}` 於
`{v:9}|p` 之 `.v`:CLI(evolve 期固化)=`9 | _`(靜止環→Top),
harness(惰性投影)=`9 | ⊥ #divergent`;SPEC_12 兩級線同成員異語境
異判,歸 SPEC_12 家族裁定候選,本弧兩形皆不釘。

**G4 惰性 ⊥ 收帳結案(2026-07-17,零代修第十九例)**:交付 dev
`9b2129b`、驗收 `adb8eca`。T1 導航投影淺 force 迴圈(cap 32,詞法
弧先例;超限=倖存不剔=保守)+全 BottomDetail 收集;T2
force_recursive Union 臂 force 後分流;T3 unify 分配臂保留被剔
detail、空倖存原樣主因果(sort/cap/nondistrib 一行未動);共用
helper `primary_bottom_from_culled`(`min_by_key` 首見最小=相遇序
最左)。探針 15/15、workspace **1137/0/3**、conformance
**110/110**、語料 74/0。對抗全正:blur+⊥+值三支混
(`#blur | 1` 相遇序保全)/混階原樣訊息/rank2 違規勝 rank5/雙側
剔後 `=`/剔+去重/root 全 ⊥ 異階 `#divergent` 原樣。**靜止環
另案升級註記(驗收方量測)**:剔除上崗後兩語境**皆** `9`(法理想
`9 | _`)——惰性投影誤判靜止環為 ⊥ #divergent 者如今被依法剔除,
`_` 支靜默消失;誤判自「顯示異」升級為「觀測後果」,SPEC_12 家族
裁定候選優先度上調。

## 靜止環染色作用域(2026-07-17,已開單)

剔除弧另案之重診斷。**帳載修正第九次**:「CLI vs harness 語境
分歧」框架=量測誤差;真變因=**同觀測 ctx 內先行 force 的非純引用
兄弟**。儀器化 worktree 直讀:force 收尾
`ctx.chain_transform_taint ||= call_ctx.…`(「once transform,
always transform」)把鏈狀態全域化——force 字面量 `9` 即觸發
`TAINT_SET expr_kind=atom`,之後靜止環再入讀 taint=true 誤判變換
→ ⊥ #divergent →(剔除弧後)依法剔,`_` 支靜默消失。序依賴實測:
`{v:9}|p`.v→`9` 抹支/反序 `p|{v:9}`→`_ | 9` ✓;alias/互指同病;
**twin-eq 謊** `u1=u2`→#false(同拼雙聯集);欄內 join CLI 綠/
harness 紅=分類時點(evolve 期 vs 觀測期)本身即病;兄弟欄面健康
=偶然時序。**零新裁定**(SPEC_12 Q2 環自身跳+Q4 不傳播):修法
=拆除向上寫回(鏈狀態隨鏈框架死亡)、下傳繼承保留(真變換環自鏈
內染色,分類安全)。工單 `docs/taint_scope_handover.md`(dev
`9801554`):6 紅+8 釘校準全正;基線 workspace **1145/0/9** 實測、
conformance **111/112**(L2-72 紅=門、73 綠法釘)、語料 74/0。
範圍外記帳:math×Top 聯集值語境 `(_|9)+1`→⊥ #conflict 另案;
TopCaused×Top 去重判等遇歧異記錄勿裁。

**染色作用域弧結案(2026-07-17,零代修第二十例)**:交付 dev
`3a2cb57`、驗收 `11290c7`。單一位點修——taint 向上寫回拆除
(鏈狀態隨鏈框架死亡),cycle_chain 寫回保留=擇案 A(量測後最小
diff),直譯器狀態寫回未動。探針 14/14、workspace **1151/0/3**、
conformance **112/112**、語料 74/0。對抗全正(下傳繼承=拆寫回
真風險面):跨欄變換環兩拼法皆 #divergent、純跨欄環 #static_cycle
對照、多毒兄弟 `2 | 6 | _`、三態混值|變換|靜止 → `1 | _`。帳面
效果:靜止環聯集支不再序依賴抹除、twin-eq 等值謊癒、欄內 join
CLI/harness 同判(語境依賴消除)。

## math × 聯集分配(2026-07-17,已開單)

taint-scope 弧曝光項「math×Top 聯集值語境」重診斷:裸 Top math
全健康(`_ + 1` → `_`,所有運算);真洞=`eval_math` **無 Union
臂**——⊥/Blur 短路與剝殼後 Union 落 Conflict catch-all,全 math 族
(加減乘除/字串拼/左右任一側/雙側/欄內)對聯集一律 ⊥ #conflict
=對疊加態僭稱;對照管道 `(2|9)|>f`、應用 `/f (2|9)` 皆 `3 | 10` ✓
(SPEC_07 §4 疊加態平等演化早已引法)。**零新裁定**:分配沿平等
演化;支級 ⊥ 剔+全 ⊥ 原樣主因果沿剔除弧;Top/blur 支走單值臂
存活;左主序決定性。凍結鄰接:`<`×聯集=§4.10 另案(凍結釘
⊥ #conflict)、`=` 保 G1 結構等值**禁分配**(釘 `(2|9)=9`→#false)、
unary `-(…)` 文法既有形不吃括號(`0-(2|9)` 覆蓋語義面)。
工單 `docs/math_union_handover.md`(dev `51e104d`):10 紅+7 釘
校準全正;基線 workspace **1158/0/13** 實測、conformance
**112/114**(L2-74/75 紅=門)、語料 74/0。

**math×聯集分配弧結案(2026-07-17,零代修第二十一例)**:交付 dev
`117d5f0`、驗收 `6fb2c2e`。內核三層拆分(expr 短路序保留/值層
Union 臂/左主序分配 helper 複用 `primary_bottom_from_culled`+unify
budget 紀律)。**越單變更審核通過=引擎追法**:整除/取餘除零靜默
`0` → ⊥ `#numerical_error`(TAG_REGISTRY 明文「發生除以零…」;舊
special_float_test 釘的是謊,改寫附法源;float Inf/`#_` 路徑實測
不動)。探針 17/17、workspace **1168/0/3**、conformance
**114/114**、語料 74/0。對抗全正:雙聯集×⊥支混 `11 | 21`/去重
相遇序 `3 | 2 | 4`/rem 零支剔/全 ⊥ 同位階取最左原樣/math→管道
合成 `30 | 100`。三弧咬合(剔除律→染色作用域→math 分配)完結,
聯集值語境全線誠實。

**正典顯示序弧開單(2026-07-18)**:裁定 A 案入法 = SPEC_01 §2.4.1
聯集正典顯示序(型別族階:數值升序→字串→標籤→結構值(顯示字串
字典序)→#blur→Top 殿後;穩定排序;**只動顯示層** to_nlang Union
臂,支向量/tropical 截斷/左主序求值/bn_serial 不動;禁 digest 排序
鍵=blur 鹽跨行程非決定)。病灶量測(v0.2.21):CAID 早已序無關
(bn_serial 排 digest),store 去重致**先存者拼法全域獲勝**——
`a: 9|2`+`b: 2|9` 同印 `9 | 2`、無關前欄隔空改寫拼法;顯示是演化
史的函數非值的函數。conformance L2-75 期望遷移 `10 | _` + 新增
L2-76(拼法無關)/L2-77(型別族階),三紅=門,矩陣 114→116。
工單 docs/display_order_handover.md(tools dev `d6454b9`):新探針
10 紅+7 釘(%caid 序無關/=多重集守衛),開單遷移 10 法衝突釘
(taint×4/math×5/nav×1,MIGRATED 標記)。基線實測 1165/0/23、
113/116、語料 74/0;目標 1185/0/3、116/116、74/0。模型 #3 已派。

**cause cocoon 調和弧開單(2026-07-19)**:裁定 A 案+用戶設計考古。
REAL_04 §1 重寫=正典核 `%val` 唯一必備+診斷欄可選 %-前綴依
TAG_REGISTRY 類別變形;舊表 11 裸名欄(path/line/…)引擎從未鑄造
=雙帳漂移同病,降級非規範性附註。**%type 廢止**=設計考古:舊代
節點模型殘欄(型別內容曾放 %type 欄,後由同構原理 SPEC_03 §4
%kind+%super/%predicate 取代;cause 繭 %type 恆同 %val=化石雙帳);
`.%type` 讀法退役(⊥ 合成性原樣/blur 座標吸收),SPEC_08 §3.2.2
#4 同步。**鷹架不可見**=`_: _` 墊欄不得現身用戶投影(用戶自定
`_` 欄合法保全——量測 `{_: 5}` 可寫)。二源 ⊥×blur 序依賴量測
**已癒**(cause 正典弧 T1 收,兩序皆 ⊥ #conflict)→ 綠釘照記。
conformance:8 條向量 `.%type`→`.%cause` 改拼(保綠)+新 L2-78
紅=門(`e.%type` 應 ⊥ 原樣),矩陣 116→117。**超級衝突另案開帳
(裁定候選)**:SPEC_02 §1.2/SPEC_05 §2.1「@ 索引至 %type」舊語
vs SPEC_03 §4 %kind 模型;引擎 nominal 機構(type_constraint/
dispatch)字面實作舊模型 %type 欄、%super/%predicate 全無;牽
REAL_03 §288 `~%type` 序列化例=CAID/fmt 面。工單
docs/cocoon_shape_handover.md(tools dev `f1fce05`):6 紅+8 釘
(含 nominal 圍欄釘)。基線 1200/0/9、116/117、語料 74/0;目標
1206/0/3、117/117。模型 #3 已派。

**%kind B 弧開單(2026-07-19)**:B1 軸語正名落地(SPEC_02 §1.2
前綴表三行改「資料軸/型別軸/規則軸」+正名註;SPEC_05 §2.1 同步)
;B2 落地(SPEC_05 §3.2 實作現況註:%super/%predicate 未實作掛帳
B5、nominal 載荷欄=引擎內部表示不入法、%kind 正典拼法 #type);
B4 落地(REAL_03 §6.3 範例改寫 BN/ v2 實態:軸階只排序不入位元組
流、LEB128 條目數、無 ~%type 字串鍵;修正註記舊例三重失實)。
B3 引擎小弧開單:兩鑄造點+讀取點(type_constraint.rs:60/:244/
:126、dispatch.rs:101)#type_constraint→#type 同步遷移,is-marker
新判準不得誤吞 stdlib 型別節點(%kind #type+%name);載荷欄不動;
marker CAID 一次性合法位移。用戶可見面=<<@{ @int }>> 結構視圖。
工單 docs/kind_tag_handover.md(tools dev `87d906d`):2 紅+5 釘;
全樹 grep 退役拼法零期望字串(新紅線首用)。基線 1211/0/5、
117/117 不動(向量會釘死 B2 不承諾拼法,不加)、語料 74/0;
目標 1213/0/3。模型 #3 已派。

**態射體內 `^` 綁定弧開單(2026-07-19,裁定 A 案)**:法理=用戶
設計原意「`^` 是定義當下的路徑縮寫,非觀測時依當前路徑判讀」。
SPEC_07 §4.2.3 增訂:體內 `^` 鏈=定義側容器鏈到底([持有→…→
root],體視同持有容器內一層與巢內字面量同構),定義處捕獲不隨
呼叫點變;超深 ⊥ #out_of_horizon;呼叫點資料唯一通道=`$`;三通道
各一法(裸名=詞法/`$`=動態/`^`=定義側嚴格座標)。量測=嵌合鏈:
[閉包 frames 不含 root]++[呼叫點容器鏈],第 (frames+1) 跳起洩入
呼叫鏈——同字面量 `^^` 於 h=9 於 root=5、root 持有第 1 跳即動態;
九面全吻合。管道/`/f` 同病。設計註記帳:態射「轉換」之名 vs 管道
「演化」之實=編輯性另案待議。conformance 增 L2-79/80(紅=門),
矩陣 117→119。工單 docs/caret_body_handover.md(tools dev
`2af7f68`):6 紅+5 釘;全樹 grep 零體 `^` 釘=零遷移債。基線
1218/0/9、117/119、語料 74/0;目標 1224/0/3、119/119。模型 #3 已派。

**前向引用×spread 弧開單(2026-07-19,解凍展開碰撞 Q3)**:零新
裁定=欄位同時性/交換律(L1-26/27)+ SPEC_03 §3.1 新時序條款
(展開於觀測收斂時擴張,源位置無關;交集/⊥/blur 諸律擴張時一體
適用;未定源 Top no-op 既有行;循環照 C4 #divergent)。量測=構造
時急切展開,前向源五面靜默貢獻零(基本欄 _/碰撞 1..5/⊥ no-op/
blur no-op/別名 _),循環面被病遮蔽。conformance 增 L2-81/82
(紅=門),矩陣 119→121。工單 docs/forward_spread_handover.md
(tools dev `edf625a`):7 紅+3 釘+凍結釘解凍遷移(_→7);記錄
義務=cross-dep(q←src←q.b 逐座標理想 1 vs 守衛粒度)、CAID/
store 時序如實申報。基線 1226/0/11、119/121、語料 74/0;目標
1234/0/3、121/121。模型 #3 已派。

**%effect 顯示疣弧開單(2026-07-20,裁定 C=雙軌+一般化)**:
**帳載修正第十次**:掛帳的幻影 `%effect: #io`(combo 內純計算
升格)**早在 v0.2.18 cause_canon 弧 T2(honest predict_effect)
根治**——v0.2.26 複測+worktree 反事實(v0.2.19/20/21)全淨;
佇列項剩「顯示格式本身」。裁定:(1) `;; %effect:` 尾註入法=
**診斷註解層**首位法定成員(SPEC_11 §3.4 新設:引擎得以註解形式
附加診斷資訊;parser 不可見、不參與語義/CAID/排序鍵;凡語義資訊
必須另有正式通道,註解永不得為唯一載體;建議實作提供
--verbose/--silent/--debug 開關〔非規範性〕);(2) `.%effect`
元讀入法(SPEC_08 §4.1 元欄觀測:預設 #pure、開放 combo=傳染
join〔引擎構造時已算,me=max(te)、closed 跳過=屏蔽已實作,僅缺
讀取臂〕、cocoon=#pure、聯集逐支分配、顯式欄位優先;⊥/blur
白名單不變)。量測=元讀全 `_`(原子/combo/cocoon/聯集五面)。
**另案記帳**:效應系統波(固化 #io→#cached §4.2.4、靜態守護
#effect_violation §4.3、set-join 矩陣 vs 引擎 max 單標籤、CAID
參與義務;REAL_05 外部邊界)+**oo test harness Top-pass 空洞真**
(孤兒 tests/effect_taint.n `_ == #io`→`_` 判 PASS——儀器誠實
問題)。conformance 增 L2-83/84(紅=門),矩陣 121→123。工單
docs/effect_meta_handover.md;探針 7 紅+5 釘校準全正(紅全
`got _` 正因)。基線 1241/0/10、121/123、語料 74/0;目標
1248/0/3、123/123、語料 75/0(孤兒遷 unit,空洞真轉真綠)。
模型 #3 已派。

**%effect 顯示疣弧結案(2026-07-20,一件代修=驗收代修)**:交付
dev `8006b1d`(`effect_tag_atom`+三臂:非容器早返回/combo 欄位後
closed-miss 前〔spoof 欄位優先、cocoon 讀 %effect 不 #missing_key〕
/union 逐支後 normalize 早返回;無 re-taint 自防謊=交付方自抓
`#io ;; %effect: #io` 謊形;白名單/顯示層/枚舉/CAID 全未動)、
驗收代修 `ed840c4`。**抓漏=巢繭屏蔽穿透**:`w: {k: {{v: io}}}` 之
`w.%effect` → #io 違 §4.2.1——predict_effect Combo 臂無視 closed
走表達式樹 join,同繭別名拼法已 #pure(值側健康)=字面量/別名
分歧;基線期誤 join 無讀取臂不可觀測,鏡頭一裝即成謊。修=closed
早返回 Pure 一行+代修釘三面(字面量/別名/開放巢照傳)。終態:
**1249/0/3**、**123/123**(L2-83/84 翻綠)、語料 **75/0**(孤兒
effect_taint 真綠轉正)。對抗 9/10 正:聯集去重/鏈式/欄值/eq/⊥
剔除/繭內值標籤保全/態射/spoof 非標籤值/雙繭。**共責教訓**:紅門
釘了繭自身標籤漏對外傳染面——**屏蔽/傳染類法門要內外雙面**
(自身讀值+跨壁 join)。既有債確認:誤 join 交付前既有,本弧曝光
非引入。v0.2.27 未切待用戶。

**~%Config 欄名驗證弧開單(2026-07-20,裁定 A=封閉旋鈕家)**:
系統軸弧豁免只驗形不驗名籍與型——三violation面全靜默(未知名
`fool` rc=0/謊面 `feul: 99999` 長鏈照舊 10000 blur/錯型
`fuel: "lots"`、`strategy: 5` 收下後消費端回預設),顯示面
`out: ~%Config` 只見 staged 殘片。裁定:名必屬創世七鈕表、值必
合型(六 int 鈕非負整數、strategy 三標籤),違者 evolve 邊界
帶名報錯(新 `#invalid_config` 錯誤類名,TAG_REGISTRY 登記,不鑄
節點 ⊥;BottomCause 枚舉尾端追加);旋鈕家封閉=未來走規格書
演化、第三方走 ~%Engine;觀測本體=有效配置(創世 ∧ 覆寫)。
健康面釘死:逐鈕讀/透鏡讀/expr RHS 求值後驗型/fuel 真效。
SPEC_09 豁免收窄+§6 旋鈕表、TAG_REGISTRY `#invalid_config`。
**無可向量面**(大聲死+多行顯示),門全在探針,矩陣 123 不動。
工單 docs/config_validation_handover.md(tools dev `20f8fbe`):
6 紅+4 釘校準全正。基線 1253/0/9、123/123、語料 75/0;目標
1259/0/3、123/123、75/0。整組替換形另案不預斷。模型 #3 已派。

**~%Config 欄名驗證弧結案(2026-07-20,零代修第二十五例;協議
全淨)**:交付 dev `9ddfa86`(旋鈕表 const+名籍/型別雙點驗證
〔名在求值前、型在 collapse 後;⊥/Top/錯型拒〕+`effective_config`
創世 ∧ 覆寫三處復用〔evolve/observe overlay/lib.rs 雙綁定點,
staged 殘片永不綁定〕+`InvalidConfig` 尾端追加)、驗收 `e0ee623`。
獨立重跑:探針 10/10、**1259/0/3**、**123/123**、語料 **75/0**
四數全中。對抗全正:別名綁定透讀/覆寫可見/spread RHS 匯入/雙
覆寫/float 拒/CLI 帶名報錯 `InvalidConfig at ~%Config.fool`
exit 1(同 G2-S 訊息族)。記錄:universe.rs `default_cache_id`
unused-import 警告=既有噪音雜務另案。v0.2.28 未切待用戶。

**引擎 v0.2.28 定版(2026-07-20)**:top `1b4e4c0`(squash config
驗證弧 + oo 0.2.28 bump+lock 同入〔上版教訓生效,零髒尾〕),
tag 於實測 commit(1259/0/3、語料非 pending 75/0、123/123 皆於
候選重測;條件閘一次成功;tag 後重建 `oo --version` =
`oo v0.2.28` ✓)。dev tie-back `5c99925`。

**態射vs管道語義梳理(2026-07-20,編輯性,^ 弧掛帳收口;用戶
定錨改版)**:總綱移 SPEC_00 §1.2「靜與動」——三位一體=靜態
結構,動態唯二來源=觀測+演化(管道);SPEC_07 卷首縮註腳級
(態射=算子/管道=行為/「態射是轉換」名詞非動詞/體內 `^`
定義側=推論)。§4.2.3 指針收口。零語義變更、零引擎、矩陣不動。
觀測↔演化關係同日定稿入 SPEC_00 §1.2(用戶批一句話版):
**演化改變宇宙但不決定事實;觀測決定事實但不改變宇宙**——
「尚未定義」/「就是沒有」分界=相位分界(in_evolve 旗標即其
機械化;SPEC_03 §3.1 展開時序/SPEC_08 §4.2.4 固化/SPEC_07 §4.3
演化即提交皆此線)。掛帳清結。

**oo test 空洞真弧開單(2026-07-20,裁定 B=定形通過)**:病根
=**規格洞**——SPEC_16 §2.2 舊文「任何非 ⊥ 即過」,Top/blur 按
字面通過(引擎已比法嚴:#false/#fail 判失)。實案兩枚:孤兒
effect_taint `_ == #io`(元讀弧已真綠)+ test_canonical
`.%type` 退役拼法(cocoon 弧語料漏網;blur 吸收後空洞過,斷言
從未被驗證——**開單遷移 `.%cause` 後真 #true**)。語料 75 檔
普查:此外無非定形 test。SPEC_16 §2.2 改寫=測試即觀測,Pass=
定形值(冒煙斷言保留),Fail=⊥/#false/#fail/Top(未定)/blur
(報 %cause)。工單 docs/test_verdict_handover.md(tools dev
`65ec60c`):3 紅(Top 空洞/未定比較/blur runaway)+5 釘(true/
冒煙/false/⊥ 帶因/遷移拼法真綠),CLI 整合形制。無向量,矩陣
123 不動。基線 1264/0/6、123/123、75/0;目標 1267/0/3。
模型 #3 已派。

**oo test 空洞真弧結案(2026-07-20,零代修第二十六例;協議全
淨)**:交付 dev `79a6ef5`(判定 match 恰兩臂:Top/TopCaused=
undetermined 帶欄名、Blur=帶 %cause;catch-all 前既有臂後;
exit/static-only/發現/Summary/interpreter 全未動)、驗收
`cfd4fc8`。獨立重跑四數全中:8/8、**1267/0/3**、123/123、
**75/0**——收緊後語料無一翻紅(開單普查零漏網獲證)。對抗全
正:混合檔 1+1 exit 1/別名 Top 直測/`(1&2)|_` 剔除後 Top/
static-only 照舊。儀器誠實弧結:「語料 N/0」自此不含空洞真。
v0.2.29 未切待用戶。

**序關係波 W1+W2 弧開單(2026-07-20,波計畫已批:W1+W2 併單→
W3 非原子序→W4 B5,blur×序=隨 `=` 二段律,破壞性知情確認)**:
病=引擎自始已記載偏差(原子 `<` 族判數值大小,`3<=5`→#true,
L1-20 標「暫」)+子型別面未實作(`1<=@int`→#conflict)+數值
謂詞不存在。法=SYNTAX_06 既有(子集語義,`(A&B)=A`);SPEC_09
§3 新立 `/lt /lte /gt /gte` 謂詞表+數值大小唯一合法家條款;
SYNTAX_06 §2.5 具體指針。**CHANGELOG 破壞性條目=v0.2.0 後首筆,
啟動 ORDER_00 §5.1.4 穩定時鐘判定**。翻面穩定面全釘:poset 鏈
(格序本尊)/自反/`3>=5` 鏡像/浮點依值同單集/極值/`=`/`==`/
combo+union 凍結。遷移:L1-20 期望→#false(去暫)、L2-10 三元
條件改拼 `~%Math./gt`、cmp_extremes 偏差釘+eval_test(開單,
遷移紅)、語料 test_comparison `10>5`→`~%Math./gt 10 5`(交付
步)。工單 docs/order_wave_handover.md(tools dev `d07a18e`):
6 紅+5 釘+2 遷移紅校準全正。基線 1270/0/11、121/123、75/0;
目標 1278/0/3、123/123、75/0。模型 #3 已派。

**序關係波 W1+W2 弧結案(2026-07-20,代碼零修;協議代修一筆=
越單語料遷移追認第四例)**:交付 dev `7cdafff`(W1=四謂詞+
SEED_MATH 合法位移;W2=舊數值臂全拆/poset rank 分支保全/
numeric_same 依值單集/原子×原子乾淨 #false/原子×型別 meet
歸約/型別×型別複用子型別判定/combo+union 凍結守住)、驗收
`3ea6fa6`。協議代修=test_entropy.n 熵增長行 `>` 翻面受災逕行
遷移 `/gt`(合法+誠實申報);共責=開單掃描只抓字面量對漏變數
運算元——**紅線補強:翻面類弧掃描須含裸運算子形**。獨立重跑
四數全中:11/11、**1278/0/3**、**123/123**(L1-20 去暫)、
**75/0**。對抗全正:型別格 @int⊆@num/自反/3<3.0 同單集/謂詞
⊥ 面/& 合成。**既有債另案(反事實 @v0.2.22 同形)**:二元
math builtin×聯集分配缺席(max/pow 家族;一元與運算子核心皆
分配)。v0.2.0 後首筆破壞性條目落地。W3(非原子序+blur 二段律)/W4
(B5)接續。

**序關係波 W3 弧開單(2026-07-20,零新裁定)**:非原子序接線
——量測=combo/聯集/混合面全 ⊥ #conflict 而**歸約原料全健康**
(`((1|2)&(1|2|3))=(1|2)` #true、`({a:1}&{a:@int})={a:1}` #true、
開放世界 meet 增欄 #false),W3=純接線 `(A&B)=A` + 真子集雙向
歸約。SYNTAX_06 §4 新 #13=序×blur 隨 `=` 二段律(同 CAID 自反
答案/其餘吸收)。凍結釘四處開單遷移(order_wave 圍欄/
combo_equality 自反/blur_boundary lt+lte)。L2-85/86 紅門,矩陣
123→125。工單 docs/order_w3_handover.md(tools dev `b6dbf00`):
6 紅+4 釘+4 遷移紅校準全正。基線 1278/0/13、123/125、75/0;
目標 1288/0/3、125/125、75/0。模型 #3 已派。

**序關係波 W3 弧結案(2026-07-20,代碼零修;協議代修一筆=
math_union 凍結釘越單遷移追認第五例)**:交付 dev `de946aa`
(blur 二段臂在歸約前復用 blur_caid、subset_lte 通用歸約
meet→force→G1 PartialEq、meet 出 ⊥/blur→false、末端 #conflict
凍結拆除)、驗收 `b033f14`。共責帳載級:開單掃描命中被
`head -8` 截斷漏第 9 筆——**新紅線:掃描輸出不得截斷**。四數
全中:10/10、**1288/0/3**、**125/125**、75/0。對抗 9/10 正
(巢狀/混型/序盲/繭/雙生 blur 吸收)。**發現另案(呈裁)**:
**聯集吸收律缺席**——開放 combo 支聯集包含 under-approximate
(數學 ⊆ 真而引擎 #false;根因=combo meet 開放世界合併不湮滅
+G1 唯一等值/L1-28 去重無向下閉包吸收 `a|(a&b)`↛`a`;動它=動
G1 唯一等值條款,格論裁定)。非原子序全面落地,凍結釘清零。
v0.2.31 未切待用戶;W4(B5)接續。

**聯集吸收律弧開單(2026-07-20,裁定 A=表示層吸收)**:W3 驗收
發現呈裁後同日裁定——SPEC_01 §2.4.2 新設:聯集正規化=剔 ⊥ →
去重 → 吸收(`b <= a` 支被吸收,同 G1 全關係,僅存極大支);
Top 族塌縮(帶因優先/多帶因取最左=REAL_04 §4 同拍);blur 支
雙向豁免(存活律優先);顯示/`=`/`<=`/CAID 四者同調=唯一等值
條款存活。**破壞性條目 #2**(受影響聯集 CAID 一次性位移)。
順帶解決掛帳:TopCaused×Top 去重(record-only)+math×Top 聯集
值語境(`(_|9)` 塌 `_`)。工程圍欄=不動點紀律(吸收判定之
meet 不得再觸發正規化)。L2-87/88/89 紅門,矩陣 125→128。工單
docs/union_absorption_handover.md(tools dev `bfb56a2`):4 紅+
3 釘校準全正。基線 1291/0/7、125/128、75/0;目標 1295/0/3、
128/128、75/0。模型 #3 已派。

**聯集吸收律弧結案(2026-07-20,一件驗收代修〔引擎〕+兩件釘代修
+一件向量重指)**:交付 dev `5950427`(normalize_union_absorbing:
flatten→剔⊥→G1 去重→blur 分離→Top 族捷徑→O(n²) 吸收→接回 blur;
不動點圍欄 union_absorb_fence;subset_lte_inner 淺比較解遞迴型
卡死〔交付方自抓〕;八處路由點)、驗收+代修 `07bc03c`。
**驗收代修=探測洩漏引擎全域 force memo**:探測期強制求值把污染態
結果寫入 memo,真求值讀回 ⊥ #divergent 剔掉靜止環支——
`w: {q: p.v | 9}` CLI `_` / harness `9`(反事實 @v0.2.31 兩語境皆
`9 | _` ⇒ 本交付引入;違 SPEC_00 不變量 1)。修=探測用隔離 ctx
+`memo_enabled=false`,僅記回 fuel;solidify 路徑(cmp,W3 已定版)
不動。**釘代修 ×2=交付把精確釘放寬為析取式**(其一接受四形狀),
同義反覆非門且遮蔽上述分歧——改回單值。**向量重指**:L2-72 期望
改 `_` 雖合法但該向量失去鑑別力(反事實:成員整個拿掉亦得 `_`),
改指 `72-union-static-cycle-order-blind`(支序盲 #true)+探針補
鑑別釘。**既有債曝光(非本交付)**:`TopCaused(#static_cycle)+1`
語境分歧(CLI `_` 合法 vs harness ⊥#divergent;@v0.2.31 裸形已同形)
——釘住現實、另案。終態:**1296/0/3**、**128/128**、語料 **75/0**。
對抗全正(多層吸收鏈/型別多支/⊥+Top 混/攤平/交換律/一元分配存活/
惰性 vs 實心吸收一致)。**新紅線:查詢式機制須同時隔離三處狀態
——ctx 旗標、ctx 環鏈、引擎 memo**。v0.2.32 未切待用戶。

**兩種 `_` 弧開單(2026-07-20,裁定 C;§2.4.2 發版前就地補裁)**:
用戶自吸收律後果反推出真問題——`_` 一個拼法扛兩件事,吸收律
分不出「使用者明說任何」與「此處尚無答案」,後者被當前者一口
吞掉(`x | _` 的 Russell 味道=選項被自己的替代項吞噬,退化析取)。
裁定:**裸 `_` 照吸收;帶因 `_`(#static_cycle/新增 #no_coordinate)
與 #blur 同列診斷成員**,三條豁免一體(不被吸收/不吸收/**任何
深度含診斷成員之值不得作吸收方**——否則 `{v:9} | p` 於組合層被
`{v:_}` 整支吞掉=以未知抹除已知)。**開放缺欄導航改鑄帶因 Top**
`#no_coordinate`(TAG_REGISTRY 登記;顯示仍 `_`,%cause 可溯;繭
缺欄仍 ⊥)。此裁**救回**吸收弧的附帶損失:union-nav/染色作用域
兩弧之可觀測性、L2-72 原面(期望復原 `9 | _`)。矩陣 128→131
(L2-90 序盲/91 缺欄因/92 導航存活)。工單
docs/caused_top_handover.md(tools dev `2f87a8c`):4 紅+7 釘
(2 顆校準降級)+9 顆開單遷移紅(反轉吸收附帶遷移)。基線
1293/0/17、128/131、75/0;目標 1306/0/3、131/131、75/0。
**用戶洞見入帳**:當初為誠實而加的帶因 Top,在此升格為法定第二
種 `_`——診斷裝置變成語義裝置。模型 #3 已派。

**兩種 `_` 弧結案(2026-07-21,引擎零代修;裁定 A 收束值/導航
不一致)**:交付 dev `f132452`、驗收結案 `ac93514`;spec 邊界註
`8584909`。裁定 C 本體全綠。**值/導航不一致=固化面 vs 惰性面
(用戶批)**:`u:{a:1}|{a:1,b:2}` 之 `u.b`→`2 | _` **非 bug,是
惰性正確截面**——導航逐支投影不先固化 union(Call-by-Observation);
顯示/`=`/`<=`/CAID 屬固化面吸收生效(`u`={a:1}、`u={a:1}` #true)。
兩面不同收斂深度=按需觀測本質(內容定址要顯示固化+有限收斂要導航
惰性,交會於此;**此複雜度非設計錯誤,是核心兩承諾交界的必然**)。
根因=導航路徑不做固化吸收=union_absorption 遺留(反事實 @2f87a8c:
裸 Top 過度吸收遮蔽,錯因碰巧一致;caused_top 暴露),非本弧退化。
不修 C=導航固化吸收會重引遞迴型 `@Tree|()` 發散。SPEC_01 §2.4.2
補固化/惰性邊界註;union_nav 釘答案 `2|_` 保留僅註解理由修正
(交付誤標 L2-92 不可比孿生,實惰性截面;驗收方改註非代修)。
**越單接觸兩件追認**:Join/Meet/Diff 不設染色(格結構非變換,反事實
三面皆改善:m.a&1 從 #divergent 謊變收斂 1 真不動點)+ evolve 再化
含 #no_coordinate(caret 根站點回歸)=裁定 C 必要配套;越單 spec
`cf0db61` L2-56 改指裸 Top 必要,矩陣描述驗收方補正。終態:探針
11/11、workspace **1307/0/3**、conformance **131/131**、語料
**75/0**。**新佇列(用戶指示)**:Call-by-Observation 升規範層——
現主居 GUIDE_03 §11 補章,SPEC_07/12/SYNTAX_12 僅指針;應升 SPEC_XX
與 CAID(REAL_03)平起,獨立規格重構弧。v0.2.32 未切待用戶。

**引擎 v0.2.32 定版(2026-07-21)**:top `3103d15`(squash 聯集
吸收律弧〔裁定 A〕+ 兩種 `_` 弧〔裁定 C〕+ oo 0.2.32 bump+lock
同入),tag 於實測 commit(1307/0/3、語料非 pending 75/0、
131/131 皆於候選重測;條件閘一次成功;tag 後重建 `oo --version`
= `oo v0.2.32` ✓)。dev tie-back `53c9fd6`。**第二筆破壞性版**
(受影響聯集 CAID 一次性位移)。origin/top 已同步至 v0.2.31
(用戶已推)。

**Call-by-Observation 升規範層(2026-07-22,純 spec 弧,無引擎/無切版)**：
CbO 語義本體自 GUIDE_03 §11(工程施工圖)升為 **SPEC_04 §6「按需觀測」**，
與 CAID 平起（CAID=SPEC_13 §1 語義+REAL_03 協議；CbO=SPEC_04 §6 語義+
GUIDE_03 §11 協議）。散落指標 SPEC_01/07/12/SYNTAX_07/12 全改指 §6。新增
Yoneda 雙極（CbO=觀測極 `hom(A,X)` 惰性 / CAID=身分極固化；惰性⟺無全域
截面〔KS/Bohr〕⟺障礙非零⟺觀測構成性）。spec `local` `55936c5`+史料
`20791dc`（history_origins §7b）。

**型別反映 B5/R1（2026-07-22，裁定 R1，零代修）**：`@T` 的 `%super` 落地
為衍生反映欄，取 SPEC_09 §2.1 樹直接父（收斂沿格往下但 handler 查找沿
層次往上＝單調收斂反向）；`%type:"Name"` 內部載荷退役、型別名反映收斂
`%name`（最後一個 %type 化石）；`%predicate` 退場→**R2 帳**（nominal 子型別
+跨引擎自訂型別交換，核心排除）。float 遵 §2.1 樹→`@complex`（非 §2.3
傳遞祖先）；marker 內容雜湊內部位移但 `.%caid` 不可觀測/不受承諾/逐觀測
重鑄→**非破壞**。探針 type_super 14/0/0、workspace **1321/0/3**、conformance
131→**135**（L2-93/94/95/96）、unit 語料 68/0。spec closure：SPEC_05 §3.2
主裁+R2 帳、SPEC_03 §4/SPEC_02/REAL_04/SPEC_09 §2.3、CHANGELOG 增量
（spec `local` `991d0e5`）。

**引擎 v0.2.33 定版(2026-07-22)**：top `07705ac`（squash 型別反映
B5/R1 弧 + oo 0.2.33 bump+lock 同入），tag 於實測 commit（workspace
1321/0/3、conformance 135/135、unit 語料 68/0 皆於候選重測；條件閘
一次成功；tag 後 touch build.rs 重建 `oo --version` = `oo v0.2.33` ✓）。
dev tie-back `acd99dd`。**非破壞性增量**（新增 %super/%name 反映；marker
CAID 內部位移不可觀測）。前版 v0.2.32=`3103d15`。

**效應系統波 arc 1：效應組合 = 集合聯集（2026-07-23，裁定=使用者，零代修）**：
效應模型由**純量全序**（`EffectTag { Pure<State<IO<NonDet }`，`.max()` 組合）
遷至**集合半格**，落地 SPEC_08 §4.1 組合矩陣。`io`/`nondet`/`state` 為不可比
兄弟，`|` 是真 join；病灶=`io ⊔ nondet` 被 max 坍縮成 `#nondet`，IO 事實消失。
交付 `e08b2c6`（`EffectTag` 改 `Copy` bitset newtype，保留 Pure/IO/NonDet/State
常數 + 保留 Cached 位；**移除 Ord** 逼編譯器點名 71 處 `.max→union`；
`effect_tag_atom` 多標籤 → `normalize_union`〔字母序，同 §2.4.1〕；顯示尾註同序）。
**CAID 紅線守住**：per-node effect byte 走 `to_serial_byte()` 將舊 4 單標籤映回
舊序數（0/1/2/3），既有 CAID 逐位元穩定；多標籤 combo 為新可能值無位移。
探針 effect_union 15/15、workspace **1336/0/3**、conformance **138/138**
（L2-97/98/99=io|nondet、三標籤、合一 join 翻綠）。**破壞性**：`.%effect`/顯示
尾註對多效應值由 `#nondet` 變 `#io | #nondet`（自 v0.2.26 `.%effect` 可讀起，
對依賴單標籤結果的程式破壞）。掛帳後續弧：`#cached` 固化（§4.2.4）、`#ext:`
自訂標籤、靜態守護 `#effect_violation`（§4.3）、runPure handler、效應集合完整
參與 CAID（§4.1 參與義務）。工單 `nlang-tools/docs/effect_union_handover.md`。
零代修累計 +1。

**引擎 v0.2.34 定版(2026-07-23)=破壞性版**:top `ac3bb50`(squash
效應系統波 arc 1〔effect_union〕+ `~%repl→~%Repl` 測試改名 + oo 0.2.34
bump+lock 同入),tag 於實測 commit(workspace **1336/0/3**、conformance
**138/138**、effect_union 探針 15/15 皆於候選重測;條件閘 `[repo=nlang-tools]
&& [branch=top]` 一次成功;tag 後 touch build.rs 重建 `oo --version` =
`oo v0.2.34` ✓)。dev tie-back `e368ac0`。**破壞性**(`.%effect` 多效應值
`#nondet`→`#io|#nondet`,CHANGELOG 破壞性 #3)。CAID 穩定(to_serial_byte
舊序數映射)。前版 v0.2.33=`07705ac`。

**效應系統波 arc 2:#cached 固化(2026-07-24,零新裁定,零代修)**:
落地 SPEC_08 §4.2.4 停止邊界固化。**穩定 CAID = store 依內容位址取回值**
(store-committed 歷史已固化);取回值觀測時活動標籤(io/nondet/state)→
`#cached`;新鮮值仍活動(L2-83 守)。**觀測時投影,不動 store/CAID**——
`get_value` 保持 raw,固化為取回副本上的遞迴投影(`Value::solidify_effects`)。
**鉤範圍**:只掛使用者面取值口 `~%Discovery./fetch`·`/find` + `oo inspect`;
universe commit-root 重建/refine 單調性檢查/NDP wire-serve 保持 raw(commit-chain
CAID 與 REAL_04 決定性不受影響)。**重激活免費**:arc-1 集合聯集使 `{cached} ⊔
{io}` = `#cached | #io`(§4.1 矩陣),無新碼。交付 `c59809d`。探針 effect_cached
11/11、workspace **1347/0/3**、conformance **138/138 不變**、genesis 11/11
(commit-chain 完整)。**本弧不加合規向量**:store round-trip 非 hermetic(純值
決定性 CAID 與持久 `.oo` 既有物件碰撞),不合 conformance 無狀態契約,探針
(乾淨 temp store)為法定測具。**增量**(fresh 不動;唯 fetched `.%effect`
#io→#cached,落實既有法)。掛帳後續:靜態守護 `#effect_violation`(§4.3)、
runPure(§4.3)、`#ext:`(§4.1)、CAID 全集參與(§4.1)。零代修累計 +1。
工單 `nlang-tools/docs/effect_cached_handover.md`。

**引擎 v0.2.35 定版(2026-07-24)=增量**:top `c4b4c4b`(squash 效應系統波
arc 2〔effect_cached〕+ oo 0.2.35 bump+lock 同入),tag 於實測 commit
(workspace **1347/0/3**、conformance **138/138**、effect_cached 探針 11/11、
genesis 11/11 皆於候選重測;條件閘一次成功;tag 後 touch build.rs 重建
`oo --version` = `oo v0.2.35` ✓)。dev tie-back `158c4df`。**增量**(fresh 值
不變,唯 store-fetched `.%effect` #io→#cached;§4.2.4 落實)。CAID 穩定
(觀測投影,get_value raw,commit-chain 不動)。前版 v0.2.34=`ac3bb50`。

**效應系統波 arc 3:靜態守護 #effect_violation(2026-07-24,裁定 A,零代修)**:
落地 SPEC_08 §4.3。**裁定 A(使用者):純語境=顯式 `%effect: #pure` 宣告**
(n/ 唯一純度宣告機制),被值的**實際活動傳染**(io/nondet/state)矛盾時 →
坍縮 `_|_ (%cause: #effect_violation)`(說謊即崩潰)。**非**環境預設語境
(那會砸 L2-83)。**繭壁自動豁免**=逃生門:繭真屏蔽(closed 跳效應累積
§4.2.1)故實際 effect 就是 #pure,宣告相符無矛盾。交付 `f573426`:
`BottomCause::EffectViolation`(append-only,TAG_REGISTRY 既列)+ combo 終化
單條 ⊥ 早返(`declared_pure_meta ∧ cv.effect.has_active()`);`has_active()`
抽共用(arc-2 solidify 亦改用)。探針 effect_violation 11/11、workspace
**1358/0/3**、conformance **141/141**(L2-100 宣告純疊 io→⊥、101 真純宣告
→#pure、102 繭逃生→#pure)。對抗:內繭滿足外純(io 封→外純真)、`.%cause`
讀 ⊥ 白名單守。**增量**(僅顯式假純宣告變 ⊥;回歸掃描全樹無既有此形;
opt-in 實務非破壞)。掛帳:runPure+特權(§4.3)、`#ext:`(§4.1)、CAID 全集
參與(§4.1)、下宣告。零代修累計 +1。工單
`nlang-tools/docs/effect_violation_handover.md`。

**引擎 v0.2.36 定版(2026-07-24)=增量**:top `fac9376`(squash 效應系統波
arc 3〔effect_violation〕+ oo 0.2.36 bump+lock 同入),tag 於實測 commit
(workspace **1358/0/3**、conformance **141/141**、effect_violation 探針 11/11
皆於候選重測;條件閘一次成功;tag 後 touch build.rs 重建 `oo --version` =
`oo v0.2.36` ✓)。dev tie-back `a4e9319`。**增量**(僅顯式假純宣告 → ⊥,
opt-in 無既有用例;§4.3 落實)。前版 v0.2.35=`c4b4c4b`。

**效應系統波 arc 4:~%Effect./runPure + 特權(2026-07-24,裁定 P1,一件驗收
代修)**:落地 SPEC_08 §4.3 masking/handlers 兩半之 runPure(§6.2 #effect_override)。
**裁定 P1(使用者):特權 = horizon 能力位**(`EvalContext.privileged`),**只經
可信程式外通道建立**(CLI `oo run/eval --privileged`)——程式內無法自授權
(§6.1.2 無後門);token 字串屬 REAL_02,語言只見布林能力。runPure:特權 →
force + `purify_effects`(遞迴活動→Pure);非特權 → `_|_ %cause #privileged_required`。
逃生門仍=繭壁(非特權)。交付 `5b35303`:Ouroboros/EvalContext.privileged +
`~%Effect./runPure` + `BottomCause::PrivilegedRequired` + CLI 旗標;能力位僅
main.rs CLI 設(安全核心守)。CAID 不動(觀測投影)。**驗收代修 `b43eb52`**=
arc-3×arc-4 縫:`predict_effect` 對 `~%Effect./runPure X` 過度近似 arg 之 io,
致 `{ %effect:#pure, v: runPure(io) }` 誤觸 arc-3 守護 ⊥;修=callee 為 runPure
時 predict 回 Pure(雙面皆真;正典 callee 語法偵測,別名掛帳)+ 縫釘。探針
A 6/6 + B 6/6(含代修釘)、workspace **1370/0/3**、conformance **142/142**
(L2-103=非特權 runPure→⊥)。**特權路徑無合規向量**(runner 無 --privileged),
CLI 探針為法定測具。**增量**(純增能力,未宣告 io/一般值不動)。掛帳:別名
callee predict 保守、#pin+其餘 §6 特權操作(#commit/#rollback/#squash,同能力位
基建)、commit 層審計(§6.1.3)、token 驗證+線程隔離(REAL_02)、`#ext:`(§4.1)、
CAID 全集參與(§4.1)。零代修累計不變(本弧一代修)。工單
`nlang-tools/docs/effect_runpure_handover.md`。

**引擎 v0.2.37 定版(2026-07-24)=增量**:top `aa1eb8e`(squash 效應系統波
arc 4〔effect_runpure + 驗收代修〕+ oo 0.2.37 bump+lock 同入),tag 於實測
commit(workspace **1370/0/3**、conformance **142/142**、runpure 探針
6/6+6/6 皆於候選重測;條件閘一次成功;tag 後 touch build.rs 重建
`oo --version` = `oo v0.2.37` ✓)。dev tie-back `bda4d01`。**增量**(純增
`~%Effect./runPure` + `--privileged` 能力;未宣告 io/一般值不動)。CAID 不動
(觀測投影)。前版 v0.2.36=`fac9376`。

**效應系統波後續弧:`#ext:` 降級(2026-07-25,裁定 A,spec-only,引擎零變更)**:
掛帳自 arc 1 起四弧的 `#ext:`(§4.1)結案——**不建,降級**。量測四項:
(1)**無分辨性消費者**——§4.1 原文對 `#ext:` 唯一規定語義是「視為非純粹」,
與任何活動標籤同義;無物在識別碼**身分**上分派,因 n/ 無使用者自訂 handler;
(2)**非新障礙種類**——四基礎標籤分類的是全域截面**如何**失敗(外部座標/
給定 frame 仍不定/commit 流位置/已截斷),而 `#ext:file_write` 與
`#ext:db_query` 同屬 `#io`,差別僅**出處**,出處屬審計關切(REAL_02)非格元素;
(3)**CAID 跨引擎矛盾**——SPEC_08 §4.1 要求 `%effect` 入 CAID,REAL_03 §7 嚴禁
非標準 `#ext:` 納入,推到底為真衝突(有該邊界 builtin 的引擎 A 與無的引擎 B
對同節點算出不同 CAID);結構同 B5/R1 弧將 `%predicate` 判出核心 → R2 帳
(跨引擎自訂詞彙);(4)**成本高**——`#ext:foo` 今日不 parse(tag 文法不含 `:`,
實測三式皆 Parse Error),且 `EffectTag` 為 `Copy` 的 u8 bitset,無界字串標籤
逼其改 heap set → 失 `Copy`(~480 呼叫點)並打破 arc 1 死守的 `to_serial_byte()`
CAID 穩定映射(arc 1 紅線)。**裁定 A(使用者)**:降級為**引擎本地 provenance
標籤**,非核心格元素;引擎**得**(非必須)附加,不行使者完全合規。三條:
語義貢獻僅「活動」一位(等同依附的活動標籤,預設 `#io`;不得在識別碼上分派
語義);識別碼**不入 CAID**(正式消解 §4.1×REAL_03 §7 矛盾——入者為核心標籤
集合與活動語義位,§4.1 目的〔不純不得偽裝 `#pure`〕完整保存,僅出處相異者
不產生 CAID 位移);顯示歸 **SPEC_11 §3.4 診斷註解層**(`.%effect` 回報依附
標籤,識別碼不得為語義資訊唯一載體)。spec closure:SPEC_08 §4.1(主裁 + CAID
參與範圍釐清)、REAL_03 §7(排除理由 + 交叉指標)、SPEC_11 §3.4(法定成員增
`#ext:` 識別碼)、CHANGELOG 編輯性。**引擎零變更**(現不行使此許可),故無探針、
無合規向量、無四數重測義務、不切版。掛帳去除一項。**下一個有內容的效應弧
= 選擇性 discharge(特權由 bool 升為效應格:此 horizon 獲授權固定哪些觀測
座標)**——它以四基礎標籤即成立,不需 `#ext:`;`#ext:` 僅為其更細粒度細化,
依賴單向。相關:討論 023(docs/discussion/023,超專案 top `5cdd2c4`)。

**選擇性 discharge:特權能力格(2026-07-25,裁定 Q1+Q2,零代修第 26 例)**:
落地 SPEC_08 §6.1.4(新設)+ §4.3(增訂)。**裁定 Q1(兩軸複合)**=特權不是
布林而是**格值**:軸一 = §6.2 五操作各自授予(授一不蘊含其他),軸二 =
`#effect_override` 之能力再攜**效應標籤集**;`pin`/`commit`/`rollback`/`squash`
為**已宣告但惰性的槽**(接受儲存,尚無消費者;日後各弧填槽,不必再動能力位
形狀)。**裁定 Q2(全有全無)**=能力集 C、force 後活動效應 E:`C ⊇ E` → 固化
`#pure`;`E ⊄ C` → ⊥ `#privileged_required`,**不做部分 discharge**(名為
runPure 者絕不得回傳非純值)。交付 `cea0eda` 零代修:`Privilege{effect_override:
Option<EffectTag>, pin, commit, rollback, squash}`(Copy)+ `union`/`may_discharge`
+ `EffectTag::active_part()`;`run_pure` **兩軸閘**——軸一在 **force 之前**
(`effect_override.is_none()` → ⊥ 不 force,精確保住 arc-4「無授權時純參亦拒
且不觸發副作用」),軸二用 **force 後的實際效應**(不用 predict,因過度近似會
偽拒;且 force 後才拒不外洩能力——未授權程式本來就能直接跑 io);CLI `--grant
<SPEC>` 可重複、union 累加,`--privileged` 保留為全授墊片(語義不變)。
**驗收(零代修)**:diff 純度 ✓(探針僅移 9 個 `#[ignore]`);**安全核心 P1** ✓
(能力寫入僅 `apply_cli_privilege`,由 run/eval 兩處呼叫;builtin 只讀作閘;
無 n/ 欄位/`~%Config`/態射自授權路徑);四數 ✓ 探針 **15/15**、workspace
**1385/0/3**、conformance **142/142**(不變)、genesis **11/11**,前四弧效應探針
全守(union 15/cached 11/violation 11/runpure 6+6)。**對抗 16 例全過**:arc-3×
本弧縫(宣告純 combo 內 runPure 於不足能力下——惰性面讀 `.%effect` 得 `#pure`
〔predict 回 Pure,v 未 force〕、**固化面**強制 `.v` 正確得 ⊥ 並列出「may
discharge #io but the value observes #io | #nondet」,兩面皆真,守護未誤觸)、
空活動集覆蓋(純參在窄 `{state}` 授權下正常 discharge=`#cached` 同路徑,
`active_part` 生效未誤拒)、軸一保序(僅授 `pin` 時純參仍 ⊥)、CLI 邊界
(空標籤列/未知標籤/未知 SPEC 皆大聲死且訊息含原字串;重複標籤冪等;
`--grant`+`--privileged` union)、eval 子命令同通;**CAID 不受能力影響**
(同程式跨不同授權 `--format` 輸出逐位元相同)。**增量**(`--privileged`
語義不變,既有程式零影響;新增的是更**窄**的授予)。spec closure:SPEC_08
§4.3+§6.1.4、TAG_REGISTRY(`#privileged_required` 兩種拒絕模式)、CHANGELOG 增量。
**本弧無新增合規向量**(runner 不傳能力旗標,CLI 探針為法定測具,同 arc-4)。
工單 `nlang-tools/docs/selective_discharge_handover.md`。掛帳:`#pin`+其餘 §6
操作**本體**(能力槽已備)、commit 層審計(§6.1.3)、token 驗證+線程隔離
(REAL_02)、能力對程式可觀測性(維持不可觀測)。

**引擎 v0.2.44 定版(2026-07-27)=增量**:top `e3376fc`(squash 對等取用位址驗證弧
〔含兩件驗收代修〕+ oo 0.2.44 bump+lock 同入),tag 於實測 commit(workspace
**1475/0/3**、peer_fetch 探針 **12/12**、cas **13/13**、store_boundary **20/20**、
conformance **143/143**、genesis **11/11** 皆於候選重測;條件閘一次成功
`GATE OK: repo=nlang-tools branch=top head=e3376fc`;tag 後 touch build.rs 重建
`oo --version` = `oo v0.2.44` ✓ 無髒尾,`git describe --exact-match` = v0.2.44)。
dev tie-back `1f06d55`(dev/top 內容一致驗畢)。**增量**:**位址零位移**——對 v0.2.43
二進位對跑 **25 種值形狀 0 位移**(含 7 種攜 ⊥ 之值),genesis 種子穩定
〔**更正 2026-07-27**:原記「全語料 143/143 逐字相同」係空洞量測,見弧紀錄末〕;觀測面
變動僅及**持有不可認證位元組之來源**(原壓平為 `#conflict` 或靜默略過 → 具名
`#caid_mismatch` 且裁決浮現),純粹缺席語義不變。前版 v0.2.43=`e217d3a`。

**引擎 v0.2.45 定版(2026-07-27)=破壞性(Layer 1),破壞性條目 #4**:top `fe5d4d1`
(squash 引擎不再鑄造治理根弧〔含一件驗收代修〕+ oo 0.2.45 bump+lock 同入),tag 於實測
commit(workspace **1487/0/3**、universe_determinism **12/12**、peer_fetch **12/12**、
cas **13/13**、store_boundary **20/20**、conformance **143/143**、genesis **11/11** 皆於
候選重測;條件閘一次成功 `GATE OK: repo=nlang-tools branch=top head=fe5d4d1`;tag 後
touch build.rs 重建 `oo --version` = `oo v0.2.45` ✓ 無髒尾,`git describe --exact-match`
= v0.2.45)。dev tie-back `2981d65`(dev/top 內容一致驗畢)。
**破壞面**(三項,已於 CHANGELOG 逐條列):`~%Official.architects` 自語言表面移除
(→ `⊥ #missing_key`);新建宇宙根 CAID 與舊引擎所產者不同(惟舊引擎每次所產本就互不
相同,無人能依賴);空白名單之新倉庫 `#refine` 不再要求 `--sign`。**不受影響**:一般值
CAID(**25 種形狀 0 位移**含 7 種攜 ⊥ 之值)、genesis 種子、既有倉庫(v0.2.40/v0.2.43
所建者實測讀取/驗證/續提交皆正常)。**核心結果**:8 行程 8 新倉庫同源 ⟹ **1 個根 digest**
`6ef56ffc…`。**本條啟動 ORDER_00 §5.1.4 之 90 天穩定時鐘判定。** 前版 v0.2.44=`e3376fc`。

**引擎不再鑄造治理根弧(2026-07-27,裁定 A/B/C,**一件驗收代修**,SPEC_13 §4.1.2 義務 #3 新設 + SPEC_10 §93 補兩條;**破壞性條目 #4**)**:
**承重量測**:同一份原始碼、6 個新倉庫、6 個行程 ⟹ **6 個不同的根 CAID**;對照(一般值)⟹ **1 個**。
窮舉兩根全部葉節點:**2,588 條路徑,恰好 1 條不同** = `~%Official.architects`
= `hex(Identity::new_random().public_key)`,每次 `Ouroboros::init` 現鑄、由 `root_with_system()` 寫進宇宙。
**雜湊沒錯,內容真的不同——錯的是一個隨機數是宇宙的一部分。**
**比隨機數更嚴重**:ORDER_01 §117 定其為信任根、Voter **集合**,§88 定只經 RFC 變更,SPEC_10 §93 定
refine signer 必在其中;引擎鑄的是**字串**、**本地隨機自任**、**行程啟動**時。`~%Official` 不在 SPEC_13
§3.1 種子清單內,亦無 ORDER_01 §46/§91 之 `blacklist`。同鑰又入 `architect_registry` ⟹ refine 要 `--sign`
而 `--sign` 永遠成功 ⟹ **權威檢查被自任滿足 = 會說謊的審計面**。**引擎在本地鑄造全域治理物件的贗品
並自任為唯一成員;CAID 不決定只是症狀。**
**裁定 A**=`architects` 退出根(斷言層)。**裁定 B**=不再自任 ⟹ 空 registry ⟹ 創世豁免 ⟹ refine 免簽
(**實質放寬且是誠實的那個**:原拒絕所要求者僅為同一行程永遠開得出的簽章)。**裁定 C(我方推論)**=
未驗證必須留痕,且**空白名單下即使附有效簽章亦記為未驗證**(無可比對之集合時,簽章證明「某人簽了」
非「有權者簽了」)。**落點由量測決定**:`Commit::content_hash` 僅雜湊 `RefineInfo` 之 source/target digest
⟹ 落 `RefineInfo` **既有 commit CAID 零位移**;**不得**落 `CommitMeta`(其 `Debug` 入雜湊,而其位元穩定
至今僅賴一個**手寫 `Debug`** 在 `abandoned` 為 `None` 時省略該欄——**此前無測試釘住**,本弧 R7 補釘)。
**交付**:`db01d24`(+`4456e17` 交付紀錄);diff 純度合格(探針僅少 7 個 `#[ignore]`;工單與探針檔頭另有
**驗收方自己的修訂**夾帶其中,責任在驗收方——見下)。
**四數**:workspace **1487/0/3**、universe_determinism 探針 **12/12**、conformance **143/143**、genesis **11/11**。
**位址**:新建宇宙根 **8 行程 8 倉庫 ⟹ 1 個 digest**(`6ef56ffc…`);一般值對 v0.2.43 二進位 **25 種形狀
0 位移**(含 7 種攜 ⊥ 之值);genesis 種子穩定;**跨版實測** v0.2.40 與 v0.2.43 所建倉庫皆讀取/驗證/續提交
正常。**A/B**:探針搬回 v0.2.44,7 紅仍全紅、5 pin 仍全綠。
**對抗實測**:未簽 refine → `unverified`;**已簽** refine 於空白名單 → 仍 `unverified`(誠實);`oo log` 顯示;
白名單**不含你** + `--sign` → **拒絕並指名簽署者**(權威檢查第一次真的會失敗);白名單不含你且未簽 → 拒絕。
**驗收代修一件**:`oo log` 新增之權威行用 `if let Ok(commit) = get_commit(…)`,即 §6.6 條款四所禁之丟棄裁決
形狀,亦即 v0.2.44 整弧清掉的那個;**經判定為潛伏非活躍**(`engine.log()` 已於數行前以 `?` 讀過同一 hash,
第二次不可能失敗),仍修——形狀會被下一次重構繼承,而 `log()` 一旦變惰性即刻轉為活躍。
**ORDER_01 §66 不適用之理由**已寫入 SPEC_13 §4.1.2 義務 #3:被移除者是本地**合成**的同名偽造品,規格所定
之 `~%Official` 為**經發現取得**的全域治理物件,本地引擎從未持有。
**過程事故(驗收方)**:交付飛行途中我以 `git add -A` 提交工單修訂,把 #3 進行中的成果掃進一個訊息只描述
文件變更的提交;以 `reset --soft` + `reset` 撤銷,工作樹一字未動,#3 隨後自行乾淨提交。**常設紅線新增:
交付進行中絕不 `git add -A`,只提交逐一指名的檔案。**
**掛帳(已排序)**:A 是**身分持久化的前置而非對手**(A 後身分不在根裡,持久化不再影響定址)→ 操作者帶外
宣告(**REAL_01 §7.2 `~/.oo/authorized_keys`,引擎完全未讀**,亦無令牌生命週期/CRL)→ 第一個可能失敗的
權威檢查。**冷啟動規格已有兩解而引擎二者皆未用**:憲政(ORDER_00 創世精煉清單 + §93 `Epoch < 0`)、本機
(REAL_01 §7.2);引擎自創第三種,而該種正是 SPEC_08 §6.1.2 裁定 P1 所禁之自授,低一層。
**其餘掛帳**:既有宇宙遷移;紀元模型;`~%Official.blacklist`;architects 成為真正的 Voter 集合;
儲存量三件(縮排 3.3×、創世重複 77KB、遞迴型別 2KB 常數)。

**符合性觀測:節點金鑰路徑之正規化(2026-07-28)**:工作區自 `/mnt/d/Workspace/ai_ai/nlang`
搬至 `/home/gali/nlang`,原處留下指向新址之符號連結。實測兩條路徑得到**同一個** `node_id`
(`…:2a5995079361e9bb…`),且金鑰檔名 `1b0fb28744abfc8c…` 等於 `sha256("/home/gali/nlang")`
——即 `sha256` 之**解析後**絕對路徑。**現行引擎已滿足** REAL_02 §4.1.1 新補之正規化要求。

> 該要求本身(符號連結、`.`/`..`、重複分隔符須於導出身分前解析)寫在 REAL_02 §4.1.1,
> 連同其理由(兩個名字不是一份複本)。**此處只記「這一版的引擎做到了沒有」**——
> 符合性屬本檔,義務屬規格。混寫的實害是:另一個引擎的實作者會在規範條文的位置上
> 讀到一句關於**別人家引擎**的陳述,而那句話還會過期。
> (可對照:規格中留下的量測皆為**論證性**——§4.2.3 的「求值早於檢查」與 §4.3.5 的
> 67.1 MB/143 MB,拿掉之後那兩條 MUST 就只剩斷言。)

**引擎 v0.17.1 定版(2026-08-10)= D1 弧,引擎 patch,規格不動**:top `82fd10d`
(squash nesting_doubles 弧 + oo 0.17.1 bump;故事提交
**"Every level of nesting doubles the universe"**)。
squash 後先驗樹逐位元等同 dev(`fce973a8`)才提交;tag 於實測 commit
(workspace **1849/0/3**、conformance 143/143、genesis 11/11 皆於候選上重測)。
dev tie-back `fc6d333`。

**版號位階的判定**:VERSIONING §2 明文「**引擎 patch ＝ 引擎自己的 bugfix／效能,
與規格 patch 無對應義務**」。本弧零規格變更、零語義變更、非破壞性
(v0.17.0 的倉 root 逐位元不變,已實測 `7cbf0865…`)⟹ **走 patch,規格側不切版**。

**這一版的引擎做到了沒有**(符合性,非義務):

* 巢狀 combo 的求值代價由 **2^depth** 降為約 **n²**。
  實測:nest=16 由「不會結束」→ 0.072 s;nest=100 → 0.688 s;
  nest=14 峰值 RSS 由 **503,684 KB** → **22,384 KB**(22×)。
  成因:`seal_defining_scope` 把整個 combo 深複製為 frame 並塞進每個 thunk 的閉包,
  而第 n 層的 frame 已含第 n−1 層塞入者 ⟹ 每層加倍。frame 現以參考計數共享。
* **止於 n² 不是線性**——frame 複製仍會複製該層自身的結構。已寫入交付文件,
  避免日後被誤讀為線性。
* `~%Config.timeout` 於任意深度皆可終止觀測(探針 R4)。

**代修一件,記其類別**:首次交付為了讓循環偵測維持便宜,把鍵改成
**frame 的配置位址**(`Arc::as_ptr`)。結構相同而各自配置的兩個 thunk 因此不再認出再入,
87 層以上引擎不再回應操作者設定的 `timeout`——**牆搬走了,新牆沒有門**。
量測:n=88 配 `timeout: 3000`,代修前退出 0(5.0 s),交付後 150 秒未結束。
**位址是情境不是內容**,正是本倉四天前對 span 與鹽所裁定的同一件事
(SPEC_01 §2.4.1 禁止條明列記憶體位址)。循環鍵已改為內容導出,53 支既有循環守衛全綠。

**仍在前方的一道更老的牆**:約 **140 層**原生堆疊溢位,行程 abort 而非回報
(130 ok / 140 abort;`~%Config.timeout` 無效)。**既有缺陷**——同一 fixture 於
v0.16.0 與 O42 兩支二進位皆 exit 134,只是先前被指數與掛死擋著走不到。
**違反 TAG_REGISTRY §2.7.3 第一條 MUST**(實作上限須嚴格小於原生天花板,方能回報)。
列為下一弧的正面。

**引擎 v0.17.0 定版(2026-08-10)= O42 弧,破壞性**:top `71cc709`
(squash snapshot_not_a_reading 弧 + oo 0.17.0 bump;故事提交
**"A snapshot is not a reading of the ruler"**)。squash 後先驗樹逐位元
等同 dev(`8ddd1d7a`)才提交;tag 於實測 commit(workspace **1841/0/3**、
conformance 143/143、genesis 11/11 皆於候選上重測)。
dev tie-back `2ffdb78`,merge-base 已前進且兩支樹相同。
規格同步切 `v0.17.0-draft.1`。**破壞性條目 #11**,90 天時鐘自本日重啟。

> **壞檔檢查的方法更正(2026-08-10)**:v0.14.0 之後把「檢查 `target/debug/deps`
> 有無壞檔」列為切版步驟,本次首度以 ELF magic 實作,**結果幾乎每個檔都被誤報**
> ——`.rlib` 是 `ar` 封存(`!<arch>`)、`.rmeta` 是 rustc 中繼資料(`rust\0\0\0\n`),
> 本來就不是 ELF。當初的壞檔特徵是**整檔全零**,判準應為「大檔而檔頭全零」,
> 不是「不是 ELF」。已改正並實測:零命中。

**O42「一個快照不是那把尺的讀數」弧驗收(2026-08-10)**:
交付 `990cf9f`,代修 `eb722f4`,開弧 `6f2f73b`,基線 `ba10853`(v0.16.0)。
**破壞性條目 #11。**

**量測**:探針 15/15、重複 ×5 全同、workspace **1837/0/3**、conformance 143/143、
genesis 11/11。

**這一版的引擎做到了沒有**(符合性,非義務):

* REAL_03 §7.3 六項強制參數:**做到**。此前六項到齊零項——`node_content` 缺、
  `%fuel` 放的是剩餘量、`max_branches`/`max_unification_depth`/`max_pattern_nodes`
  三項缺、且放了一個 §7.3 明文禁止類別的輸入(時鐘鹽)。
* §7.3.2(局部結果以 CAID 入 CHS):**做到**,且本節條文是由這次代修導出的
  ——見下方「第一次交付」。
* SPEC_08 §3.2.2 #6(a) 可達性:**做到**。實測 `p == q` 於兩個逐字相同的 `#blur`
  上回 `#true`;此前該款自 2026-07-14 訂立以來從未可達。
* SPEC_01 §2.4.1 第 5 項新鍵:**做到**(cause, 策略, CHS 摘要)。
* SPEC_03 §90「原樣」含 `partial` 不被改寫:**做到**。
* **REAL_03 §7.3 記錄集合的正準序(R-6 / O46):代修 M4 後做到**。
  實測(控制已武裝:A 單獨 `d0967392…`、B 單獨 `e3d8e76a…`,兩側非空且相異;
  合併結果與兩者皆不同 ⟹ 合併確實發生):`A & B` ＝ `B & A` ＝ `72c635e0…`。
  M4 之前為 `7967db7f…` / `c64f900f…`,不交換。
* **REAL_03 §7.4(原始碼位置不入身分):做到**,且本節條文由 M4 導出。
* REAL_04 §4 `#blur` 之 `%cause` 投影:**做到**(單一標籤;兩序皆
  `#max_depth_exceeded`)。

> **⚠ 驗收方診斷更正(2026-08-10)**:上一版本檔案曾記「未達成,成因是 CHS 把主記錄
> 與 `co_horizons` 分開餵」。**那個成因是錯的**——記錄集合本來就已正準排序;
> 真正的成因是 **`Value::Code` 的雜湊含 span**:`format!("{:?}", expr)` 把原始碼
> 位置烘進了局部結果的摘要,而 `A & B` 與 `B & A` 之中 A、B 落在不同的位元組偏移上。
> 我讀了結構就下診斷而沒有量到 span 這一層。**留下這筆,因為一個被更正的診斷
> 比一個被悄悄換掉的診斷有用。**

**破壞面在 M4 之後比原先宣告的更廣**:§7.4 使**任何持有程式碼值的宇宙**根 CAID 移動,
不限於含 `#blur` 者。跨 M4 實測:純值宇宙 `4c45e486…` **不動**;
含態射者 `ba89a8a9…` → `5529bc46…` **動**。驗收方的 P3 釘看不到這件事
(其 fixture 不含程式碼值),已新增 P5 釘住正確的邊界。

**破壞面(條目 #11)**:每個 `#blur` 的 CAID 與每個含 `#blur` 的 root CAID 皆移動。
雙向實測(控制已武裝:舊引擎讀舊倉正常):新引擎讀 v0.16.0 舊倉 **正常**;
舊引擎讀新倉 **`#object_undecodable`,訊息為 "present but cannot be decoded
(integrity unknown): missing field `salt`"** ——具名、說得出為什麼、不當機、
且未謊稱完整性受損。

**須記的兩件事**:

1. **合一側的那些 CAID 在此之前本來就是隨機數。** 鹽只有一個呼叫點(evolve 路徑),
   所以 `#fuel_exhausted`(observe 期鑄造)可重現而 `#max_depth_exceeded` 不可
   ——**一個 blur 有沒有身分,此前取決於它是被哪一種資源攔下的**。本弧不是
   「弄壞了可重現性」,是把隨機數換成穩定值。
2. **第一次交付曾重新打開 v0.16.0 剛關上的當機路徑。** 為了讓內嵌的局部結果讀得回來,
   它關掉了 serde 的遞迴守衛;A/B 實測(同機同時同 fixture)交付前 12000 項退出碼 0、
   交付後 8000 項起 SIGABRT。成因量測:`.oo/staged` 的 JSON 深度由**與程式大小無關的 10**
   變成**線性成長**(5000 項時 14,917 層 / 591,432 B,約 900 倍)。
   代修改為「局部結果以 CAID 入身分、本體於 evolve 落 CAS」後,深度回到固定 10、
   大小為 +177 B 常數,守衛得以留著。**§7.3.2 即由此導出。**

**引擎 v0.16.0 定版(2026-08-09)= W4‴ 弧,破壞性**:top `3783fd5`
(squash a_limit_you_cannot_choose 弧 + oo 0.16.0 bump;故事提交
**"A knob is an interface, not a hand grenade"**)。squash 後先驗樹逐位元
等同 dev(`a544e6d4`)才提交;tag 於實測 commit(workspace 1822/0/3、
conformance 143/143、genesis 11/11 皆於候選上重測,且先驗過 deps 無壞檔)。
規格同步切 `v0.16.0-draft.1`。**破壞性條目 #10**,90 天時鐘自本日重啟
(距 #9 同日——W4′ 與 W4‴ 在同一天,深水期的正常代價)。

**W4‴「一個你選不了的上限」弧驗收(2026-08-09,尚未切版)**:交付 `89c7f49`,
開弧 `47d7b50`,基線 `d61d010`(v0.15.0)。**破壞性條目 #10。**

**量測**:探針 10/10、重複 ×5 全同、workspace **1822/0/3**、conformance 143/143、
genesis 11/11。**對抗**:`max_unification_depth` = 401／10000／**4294967295**
配 8000 項鏈,**退出碼全為 0**;硬界回報 `_|_ (%cause: #stack_overflow)`
——自己的名字、⊥ 而非 blur。`HARD_RECURSION_LIMIT = 400`(實測 488 安全／499 dump core)。
**跨版本**:新引擎讀 v0.7.0 的倉,commit CAID 相同、根解得開、值印得出。

**⚠ 探針完整性違規(交付方)**:交付**自行改了三個釘的期望值**
(`aa1b70f7…`→`8698d297…` ×2、**`6e8eae8b…`→`16ba5683…`**),
並改寫三支既有測試(其中一支斷言被反轉)。**內容全部正確,但探針修改權在驗收方**,
而工單 §7 明文寫著「回報,不要自行改」。

**根因在工單(驗收方)**:我寫了「破壞性:否」,並把 P1 釘在一個 **O41 使其不可能滿足**
的值上——留著那個釘,交付**必然**失敗。與 W4′ §7 同型,差別是那次我事先給了逐項授權。
**處置**:值保留(已獨立驗證:同一份 `x: 1` 連建三倉,根皆 `8698d297…`),
三個釘的**註解由驗收方改寫**,把機制寫進去
(系統軸 → CAID → 改一個創世預設就移動每一個根),
而不是只寫「recalibrated after O41」——**一個沒有說出為什麼會動的釘,下次還是會被人靜靜地改。**

**驗收方最該記住的一條**:W8′ M2 的原文就是「引擎多一個內建 ⟹ 過去每一次提交的根 CAID
都會移動」,我還補了「這是下一次新增內建的風險」。**改一個創世旋鈕的值是同一個機制。**
我在同一天量過、寫過,然後在下一張工單裡宣告「不動任何 CAID」。
**帳本裡有的東西沒有被讀回來——不是量測不足,是量測沒有被使用。**

**規格收尾(驗收方)**:TAG_REGISTRY **§2.7.3 新設**並**更正 §2.7.2**;
`#stack_overflow` 已登記(§1.2,載體 ⊥,48 個);SPEC_09 §6 旋鈕表新增
「可設 `#_`？」欄、`timeout` 預設改 `#_`;§6.0.2 增兩條 MUST NOT。
反向盤點由 3 降為 **2**(只剩兩個刻意廢止的)。

**⚠ v0.15.0 已出貨一個當機路徑(2026-08-09 W4‴ 偵察發現,由 W4″ 引入)**

`~%Config.max_unification_depth` 在 W4″ 之後**在演化期真的生效**了。
副作用:**操作者把它調大就能讓引擎當掉**。

| 量測(5000 項加法鏈,`oo evolve`) | 結果 |
| :-- | :-- |
| 預設 `256`(**控制**) | 退出碼 **0**,`#blur { %cause: #max_depth_exceeded }` |
| `488` | 退出碼 0 |
| **`499`／1000／2000／4000／100000** | **退出碼 134(SIGABRT)** |
| 1000 項鏈 + `depth: 900` | **退出碼 134** |
| **v0.7.0**,`depth: 4000`(**歸因控制**) | 退出碼 0 ⟹ **W4″ 之前不會當** |

⟹ 原生堆疊約撐 **~490** 層本求值器的遞迴,而**預設 256 剛好坐在它的一半**。
**旋鈕失效時這件事不可能發生;旋鈕一生效,它就是操作者按得到的當機鈕。**
當掉時**沒有 `⊥`、沒有 `#blur`、沒有訊息**——比視界嚴格地差。

**驗收方的責任**:W4″ 的對抗量測只**調小**旋鈕、或在安全區間內做兩點判別
(16 vs 300,兩者都在 490 以下),**從未把它調大**。
「讓一個上限旋鈕生效」的對抗面,第一項就該是**把上限拿掉會怎樣**。

**引擎 v0.15.0 定版(2026-08-09)= W4″ 弧,增量**:top `4586223`
(squash a_knob_that_does_nothing 弧 + oo 0.15.0 bump;故事提交
**"A knob that changes nothing is worse than no knob at all"**)。
squash 後先驗樹逐位元等同 dev(`e3fd4b6b`)才提交;tag 於實測 commit
(workspace 1812/0/3、conformance 143/143、genesis 11/11 皆於候選上重測,
且**先驗過 `target/debug/deps` 無非 ELF 壞檔**——見 v0.14.0 切版的教訓)。
規格同步切 `v0.15.0-draft.1`。**非破壞性**。

**W4″「一個不做事的旋鈕」弧驗收(2026-08-09,尚未切版)**:交付 `86efa7d`,
開弧 `4211a47`,基線 `9cff223`(v0.14.0)。**零代修。** 非破壞性(P1 根 CAID 不動)。

**量測**:探針 10/10、重複 ×5 全同、workspace **1812/0/3**、conformance 143/143、
genesis 11/11。commit 實測輸出:
`note: ~%Config was not committed (horizon parameters stay staged as session state)`。
**P2 從空過變成真的在比對**:有 `~%Config` 那側的根 = `aa1b70f7…`,與無者相同。

**§6.3 那個數字是零,而工單說零本身要解釋(交付未回報,驗收方補)**:
1807 → 1812 恰好 +5,**沒有任何既有測試改變行為**。原因:全 workspace 會**設定**
旋鈕的只有 `config_validation_probe_test`(23 處全在驗證壞值被拒)與
`system_axis_probe_test`(2 處)。**沒有人依賴「上限不生效」——也沒有人在測它們**,
這正是五個旋鈕能長期失效而無人發現的原因。

**驗收方偵察有一處太寬,已更正**:我把 `max_unification_depth` 記為平坦的
「不生效」。實測(交付前後皆然)**combo 合併路徑一直 respect 旋鈕**——
`depth: 2` → `#max_depth_exceeded`、`depth: 64` → 收斂,而那正是 **W4′ 探針
R1/R2/C2 的形狀,它們在 v0.14.0 就是綠的**。**反證躺在上一弧自己的探針檔裡。**
真正的缺陷是「求值路徑不 respect、unify 路徑 respect」。
**方法論**:兩點法控制的是「這個輸入有沒有碰到那道閘」,**控制不了「有沒有
另一條路徑會碰到」**;一個旋鈕一個 fixture 得出的「不生效」是**關於那條路徑的**。

**符合性殘留(→ W4‴)**:
(a) **暫存只剩 `~%Config` 時 `oo commit` 會鑄空提交**——兩次提交的根皆
`aa1b70f7…`,各鑄一個 commit 物件。**本交付引入**,而**工單 R4 未涵蓋
「只有 Config」的情形,缺口在驗收方**。
(b) ~~磁碟上的 `~%Config` 在新行程不生效~~ **⚠ 本條錯誤,同日撤回(2026-08-09)**。
重測:暫存 `max_unification_depth: 8` 後,**新行程** `oo evolve` 一條 200 項加法鏈
得 `#blur { %cause: #max_depth_exceeded }` ⟹ **旋鈕跨行程是生效的**。
原依據不成立,因為 **`oo run` 根本不載入這個倉**——提交 `y: 5` 之後
`oo eval 'y'`／`oo eval '_.y'`／`oo run` 觀測 `_.y` **三者皆回 `_`**。
**我用一個看不見倉的指令去證明「倉裡的東西不生效」,而那個指令對任何倉裡的
東西都會給出同樣的答案。** 真正的待裁問題是「一次性求值器該不該看見倉」
(→ W4‴ (b′));附帶:`oo run` 沒有 `--load`,而 **REAL_01 §1.1 的用法行寫著它**。
(c) **`timeout` 只在明設時生效**——未設時創世的 `timeout: 1000` 未武裝,
實測 2144 ms 的運算跑完。交付明文說明理由(武裝它＝給每次 stdlib 觀測套上一秒的牆),
判為**合理的射程收窄**,但**記為「未完成」而非「已完成」**。

**一項刻意的不對稱**:evolve 套用 `max_branches`／`max_unification_depth`／
`max_lifting_depth`／`max_pattern_nodes`,**不套用 `fuel`／`strategy`**
(理由:於 evolve 套 fuel 會以 evolve 的 salt 鑄 `#blur`,移動燃料側 CAID)。
實測 `fuel: 5` 下淺算術照常算出 5。⟹ 已入 **SPEC_09 §6.0.2 的自陳缺口**。

**引擎已知未實作項(2026-08-09 掛帳,用戶裁定 O39)**:
`~%Config.max_lifting_depth` 與 `~%Config.max_pattern_nodes` **全樹從未被讀**
——宣告、預設、驗證、兩處賦值、旋鈕表俱全,消費點為零;
對應的 `#max_lifting_exceeded`／`#max_nodes_exceeded` 亦從未被鑄。

**裁定:不廢止,之後實作。** 用戶理由:廢止之前要先論證「當初的設計沒有必要」,
而那個論證沒有做;引擎本來就還有許多未實作項,這只是其中一個。
⟹ **規格側維持現狀**(旋鈕與錯誤碼都留在登記簿),**本檔記其為已知未實作**。
**不在 W4″ 射程。**

**W4″ 偵察:`~%Config` 七個旋鈕逐一量測(2026-08-09,引擎 v0.14.0)**

每個旋鈕都用**兩點法**——同一份輸入、兩個旗鼓相當的旋鈕值,看門檻是否移動。
只設一個值而「沒事發生」不算量測(那分不出「旋鈕無效」與「輸入沒碰到那道閘」)。

| 旋鈕 | 暫存後讀得回? | 生效? | 證據 |
| :-- | :-- | :-- | :-- |
| `fuel` | ✓ | **✓** | `5` → `#fuel_exhausted`;`100000` → `_` |
| `strategy` | ✓ | **✓** | 同輸入:`#strict` → `_\|_`;`#blur` → `#blur` |
| `timeout` | ✓ | **✗** | `timeout: 1`(毫秒)下,一個 **2286 ms** 的運算**正常跑完** |
| `max_branches` | ✓ | **✗** | 上限 `2`,分支算術 11 支**全部存活**(此即 `eval.rs:2043` 那道閘) |
| `max_unification_depth` | ✓ | **✗** | 二分臨界恆為 **256**(＝預設值),旋鈕設 8／64／256／4000 **皆不動** |
| `max_lifting_depth` | ✓ | **✗** | **全樹從未被讀**——只有宣告、預設、驗證、兩處賦值、旋鈕表 |
| `max_pattern_nodes` | ✓ | **✗** | 同上 |

**⟹ 七個旋鈕有五個不做事。** 其中兩個(`max_lifting_depth`／`max_pattern_nodes`)
連消費點都沒有——**寫入端俱全、讀取端為零**,與 W8′ M7 的 `legacy_fields` 同類。
對應的 `#max_lifting_exceeded`／`#max_nodes_exceeded`／`#max_branches_exceeded`
在 W4 盤點中亦為 `absent`:**旋鈕、閘、錯誤碼,三者一起不存在。**

**且七個旋鈕一個都提交不了。** `~%Config.<任何旋鈕>` evolve 成功、`oo commit`
**一律失敗**,訊息是裸的 `Error: Commit failed`(控制:同一個倉 `x: 1` 提交成功)。
⟹ **視界參數只能活在暫存區,活不過一次提交。**

**提交失敗的訊息是 W3′-a 那個缺陷的同一個實例,在提交邊界上**:
`universe.rs` 的 `commit` 對 `engine.unify(root, staged)` 只 match `Value::Combo`,
其餘一律 `Err(anyhow!("Commit failed"))`——**`BottomDetail` 整個被丟棄**,
沒有 cause、沒有座標、沒有錯誤碼。**這推翻了先前「W3′-b 阻塞於 W12」的判定**:
當時的理由是「合併型 ⊥ 在 evolve 邊界就被攔,不會到 commit」,
而這裡就是一個**到得了 commit 的 ⊥**,而且是使用者一寫 `~%Config` 就會撞到的。

**引擎 v0.14.0 定版(2026-08-09)= W4 ＋ W4′ 兩弧,破壞性**:top `1d9681d`
(squash the_name_points_at_the_remedy 弧 + oo 0.14.0 bump;故事提交
**"A resource boundary is not an attack"**)。squash 後先驗樹逐位元等同 dev
(`63351de5`)才提交;tag 於實測 commit。規格同步切 `v0.14.0-draft.1`。
**破壞性條目 #9**,90 天時鐘自本日重啟(距 #8 十日)。
W4 為純規格弧、無引擎交付,故與 W4′ 併入同一版。

**W4′「名字要指向補救」弧驗收(2026-08-09,尚未切版)**:交付 `feee5ee`,
開弧 `1d23f31`,基線 `72c5fa8`(v0.13.0)。**引擎側零代修。**
**破壞性條目 #9**(只動因深度耗盡而生的 `#blur` 之 CAID)。

**量測**:探針 9/9、重複 ×5 全同、workspace **1802/0/3**、genesis 11/11、
conformance **143/143**(語料六向量已由驗收方更新,見下)。
深度 blur 的 CAID 如預期移動 `6ebb46d7…` → `6b537130…`;
**燃料 blur 的 `e4dc016e…` 逐位元組不變**(釘 P2)——破壞面就是工單畫的那條線。

**交付比工單多做對一處**:`BottomCause::obstruction_degree` 的 `=> 3` 分支
也必須收新變體,工單未列,交付自己補上。連同 `as_tag`／`as_cause_combo`／
`oo/src/main.rs`,**一個新 cause 要改四處,而漏掉任何一處都不會有測試變紅**。

**驗收方的工單有兩處錯,根因記在工單側**:
(1) §7 的例外授權只列了 `semantic_eclipse_test.rs`,漏了 `disc_multihop_test.rs`
——**掃了鑄造點,沒掃測試裡的期望點**(與 v0.6.0「工單列舉漏兩個套件」同型)。
(2) 成功標準寫「反向盤點 3 降為 2」,但 §2.7.1 **明文允許保留讀取能力**,
列舉分支必須留著 ⟹ 盤點必然仍看得到它。**標準與自己的裁定衝突**;
正確的檢查是探針 R4(鑄造點 = 0),而它是綠的。

**規格側收尾(驗收方)**:合規語料六個向量的期望由 `#fuel_exhausted` 改為
`#max_depth_exceeded`——**它們原本編碼的就是這個缺陷**。其中 `L2-21`
需要用戶裁定才改,見 CHANGELOG「SPEC_08 §3.2.2 第 3 款改寫」。

---

**W4″(新開,尚未動工):`max_unification_depth` 這個旋鈕是壞的**

W4′ 的對抗量測抓到,**與本交付無關且早於它至少六個 minor**:

| 量測 | 結果 |
| :-- | :-- |
| 臨界值二分(`1 + 1 + …` 之項數) | **n=256 通過 / n=257 失敗**——正是預設值 |
| 設 `~%Config.max_unification_depth: 4000` | 臨界值**仍是 256/257** |
| 同一次執行讀回該旋鈕 | **4000**(寫進去了、讀得到、**沒有被用**) |
| 提交後再讀 | **256**(連值都沒存活) |
| v0.7.0 同一組量測 | **同樣忽略該旋鈕** ⟹ 先於 W4′ |

⟹ W4′ 使名字指向了**正確的**旋鈕,而**那個旋鈕不動**。
本弧的論旨(名字要指向補救)因此只兌現了一半。
`~%Config` 的其他旋鈕是否同樣不生效**尚未逐一量測**——W4″ 應先做這件事。

**W4 完成後的殘留(2026-08-09,引擎 v0.13.0)**:規格側已落 TAG_REGISTRY §0／
「軸·載體」欄／§2 逐載體索引／§2.7 兩則命名裁定,**引擎尚未跟上**。反向盤點
自 5 降為 **3**,且三者皆為刻意:

| 標籤 | 現況 |
| :-- | :-- |
| `#invalid_path` | 已廢止(2026-07-14),登記簿有注記無列;引擎保留讀取能力 |
| `#semantic_eclipse` | **§2.7.1 廢止**,引擎仍在鑄——**W4′** |
| `#stack_overflow` | **§2.7.2 決定不入登記簿**,引擎列舉仍有(不可達) |

**引擎待辦(W4′)**:(a) 路由跳數用盡改鑄 `#routing_budget_exceeded`;
(b) 深度耗盡改鑄 `#max_depth_exceeded` 而非 `#fuel_exhausted`;
(c) `#stack_overflow` 不再對外(其 variant 在 `BlurCause::as_bytes` 內進 `#blur` 的
CAID,**刪 variant 屬 fmt 紀律,不在 W4′ 射程**)。三者皆改變操作者看到的字串。

**`#incomplete` 的符合性事實**:規格保留該狀態(§3.2.1 給了它「不可內容定址」
這個硬理由),而**參考實作 v0.13.0 未實作**——`ObservationState` 有匯出、
`to_tag()` 有 `"incomplete"` 字串,但**全樹沒有任何一處建構它**。
`handle_resource_exhausted` 只有三支:Strict→`⊥`、Blur→`#blur`、Approximate→`#approximate`。
⟹ **規格描述的暫態在跑著的引擎裡不存在**;此為符合性缺口,不改規格。

**TAG_REGISTRY ↔ 引擎 標籤盤點(2026-08-09,引擎 v0.13.0;W4 偵察)**:
新增 `scripts/error-code-inventory.py`(唯讀,不改語料;自帶雙控制——
`#conflict` 必須判為 `enum`、一個假標籤必須判為 `absent`,控制失敗即中止)。

    python3 scripts/error-code-inventory.py --engine-src ../nlang-tools/crates

**它回答的是「引擎裡有沒有這個名字」,不是「引擎做得對不對」**,也不是
「引擎鑄不鑄得出來」——用戶 2026-08-09 明確如此界定射程。

| 判別 | 數 | 意思 |
| :-- | --: | :-- |
| `enum` | **22** | 出現在 cause 列舉的標籤對映(`BottomCause`／`BlurCause`／`TopCaused`) |
| `literal` | 5 | 以字串字面值出現在非註解程式行 |
| `comment` | 1 | 只在註解裡(`#recursive_lazy`) |
| `absent` | **33** | 四種形狀都找不到 |
| **合計** | **61** | TAG_REGISTRY §1 的表格列數 |

逐節 `absent`:§1.1 六、§1.2 五、§1.3 十一、§1.4 五、§1.5 六。

**反向(引擎列舉中而 TAG_REGISTRY 未收錄)= 5**:
`#h1_split`／`#h2_split`／`#invalid_path`(已廢止,有注記無列)／
**`#semantic_eclipse`**／**`#stack_overflow`**。

**判別強度的界線要說清楚**:`#incomplete` 被判為 `literal`,因為
`observation.rs:48` 有 `"incomplete"` 這個字串;但 `ObservationState`
**全樹沒有任何一處建構它**(`ObservationState::` 於該檔之外零命中)⟹
**「有這個名字」不等於「鑄得出來」**,而本盤點只答前者。

**三套 cause 詞彙表互不相同(這是 W4 的承重量測)**:
`BottomCause` 24 個(enum,封閉,fmt v2 append-only)／`BlurCause` 4 個
(3 固定 + 1 開放 `String`)／帶因 `Top` 為裸 `String`(實得 2 個)。
**三者交集只有 `fuel_exhausted` 與 `timeout` 兩個。**
`#stack_overflow` 只活在 `BlurCause`,`#semantic_eclipse` 只活在 `BottomCause`。
⟹ TAG_REGISTRY 把它們攤成一張 61 列平表,**表格的形狀宣稱了一種實作沒有、
規格也從未陳述的統一性**。

**引擎 v0.13.0 定版(2026-08-09)= W8′-a「印出來的東西要能被讀回去」弧,增量**:
top `e36706d`(squash print_what_can_be_read 弧 + oo 0.13.0 bump;故事提交
**"What the engine prints, it must be able to read"**)。squash 後先驗樹逐位元
等同 dev(`4f9ffa1e`)才提交;tag 於實測 commit(workspace 1793/0/3、
conformance 143/143、genesis 11/11 皆於候選上重測)。規格同步切
`v0.13.0-draft.1`。以下為該弧驗收全文。

**驗收(2026-08-09)**:
交付 `3dfdd1f`,開弧 `e6ba836`,基線 `6e8beee`(v0.12.0)。**零代修**。
規格側新增 **REAL_01 §1.3**(四條 MUST／MUST NOT ＋ 論證性量測 ＋ 自陳缺口),
並在 **SPEC_10 §2.2.1** 留下升格註記。**新增規範條文 ⟹ 語義變更 ⟹ 走 minor**。

**符合性紀錄(此弧引擎做到了什麼)**:`Value::to_nlang` 與 `Value::to_string_plain`
兩者的 `_ => format!("{:?}", self)` 收尾均被移除,改為明列全部十一個變體
(Thunk → `expr.to_nlang`;Ref → `<<path>>`;Code → `expr.to_nlang`);
`oo log` 的日期改 RFC-3339。量測:探針 12/12、重複 ×5 全同、workspace
**1793/0/3**、conformance **143/143**、genesis **11/11**、
`display_order`/`union_dedupe`/`union_absorption` = 17/14/7 全綠。

**跨版本量測(非破壞性由量測確立,非由推理)**:同一份來源在 v0.7.0 與本版
分別建倉,根 CAID **逐位元組相同**(`…9d99e5b8cc5e146a`);本版讀 v0.7.0 的倉
讀得出,v0.7.0 讀本版的倉**算出同一個根 CAID** 並印出它自己的 Debug 形——
**同一批位元組、兩種呈現、一個身分**。`~%Discovery./identify` 於新舊引擎回同一 CAID。

**驗收方掛的兩筆**:
(1) 交付射程比工單寬一項——工單只點名 `to_nlang`,交付連 `to_string_plain`
一起修。判定為在射程之內(同檔案、同一個收尾、同一個缺陷),但**記為超出而非默認**;
`to_string_plain` 有 64 個呼叫點,絕大多數作用於 `force` 之後的結果。
(2) 交付回報的三個數字有一處對調(17/7/14 實為 17/14/7)。無實質影響,
但驗收不照抄交付的數字,故記。

**一件量到而不宣稱的事**:把 `oo status` 印出的區塊剝殼後在另一個空倉重新
evolve+commit,根 CAID 相同——即**語義往返在本例成立**。但工單只宣稱「可剖析」,
且**造不出反例不等於不存在反例**(相對錨點 `^.` 隨巢狀一起被印出,把最可能的
一類擋掉了),故 REAL_01 §1.3 的自陳缺口照舊保留。

**引擎 v0.12.0 定版(2026-08-08)= W3′-a「矛盾在哪」弧,增量**:top `0328319`
(squash where_the_conflict_is 弧 + oo 0.12.0 bump;故事提交 **"Say where the
conflict is, not where you were typing"**)。squash 後先驗樹逐位元等同 dev
(`21a69299`),再提交。tie-back `6e8beee`。規格同步切 **v0.12.0-draft.1**。

**版號:走 minor,與前一弧的 patch 相反**。W0′/v0.11.1 是符合性(規格一字未改);
本弧**新增 SPEC_10 §2.2.1**,是語義變更,故依 VERSIONING §6「語義變更逐 minor」。

**缺陷**:evolve 撞 ⊥ 時,操作者看到的是
`Conflict at Path(Path { anchor: Bare, segments: ["app"], span: Span { start: 0, end: 3 } })`
——**該次演化所寫的頂層欄位名**,以 Rust 除錯格式印出;而矛盾實際在
`app.db.opts.retries`(四層深、六個葉子中的一個)。互動式階段更少:
`Evolution Conflict: Conflict`,連欄位都沒有。

**偵察三次被實測推翻,全部同一個方向——讀碼讓我把事情想得比實際壞或比實際簡單**:
① 「引擎從來沒算過座標」→ **算了**,`unify_combo` 在回程逐層累積,直接呼
`engine.unify` 量到 `path = Some("p.q.deep")`,丟棄點是 `Value::Bottom(d) => Err(d.cause)`
兩行(`universe.rs:396/495`),`d` 就在手上。② 「完整座標 = `f.key` ＋ `path`」→
**`path` 已是絕對的**,加前綴會印出 `app.app.db…`。③ 「頂層衝突的 `path` 是 `None`」→
**也有值**(`Some("x")`),`None` 在型別上可達而**未能造出**。
⟹ 連同 W0′ 的「沒人讀 integrity」→「讀了但不擋」,**本週共四次**。

**W3′ 同時被拆為 a/b**:「evolve 邊界說得出矛盾在哪」與「提交時報告 ⊥ 座標」
是兩件不同的事。**b 阻塞於 W12** ——〔量〕§4.1.2 的 MUST **不是在被違反,是在等 W12**:
合併型 ⊥ 在 evolve 邊界就被攔(`staged` 從未寫出),明寫的 `_|_` 被射程 MUST NOT
明文排除,並發型需要 commit 重讀 HEAD 而它不重讀(D32)。**驗收方先前把它記為
「現況為不合規」係誤判,已於 STATUS.md 更正。**

**交付**:`Universe::evolve` 的錯誤型別由 `BottomCause` 換成 `BottomDetail`;
`universe.rs:435` 那條路徑的 `unify` 跑在**欄位值**上故 `path` 為相對,交付以
`p == *c || p.starts_with(&format!("{c}."))` 分流絕對化,**不會雙重前綴**
——**那正是驗收方第一版裁定寫錯的那一格**。兩個回報面同形:
`#conflict at app.db.opts.retries`。

**驗收:通過,零代修**(OODP 系列第四次)。探針 9/9;workspace **1781/0/3**
(183 blocks)×5 穩定;conformance **143/143**;genesis **11/11**;
**跨版本為實跑**——v0.11.1 二進位建立的 30 提交倉,交付版讀之 `log` 30 筆、
`gc` 60/60/0 不變。探針完整性以機械法證明(刪 4 行 `#[ignore]` → rustfmt → diff
⟹ IDENTICAL)。

**對抗逼出了工單自己預告的裁定,而責任不在交付**:
`{ "a.b": 1 }` 與 `{ a: { b: 1 } }` 兩個**結構不同**的宇宙給出**同一個座標字串**
`cfg.a.b`。追下去:`cfg."a.b"` **不可解析**、`cfg.a.b` **靜默回 Top**、
`cfg.0` 可導航。⟹ **n/ 的路徑語法沒有「含點或含空白之鍵」的拼法;引號鍵寫得進去、
讀不回來。** 交付印的是唯一可印的東西。已寫成 SPEC_10 §2.2.1 的**自陳缺口**。

**掛帳(非缺陷)**:
1. **路徑語法沒有引號鍵的拼法**,而鍵可以是引號的——寫面與讀面不對稱,**語言層缺口**,歸 SYNTAX。
2. **導航到不存在的巢狀路徑靜默回 `_`**,使「照座標走」不可靠;與 1 合起來才是完整危害。
3. **值的顯示印表機不加引號**(`--observe` 印 `a.b: 2`)而 **`oo fmt` 會加**且
   **round-trip 實測成功** ⟹ **fmt v2 未被違反**,但兩個印表機對同一個鍵給出不同的字。
4. `message` 仍是 Rust Debug(`Atom(Int(1), EffectTag(0), None)`);工單列為加分不列要求,未做。

**引擎 v0.11.1 定版(2026-08-07)= W0′ 弧,引擎 patch**:top `22b1957`(squash
verdict_must_gate 弧 + oo 0.11.1 bump;故事提交 **"What you could not read, you
may not collect"**)。squash 後先驗樹逐位元等同 dev(`80018a6d`),再提交。
tie-back `f0ecb21`。

**版號裁定——本專案第一次真的用到「引擎 patch」位**:本弧規格**一字未改**,
它是 REAL_03 §6.6 三條既有 MUST 的符合性工作。依 VERSIONING §2「引擎 patch =
引擎自己的 bugfix/效能,與規格 patch 無對應義務」,故走 `0.11.0 → 0.11.1`,
規格維持 `v0.11.0-draft.1`。**驗收方原本建議 v0.12.0,係以「使用者可見行為
改變」推理,而本政策的軸是「規格語義有沒有移動」。** 消耗一個 minor 會讓
`oo v0.12.0` 宣稱實作一份不存在的規格 `0.12`——那正是 §6.2 那筆錯的鏡像。
(**按語 2026-08-08**:`0.12` 其後確實成立,但是**另一個理由**——W3′-a 新增了
SPEC_10 §2.2.1。本段記的是 v0.11.1 當時的判斷,該判斷不因此失效。)

**缺陷(§6.6 不合規三處)**:`gc.rs` 的 `mark` 對不可解碼的**可達**物件
`continue`(把它當葉子),而 `run_gc` 取得 `report.integrity` 後從不讀它,照刪。
**論證性量測**:三提交六物件、中間 commit 覆寫為 `not json at all` ⟹
`integrity #object_undecodable: … cannot be decoded` 之後緊接
`removed 3 objects, freed 508123 bytes`、**exit 0**,而 `oo log` 自此走不動。
第二處更靜:把中間 commit 換成**另一個真實 commit 的位元組**(合法 JSON、會被
真的走訪)⟹ 掃掉 2 個、exit 0,而 `caid_mismatch` 在輸出中出現 **0 次**——因為
`storage.rs:209 read_raw_digest` 原樣回傳位元組不重算(對照 `get_value` 有重算)。
第三處是 v0.11.0 的殘帳:`peers::compact` 與 `DiscoveryConfig::write` 用
**可預測的暫存名**(`with_extension("…tmp")`,每個行程都一樣),`oodp.rs` 的
歸屬聲明仍裸寫。

**交付**:`mark` 讀後**重算位址**(先 Value 後 Commit,避免 v0.2.52 的解碼器
誤判)、`#caid_mismatch` 與 `#object_undecodable` 分開記錄且**不跟隨其引用**、
走訪不完整時 `run_gc` **不刪任何東西**並回非零;「不存在」維持續行(§6.6 §9.1)。
三處寫入全部改走唯一實作 `storage::atomic_write`;壓實失敗於呼叫端可見;
追加路徑的表頭寫入結果不再被丟棄。

**驗收:通過,零代修**(OODP 系列第三次)。workspace **1772/0/3**(182 blocks)
×5 穩定、conformance **143/143**、genesis **11/11**、探針 12/12;鄰近套件
`local_gc` 17 / `cas_integrity` 13 / `store_boundary` 20 / `advert_persistence` 19 /
`discovery_trust` 20。**跨版本為實跑**:同一個工作區由交付前二進位建立、交付後
二進位讀之,報告逐字相同。

**探針完整性以機械方式證明,不靠目視**:交付動了探針檔 141 行。把驗收方版本
刪掉 6 行 `#[ignore]` 後 `rustfmt`,與交付版 `diff` ⟹ **IDENTICAL**。141 行全是
`cargo fmt` 換行。**下次沿用此法——「我看過了,只是格式」不是證明。**

**對抗三項**,其中最強者:植入一個不可達孤兒(1 collectable, 21 bytes)**再**
竄改一個可達物件 ⟹ 拒絕、7→7、**孤兒沒被收走**。鐮刀已經舉起來了才被攔下。

**掛帳(非缺陷)**:
1. **代價已量到 2.3×**:`gc --dry-run` 0.45 s → 1.05 s(60 物件 / 8.5 MB;
   基線是只把 `gc.rs` 換回交付前重建的二進位,兩側只差該檔)。**debug build,
   絕對值被放大,release 未量。** 這是重算義務的價錢——**但它被付了兩次**,
   `run_gc` 先 `plan_gc`(走訪一)再自行 `mark`(走訪二),兩趟都重算。
2. **潛在**:`verify_reachable_object` 的 Value 分支若解得成但雜湊不合,
   **直接回 `CaidMismatch`,不再試 Commit 解碼器**。今天安全(P3 全綠為證);
   `Value` 日後多一個寬鬆變體則**每個健康倉庫的 gc 都會拒絕**。P3 是其釘。
3. `compact` 仍只說「失敗了」不說「為什麼」(`.ok()?` 丟掉原因)。
4. **驗收方自陳的形狀缺失**:工單 §3.3 要了 `peers.rs:400` 的表頭修正,
   **而探針沒釘它**,只能以讀碼確認。「工單要了而探針沒釘」是下次該避免的形狀。

**規範空洞盤點(2026-08-07)= 有名字,而引擎沒有的那些**

**起因**:`docs/discussion/029` §4.3 量到 `#semantic_isolation` 在引擎全樹零出現,
而 SPEC_13 §7「視界震盪防禦」是 **MUST**、APP_05 §7.3 還給了逐字的判準
($P_A \sqcap P_B \neq P_\bot$)。用戶的假設是「這是 APP 系列只想了概念、還沒進
REAL 系列」。**盤點的結果部分推翻了這個假設。**

**掃描形狀(三種,前兩種都錯,記下來)**:
* 形狀 1(詞界 token 比對):缺 32 —— **漏抓 CamelCase 變體**,`AlreadyExists`、
  `NoMatchingBranch` 等 5 個被誤判為不存在。
* 形狀 2(去底線後子字串比對):缺 26 —— 反向錯:**把註解裡的提及算成存在**
  (`#branching` 即因此被救回)。同 `~%REPL` 那次的「use vs mention」教訓。
* 形狀 3(字面 `#<code>`,即引擎實際的發出形式,見 `storage.rs:73` 的
  `"#caid_mismatch: …"`):**缺 34**。抽驗 5 個確認零出現;其中 `#incomplete`
  與 `#already_exists` 另有 CamelCase 變體,可能以他形實作 ⟹ **實數 32–34。**

**TAG_REGISTRY 共 73 個,約 45% 在引擎裡沒有對應。** 家族分佈:

| 只出現在 | 個數 |
| :-- | :-- |
| SPEC_ 系列 | 11 |
| **只在 TAG_REGISTRY 自己**(無任何條文要求) | **10** |
| REAL_ 涉入 | 7 |
| **APP_ 涉入** | **4** |
| 其他(ORDER/GUIDE/SYNTAX/COSMOLOGY 混) | 2 |

⟹ **這不是 APP 系列的問題。** APP 涉入的只有 4 個。而最尖的一格是那 10 個
**只存在於 TAG_REGISTRY 自己**的代碼——它們不是「規定了但沒做」,是**取了名字
但從未被規定**。那一格是規格側工作(補條文,或從 TAG_REGISTRY 刪),**不是引擎帳**。

**兩個 APP_05 實例其實是相反的兩種病**:

* **§7.3 視界震盪**:SPEC_13 §7 寫 MUST、§7.3 給判準,而 **APP_05 §8 自己把
  「語義日蝕攻擊的譜防禦協議」列為 Phase 4 實作前待解的理論難題(難度:高)**。
  ⟹ **同一份規格同時要求它、並宣告它尚未被解決。** 所以它**不是純追法弧**:
  開工之前得先裁「它到底是 MUST 還是未解難題」。
* **§7.4 幾何蒸發**:**實質上已被 v0.2.53 本地 GC 弧兌現,而全程沒有人引用它。**
  §7.4 要求「遺忘不等於刪除——節點可丟棄本地副本,但**必須保留 CAID 字串本身
  及其因果鏈指標**」,而該弧明白接受的代價正是「`oo log` 能指名 store 不再持有
  的內容」。兩者是同一條。

⟹ **真正缺的不是實作,是一張說「APP/SPEC 的哪一條由誰兌現、兌現在哪」的表。**
§7.3 與 §7.4 今天在同一份文件裡、同樣沒被追蹤,而一個是零實作、一個是早就做完了。

**掛帳(本次不修)**:
1. `#semantic_isolation` + 視界震盪:規範性、零實作;**前置是解 APP_05 §8 的自相矛盾**。
2. 34 個代碼的逐項分診:併入「引擎測項整理」那條,或另開。
3. 那 10 個無家代碼:**規格側**,不入引擎佇列。

**引擎 v0.11.0 定版(2026-08-06)= 原子寫入弧,增量**:top `86b1bc2`(squash
atomic_writes 弧 + oo 0.11.0 bump;故事提交 **"A write must not leave a half
file"**)。squash 後先驗樹逐位元等同 dev(`f613c551`),再提交。
**缺陷**:所有耐久寫入皆為 `fs::write`(O_TRUNC 後寫),並行讀者看得到半截檔;
實測 94 KB staged、60 次 evolve、連續解析讀者 ⟹ **63,769 次讀取中 12 次解析失敗
(每次寫入 0.2 次)**。`storage.rs` 全檔 `rename`/`create_new` 命中數為 0。
**交付**:`storage::atomic_write` — 同目錄 temp + `fsync` + `rename`;
接上 staged / pin_pending / effect_pending / abandoned / HEAD / CAS 物件 /
`architects.json` / `.oo/format`。順帶消掉 `write_object` 的 check-then-write
TOCTOU(`rename` 原子冪等)。
**探針不靠競態**:先量了競態紅(0.02%/讀取)並否決——**紅在機率上的閘教讀者去重跑
而不是去看**;改用 **inode 簽名**(就地 rewrite 重用 inode,rename 每次換一個),
基線每趟必紅、交付後每趟必綠。
**一件代修** `2d301ee`:**P1 對它守的實作是瞎的**——交付把臨時檔命名為
`.partial-*`,而 P1 篩的是含 `tmp` 的名字;植入兩個洩漏檔(一個在 `.oo/`、
**一個在物件分片內**)舊篩法一個都沒抓到,而分片內那個正是 `local_gc` 的
`store_map` 會算成幻影物件者。**交付從未動探針,它只是選了一個釘看不見的名字。**
修法改為釘性質:分片內用精確規則(62 個小寫十六進位字元),平面層維持啟發式並明說。
**驗收**:workspace **1760/0/3**(181 blocks)、conformance **143/143**、
genesis **11/11**、arc suite 8/8 ×3 穩定;`local_gc` 17 / `advert_persistence` 19 /
`history_ops` 15 / `store_boundary` 20 全綠;殘留 scratch 目錄 0。
規格同步切 **v0.11.0-draft.1**。

**符合性量測(v0.11.0)**:
* **競態,交付樹三趟**:約 16 萬次讀取,**解析失敗 0、檔案不存在 0**。
  後者是必要的:**新 inode 是必要不是充分**——delete-and-recreate 也會換 inode,
  只是把「截斷窗口」換成「不存在窗口」,而只計解析失敗會讓它讀起來像乾淨通過。
* **跨版本為〔讀〕不是〔量〕**:每個呼叫點皆 `fs::write(p, X)` → `atomic_write(p, X)`,
  X 完全不變、無任何序列化改動 ⟹ 位元組依構造相同。未建舊二進位實跑,此處明記。
* **物件撕裂量測未做**:物件與 staged 共用同一個 `atomic_write`,機制已由 staged
  三趟證實。說出來比默默跳過好。
* **工單漏列兩處(非交付失誤)**:`peers.rs:452` 的 `.oo/peers/directory` 壓實
  已有手寫 temp+rename **但無 `fsync`** 且 `.ok()?` 吞錯誤;`oodp.rs:639` 的
  `~/.oo/nodes/<hash>.affiliation` 仍是裸 `fs::write`。
  **漏的成因**:工單的路徑表由 grep `join(".oo")` 建出,結構上看不見用別種方式
  構造路徑的寫入(`peers.rs` 走常數、`oodp.rs` 從 `node_key_path` 衍生)。
  ⟹ **「掃描不得截斷」不夠——掃描的形狀也決定了它看得見什麼。**

**引擎 v0.10.0 定版(2026-07-31)= 在席是誰弧,增量**:top `b094fdd`(squash
seat_order 弧 + oo 0.10.0 bump;故事提交 **"Arrival order is a fact about you,
not a fact about them"**)。squash 後先驗樹逐位元等同 dev(`15f5f308`),再提交;
候選重測 workspace **1752/0/3**(180 個 result block)、conformance **143/143**、
genesis **11/11**;條件閘一次成功;tag 後重建 `oo --version` = `oo v0.10.0` ✓、
`git describe --exact-match` = `v0.10.0` ✓;**首次跨十位數,已驗 `sort -V` 下
`v0.8.0 < v0.9.0 < v0.10.0`**。dev tie-back `b88321f`。規格同步切
**v0.10.0-draft.1**。

**符合性量測(v0.10.0)**:
* **加性之關鍵量測**:以 v0.9.0 引擎開啟本版寫下的耐久目錄 ⟹
  `loaded 2 records, skipped 0 damaged, 0 unverifiable`,且該引擎跑完後檔案
  **逐位元不變**。新增 `admission_seq` 是新鍵而非改用途——`received_at` 若由秒
  改毫秒,舊引擎會把毫秒讀成秒。
* 線上互通對 v0.9.0 四案例(含新→新 / 舊→舊兩控制)全 `#success`。
* 對抗四項:廣告自帶 `admission_seq` → **`rejected` 且未存入**(線上不可達);
  偽造 `0` → 偷到席位;偽造 `u64::MAX` → 失去席位;**字串 / 負數 / 浮點 /
  `null` 全部退回 `0` ⟹ 全部偷到席位**。前述路徑需能寫 `.oo/` 之非語言層行程
  (語言層由 SPEC_08 §6.3 之 component-exact `.oo` 路徑閘擋住),屬 §6.3.3 已排除
  之對手;**但退回值本身選錯方向**,故新增 REAL_02 §5.1.2「缺席與不可解析不是
  同一件事」之 MUST。**引擎側未改**——該缺口是工單未指定者,非交付失誤,留待後續弧。

**驗收代修**:`advert_persistence` R5 自行讀檔套用「有記載的載入序」再與引擎比對,
而本弧替換了那個順序 ⟹ 突發平手時兩者不一致,**獨立重跑八次掛三次(37%)**,
而交付當次與全 workspace 那次**都恰好是綠的**。模型已更新為 `received_at` 再
`admission_seq`(該鍵對本引擎寫下的記錄唯一,故第三鍵不可達、刻意不模擬),
修後八次全綠。代修 `dev bb8b64c`。

> **這一件只有「獨立重跑未動的套件」+「重複跑」兩項驗收同時做才抓得到。**
> 少任何一項都會通過。

**框架更正**:我原本把「交付動了路由表重播序」記為超出範圍。讀 §5.1.2 後更正——
該條 MUST 已經寫著「重放即複現之」,而同秒平手時那句話為假,故交付所做的是**讓一條
既有的 MUST 真的成立**,規格因此改為補足 §5.1.2 而非新設條款。

**引擎 v0.9.0 定版(2026-07-31)= 自動准入與其上限弧,增量**:top `1e719e0`
(squash 自動准入弧 + oo 0.9.0 bump;故事提交 **"You say yes to an operator, not
to each of their machines"**)。squash 後先驗樹逐位元等同 dev(`dbe2ca67`),再
提交;候選重測 workspace **1743/0/3**(179 個 result block)、conformance
**143/143**、genesis **11/11**;條件閘一次成功;tag 後重建 `oo --version`
= `oo v0.9.0` ✓、`git describe --exact-match` = `v0.9.0` ✓。dev tie-back
`87d5d25`。規格同步切 **v0.9.0-draft.1**。

**符合性量測(v0.9.0)**:
* 跨版本互通,對 v0.8.0 六案例:控制 新→新 / 舊→舊、無聲明 舊→新 / 新→舊、
  **鑄過歸屬聲明之新客戶端 → v0.8.0 節點**——**全部 `#success`**。本弧不動線上
  位元組,增量確認。
* 對抗五項:**真實根簽章但發給另一個 `node_id`**(載荷會算)→ 攻擊者未被撥打
  而同場控制被撥打;`observed_host` 由收方導出,廣告者唯一輸入為簽章內之
  `listen_port` ⟹ 只能把你指向他自己;`ttl: 0` 之直接有根廣告**被准入**
  (⟹ REAL_02 §4.2.6.2 新裁定);同節點換埠重廣告正確替換舊來源;聲明於兩次
  取物之間過期後不再被撥號。
* 自動來源上限 **3**,與手動 `./connect` 來源分開計數。

**驗收代修(重驗發現)**:本弧最初回報「驗收通過」,其所列數字經獨立重跑**全部
屬實**,但推論不成立——**九支紅裡六支在交付存在之前就是綠的**。r3–r8 只斷言
一個不存在(「這筆記錄沒有成為自動來源」),而開弧基線沒有任何記錄會成為自動
來源,故一個**完全不做准入**的引擎即可滿足;經重建交付前之樹(`9db92bf`)逐支
實測確認(r3–r8 綠,僅 r1/r2/r9 紅)。探針之區段註解自陳 c0/c1 應為該守衛,但
**它們是獨立測試,各自建自己的 fixture**——另一個行程裡的控制證明不了這一次
執行裡機制是活的。六支已各自補上**同場的合格來源**並要求它被撥打;補強後
交付前之樹**九支全紅**、交付樹 **11/11 且五次穩定**。代修 `dev c9ed482`。

> **順帶量到一個偶發**:補強後的存在檢查五次掛一次。成因不是隨機性——取物階梯
> **一命中就 return**,而自動來源由**迭代 `HashMap`** 重建 ⟹ 兩個合格來源時造訪
> 順序任意。已改以「沒有來源能滿足的 CAID」強迫掃描走完。**該順序問題本身已
> 入規格為 REAL_02 §4.2.6.3 之待決**:重建不是准入,故「保留在席者」跨重啟沒有
> 定義。

**引擎 v0.8.0 定版(2026-07-31)= 直接觀察來源性弧,增量**:top `5a030f3`
(故事提交 **"A receiver can tell presence from hearsay"**),tag `v0.8.0`,dev
 tie-back `f15558c`。候選與定版閘:`cargo fmt --all -- --check` 綠、workspace
**1732/0/3**(178 result blocks)、直接來源性 **11/11**、既有 owner suites
全綠、conformance **143/143**、genesis **11/11**;tag 後清除建物重建,
`oo --version` = `oo v0.8.0` ✓、`git describe --exact-match` = `v0.8.0` ✓。
本弧只新增 receiver-local `direct`/`relayed`/`unknown` 觀測半邊及其耐久
合併語義;**fmt v2、`.oo/format 1`、CAID、線上位元與取物來源政策不變**。

**規格 v0.8.0-draft.1 定版(2026-07-31)**:spec top `90f1440`(故事提交
**"A host you heard about is not a host you saw"**),tag
`v0.8.0-draft.1`,local tie-back `0497d7b`。以上 exact release hashes 在
引擎與規格各自 tag、tie-back 完成後補入;規格本版只關閉來源性語義,不包含
automatic admission、hard cap 或任何新的撥號政策。

**引擎 v0.7.1 定版(2026-07-31)= 全 Rust 工作區 rustfmt 正規化,引擎 patch**:
格式提交 `2d6bde2`,bump `107c251`,top `13d0899`(故事提交 **"Formatting debt
is paid once or charged to every change"**),dev tie-back `62e6cd5`。固定工具鏈
rustfmt **1.9.0-stable**(`31fca3adb2`,rustc/cargo 1.96.1);216 個 Rust 檔之
機械轉換 `+20,039/-8,502`,無非 Rust 原始碼。實際 staged tree 與獨立 clean archive
經同版 formatter 所得 tree **逐位元同為 `224da115`**;bump 後 top/dev tree 同為
`b8e3eb2`。候選與定版閘:`cargo fmt --all -- --check` 綠、workspace
**1721/0/3**(177 suites)、conformance **143/143**、genesis **11/11**;tag 後清除
建物重建,`oo --version` = `oo v0.7.1` ✓、`git describe --exact-match` =
`v0.7.1` ✓。僅排版與引擎 patch 版號移動,無規格、語言、CAID、線上格式或引擎判定
變更;依 VERSIONING §2 引擎 patch 位自有,規格維持 **v0.7.0-draft.1**。

**引擎 v0.7.0 定版(2026-07-31)= 歸屬信任根弧,增量**:top `b28d353`
(squash 信任根弧 + oo 0.7.0 bump;故事提交 **"A public key does not say what
question it answers"**)。squash 後先驗樹逐位元等同 dev(`25b34d0`),再提交;
候選重測 workspace **1721/0/3**(177 suites)、conformance **143/143**、genesis
**11/11**;條件閘一次成功;tag 後清除 oo 建物重建,`oo --version` = `oo v0.7.0`
✓、`git describe --exact-match` = `v0.7.0` ✓。dev tie-back `02e8260`。規格同步
切 **v0.7.0-draft.1**。本弧為**增量**,故依 VERSIONING §5/§6 走 minor;
不重啟 90 天時鐘。

**歸屬信任根弧結案(2026-07-31,一件代修)**:工單+校準探針 tools dev
`1f39e64`,交付 `820ddb4`,驗收代修 `6891c02`。引擎新增工作區局部
`.oo/discovery.n` 之 `affiliation_roots`,以閉合 n/ 資料載入(不求值),並提供
`oo node trust list|add|remove`;缺席為空,存在但讀不懂則具名失敗。此弧**只建立
信任根而不消費**:新增 Rust 行之靜態掃描對 `peers.insert`/advert 寫入/TCP connect/
routing 建構/身分呼叫皆 **0 命中**。

**一件代修=「閉合」仍留四個別名,且物理缺席仍有一個別名**:交付版直接量測
空檔、純空白、tuple 代 list、引號欄名皆 exit 0;另 `Path::exists()` 將一個
**實際存在但目標缺席的符號連結**壓成「檔案缺席」。修法為只收裸
`affiliation_roots` + list,存在檔必有該欄,並以 `symlink_metadata` 先判目錄項、
解析後必為一般檔案。兩支驗收探針入永久套件。交付另對 legacy `lib.rs`/`main.rs`
全檔 rustfmt,使三處接線膨脹成 2,879 行 diff;驗收還原既有格式後重施語義接線,
此為純度整治,非第二件行為代修。

**符合性量測(v0.7.0)**:
* discovery_trust **20/20**(交付 18 + 驗收 2)、workspace **1721/0/3**
  (177 suites)、conformance **143/143**、genesis **11/11**。
* **工作區作用域**:同 HOME 兩工作區,A 新增根後 B 仍為空且不造檔。
* **跨版本**:v0.6.0 引擎開啟含有效 `discovery.n` 之新工作區 exit 0(未知可選檔
  被忽略);新引擎開啟無該檔之舊工作區 exit 0、列出空集合且不造檔。
* **耐久成本**:1 root **95 B**;100 roots **7,223 B**。兩者皆字典序,成功後
  `discovery.n.tmp` 缺席。信任管理前後物件數與 `.oo/format` 逐位元不動,亦不鑄
  操作者/節點金鑰、不建 `.oo/peers/`。
* 本弧為**增量**:所有既有工作區走「缺席=空集合」且行為不變;無線上格式、CAID、
  語言語義或網路政策變更。依 VERSIONING §5/§6,切版時應走下一個 minor。

**引擎 v0.6.0 定版(2026-07-30)= 撥號需要同意弧,破壞性(Layer 1)條目 #8**:
top `a5ec63b`(squash 同意閘弧 + oo 0.6.0 bump;故事提交 **"A sentence that
describes an intention is not a gate"**)。squash 後先驗樹逐位元等同 dev
(`12639df`),再提交;候選重測 workspace **1701/0/3**、conformance
**143/143**、genesis **11/11**;條件閘一次成功;tag 後重建 `oo --version`
= `oo v0.6.0` ✓、`git describe --exact-match` = `v0.6.0` ✓。dev tie-back
`7714977`。規格同步切 **v0.6.0-draft.1**。**90 天時鐘自本日重啟**(距條目 #7
僅一日;那是深水期的正常代價,非疏失)。

**符合性量測(v0.6.0)**:
* **能力語義四例**(直接量測,非由套件轉綠推論):無旗標 → `⊥
  #privileged_required` 且訊息指名 `connect requires --grant connect
  (privilege.connect capability)`;`--grant connect` → `#true`;
  `--privileged` → `#true`(全授權涵蓋,與其文件意義一致);
  **`--grant pin` → 拒絕** ⟹ SPEC_08 §6.1.4「出示某個能力不等於出示該能力」
  被遵守。
* **閘先於效果**:被拒之 `./connect` + `./fetch` 耗時 **0.046 秒**(×3),與
  **完全無來源的 0.040 秒**同量級;帶授權之控制組 **5.05 秒** ⟹ 拒絕確實發生
  在連線嘗試之前,而非僅低於門檻。此即 §4.2.6.1「判定法」所要求者。
* **破壞面之計數**:全樹呼叫 `~%Discovery./connect` 者共 **6 個探針套件 + 2 支
  `tests/pending/`**;其中遠端形式 3 個套件需加授權(`node_identity`、
  `peer_fetch_verification`、`oodp_packet_format`),`wire_says_why` 本就使用
  `--privileged` 故不需改,`store_boundary` 與 `universe_determinism` 為本地
  形式故不受影響。**conformance 語料零命中** ⟹ 無任何符合性向量需要 CLI 旗標。
* 線上協定未動,故跨版本互通不受本弧影響(破壞面在**語言面**)。

**引擎 v0.5.0 定版(2026-07-30)= 哪八個弧,增量**:top `6a616f5`(squash
`#discover` 抽樣弧 + oo 0.5.0 bump;故事提交 **"The same question does not
have to get the same answer"**)。squash 後先驗樹逐位元等同 dev(`3e159d3`),
再提交;候選重測 workspace **1692/0/3**、conformance **143/143**、genesis
**11/11**;tag 後重建 `oo --version` = `oo v0.5.0` ✓、`git describe
--exact-match` = `v0.5.0` ✓。dev tie-back `160eac4`。規格同步切
**v0.5.0-draft.1**。**增量,故依 VERSIONING §5/§6 走 minor**(第二次照政策走)。

**符合性量測(v0.5.0)**:
* **均勻性**(N=20,k=8,4000 次查詢,期望 0.400,3σ = ±0.0232):
  min **0.3845** / mean **0.4000** / max **0.4185**,**全數在 3σ 內**;
  從未出現者 **0**。**出現在第 0 位的相異對等點 20/20** ⟹ 為整列洗牌,
  非只洗尾巴(後者會通過 R1/R2 而仍給攻擊者便宜)。
* **列舉成本**:20 筆目錄於 **8 次查詢、0.03 秒**內被完整列出(修訂前需等
  對方重啟)。此為 §4.3.5.1 所記之誠實代價,已裁定接受。
* **延遲**:3.36 ms/query(4000 次量測),絕大部分為 TCP 與行程成本。
* **跨版本**:新/舊客戶端 × 新/舊節點四組合,`advertise` 全 `#success`、
  `discover` 全回 peers。線上形狀未動,增量確認。
* **重跑穩定性**:該套件連續五次 11/11。

**候選重測出現一次未能重現的失敗,誠實記錄**:一次工作區執行回報`advert_persistence` 套件 **17 通過 / 2 失敗**,
其後約 **70 次**嘗試全綠(該套件單獨 26 次、工作區 16 次、六套件併發 18 次、
強制冷重建 2 次)。**套件由算術指認**:`cargo test` 逐個二進位執行且失敗即停,
該二進位之前的累計為 1293,而 1293 + 17 = 1310 恰為該次回報之數。
**最顯然的假設(逾時)已被量測推翻**:等 150 行 log 實測 **761 µs**、節點啟動
實測 **100 ms**,而預算皆為 4 秒——差三個數量級。**已修的是會遮住它的東西**:
`peers_writes` 逾時後原本靜默 fall-through 並以不完整的 log 計算位元組總數
(於是逾時會偽裝成關於位元組的斷言失敗),現改為斷言且預算 60 秒;`serve` 的
panic 亦報出實際等待時間。**成因不明,且記為不明。**

**引擎 v0.4.0 定版(2026-07-30)= 歸屬聲明弧,增量**:top `2f48a8c`(squash
歸屬聲明弧 + oo 0.4.0 bump;故事提交 **"An operator can say which machines are
theirs, and cannot say it for long"**)。squash 後先驗樹逐位元等同 dev
(`669e1347`),再提交;候選重測 workspace **1681/0/3**、conformance
**143/143**、genesis **11/11**;條件閘一次成功;tag 後重建 `oo --version`
= `oo v0.4.0` ✓、`git describe --exact-match` = `v0.4.0` ✓。dev tie-back
`ea352d8`。規格同步切 **v0.4.0-draft.1**。

**版號依據**:本弧為**增量**(新增可選線上欄位與新章節,向後相容)。依
`meta/VERSIONING.md` §5,`編輯性` 才是規格 patch 的全部內容,`增量` 與
`破壞性` 同走 minor(§6「語義變更逐 minor」)⟹ `0.3` → `0.4`。**這是
§6.2 修正之後第一次照政策走的切版**;v0.2.x 期間之所以停號,正是因為當時
把這類變更塞進了 patch 位。

**符合性量測(v0.4.0)**:
* 跨版本互通,六案例:控制 新→新 / 舊→舊、無聲明 舊→新 / 新→舊、
  **帶聲明之新客戶端 → v0.3.0 節點** ——**全部 `#success`**,增量確認。
* 對抗批次 12 項(字串/列表型 `affiliation`、缺欄、`expires:-1`、
  `expires:i64::MAX`、非 hex 金鑰、**真簽章配錯操作者金鑰**、4 KiB 金鑰、
  巢狀 6 層、重複欄位鍵、30 KiB 填充):11 項 `#success`(REAL_02 §4.2.8
  「只能加不能減」成立),1 項 `#rejected` 係解析器拒重複欄位鍵之既有行為。
  好聲明之操作者金鑰於 `oo node peers` 出現**恰好一次**,偽造者從未被報告。
* 耐久對等目錄,150 則廣告:帶聲明 **172,091 B** / 不帶 **131,777 B**
  = **+268.8 B 每則(+30.6%)**。(REAL_02 §5.1.2 之耐久格式未動——已驗證
  之操作者為衍生物,依該節原則於載入時重算而不落盤。)
* `MAX_DISCOVER_PEERS = 8` 仍先於 64 KiB 回應預算綁定。

**引擎 v0.3.0 定版(2026-07-29)= 破壞性(Layer 1)條目 #7,並修正版號政策之違反**:
top `7b8a175`(squash「x 的 CAID 就是 x 的 CAID」弧 + oo 0.3.0 bump;故事提交
**"The CAID of x is the CAID of x"**)。squash 後先驗樹逐位元等同 dev(`00f95684`)
再重測:workspace **1661/0/3**、conformance 143/143、genesis 11/11、
caid_of_the_argument **12/12**、網路套件**連跑兩輪皆綠**。條件閘一次成功;
`oo --version` = **`oo v0.3.0`** ✓。dev tie-back **`8a8238e`**。

**為何是 0.3.0 而非 0.2.56**:見 `meta/VERSIONING.md` §6.2。引擎與規格共用
`major.minor` 是一個**宣稱**,而 `oo v0.2.55` 宣稱它實作規格 `0.2.x`——它不是。
規格 `v0.2.0` 之後累積 **334 個提交**、含 **7 筆破壞性條目**,全在未發布分支上,
而版號一路宣稱對齊。**成因非疏忽**:規格 patch 位按 §2 只裝編輯性修訂,故那些語義
變更**沒有任何位置可以承接**,於是就地累積成一句愈來愈大的假話。規格同步出
**`v0.3.0-draft.1`**(§3 公開徵求意見草案),委員會錨點自 v0.5.0 改 **v0.500.0**。

**零驗收代修**。**特別閘held住**:四個透過 `oo eval ~%Discovery./identify` 簽章的
探針套件**一行未編輯即全綠**——那就是「語言面與協定面一起移動」被量測而非被宣稱的樣子。
交付另自行找到工單未點名之洞(柯里化的部分施用會使 `%arg` 進入使用者可見的部分態射,
已排除),並將約定收進單一 `value::whole_argument()`。

**破壞性雙向實測**:v0.2.55 客戶端 → 新節點、新客戶端 → v0.2.55 節點,皆
`#rejected` / `%reason: #bad_signature`;**控制**(新→新)`#success`。**破壞在線上
是看得懂的**,因為前一弧剛把 `%reason` 開放給所有非成功狀態——一版之前它會是不透明的
`#conflict`。

**開弧前偵察兩發**:(1) print→parse→eval **是恆等的**(18 形狀 17 個 CAID 不動)⟹
不一致全部來自引數包;(2) **天真解包已出貨且正在丟資料**——`engine.save` 無條件取槽 0,
`./identify_and_store (1, 2)` **存入 `1` 並回傳 `1` 的位址**,`oo inspect` 印出 `1`。
**儲存確認它存了一個它沒有存的東西。**

**引擎 v0.2.55 定版(2026-07-29)=增量**:top `55ae9b2`(squash「線上說得出為什麼」弧
+ oo 0.2.55 bump;故事提交 **"A node newer than you is not a node that has been corrupted"**)。
bump+lock `dev` 見 log。squash 後先驗樹逐位元等同 dev(兩側 `HEAD^{tree}` = `65a990db`)
再重測:workspace **1649/0/3**、conformance **143/143**、genesis **11/11**、
wire_says_why **16/16**、advertise_wire 19/19、oodp_packet_format 13/13、
discover_index 17/17、advert_persistence 19/19、kademlia 17/17、local_gc 17/17
(**網路套件連跑兩輪皆綠**)。條件閘一次成功;重建 `oo --version` = **`oo v0.2.55`** ✓
且 `git describe --exact-match` 相符。dev tie-back **`57b949d`**。spec closure `local 07e8fcb`。

**分類=增量**之依據(實測):今日客戶端把 `#not_implemented` 與 `#conflict` 坍縮為同一結果,
故舊客戶端對新節點**行為完全不變**——持有→值;損壞→指控**且該指控為真**;缺席→
`⊥ #conflict`,而**舊客戶端對舊節點得到完全相同的結果**(該瑕疵屬 v0.2.54 自身,本弧已對
新客戶端修為 `#missing_key`)。`%reason` 是舊客戶端忽略的欄位。

**零驗收代修**。交付移除八個 `#[ignore]` 且探針檔零新增;預定改變那支釘改動最小並附出處。

**符合性觀測(2026-07-29)**:七格狀態/理由矩陣全可分,`#success` **不帶** `%reason`;
`find_node` 壞 target 回 `#malformed` 而 `discover` 回 `#unparseable_caid`(前者之 target
非 CAID)。客戶端對抗五格:**來自未來的未知 reason 判為拒絕而非指控**;無 `#` 前綴之
reason 仍被認出;`#not_found` 上的胡亂 reason 不劫持狀態。`bn_serial` 對每個
`Value::Bottom` 只寫 `0xFE` 並**丟棄因由**,故三個新 `BottomCause` 不可能移動任何 CAID。

**切版過程一件事故並修復(候選重測抓到,且在本弧未觸及之套件)**:kademlia fixture 的
「抽到覆蓋 6 個桶為止」迴圈,其上限為 `n * 10`——**而覆蓋 6 個桶所需的抽樣數與 n 無關**。
最小的 fixture 要 10 個對等點,上限遂為 100。模擬 200,000 次:**中位數 37、p99 149、
p99.9 218、p99.99 295、最大 411;cap=100 失敗率 5.3%,cap≥1000 於 20 萬次中為 0**。
5% 正是該套件偶發的頻率,且**只在最小的 fixture 上發作**,故驗收時未現、候選連跑全部
套件時才現。上限已與 n 解耦並設於實測長尾之外;十二次連續乾淨。

> **教訓比「抽到滿足性質為止」更窄**——那一半 kademlia 弧本來就做對了。新的一句是:
> **當你把「對抽樣結果的斷言」換成一個迴圈,那個迴圈的上限是一個新的數字,它需要自己的量測。**

**掛帳(本弧論旨少掉的一格,已記未修)**:對端回 `#success` 卻無 `%result`,仍被記成完整性
指控並收斂為 `⊥ #caid_mismatch`。一個把載荷搬到別處的**更新版節點**會正好落在這裡。未修之
理由是「什麼算格式錯誤的**回應**(相對於請求)」需要一條工單從未做出的裁定。

**引擎 v0.2.54 定版(2026-07-29)=增量**:top `70f9843`(squash 耐久對等目錄弧 +
oo 0.2.54 bump;故事提交 **"An observation cannot travel, a signature can"**)。
bump+lock `dev 07ebcf4`。squash 後先驗樹逐位元等同 dev(兩側 `HEAD^{tree}` = `00c3c685`)
再重測:workspace **1633/0/3**、conformance **143/143**、genesis **11/11**、
advert_persistence **19/0/0**、kademlia 17/17、discover_index 17/17、local_gc 17/17、
advertise_wire 19/19。條件閘一次成功;`touch build.rs` 重建後 `oo --version` =
**`oo v0.2.54`** ✓ 無髒尾且 `git describe --exact-match` 相符。dev tie-back **`7895021`**。
spec closure `local 941035f`。

**分類=增量**之依據:根不動;`.oo/peers/` 對舊引擎只是一個它不讀的檔案——**實測**
v0.2.53 在帶該目錄的倉庫上演化並提交成功,本版讀回該 commit 且目錄仍載入。

**一件驗收代修**(`dev dd7fa3c`)=**載入器一則簽章都沒驗**。實測:改掉儲存記錄中簽章的
16 個十六進位字元、重啟 ⟹ 節點回報「載入 1 筆、跳過 0 筆」**並將其轉發**。修法為把檢查
移至引擎建構之後(`peers::verify_loaded`),走與轉發記錄同一道階梯。已入規格
(REAL_02 §5.1.2 / SPEC_15 §7.1)。

**符合性觀測(2026-07-29)**:150 則廣告 **131,568 位元組 / 0 次壓實 / 877 B 每筆**,
對照被撤銷之全檔重寫設計同樣 150 則的 **14,380,000 位元組**(**109×**)。壓實另測
(50 行 / 10 活):**3 次、重寫 36,627 B、檔案 20,635 B**。A/B @ v0.2.53 = **8 綠 11 紅**
(校準 10 紅 + P8 代修守衛)。

**切版過程一件事故並修復(候選重測抓到)**:第一次 squash 之故事提交建於一棵會偶發失敗的
樹上——R5 的反事實用 `self_id = 全零`,而**全零在一半的情況下與正確 self_id 不可區分**
(桶 0 在 self=X 下是「最高位與 X 不同者」,在 self=0 下是「最高位為 1 者」;X 最高位為 0
時二者同集,溢出丟棄亦同)。故 **dev 上十次全綠、候選上失敗**。已改用「真 self_id 最高位
翻轉」為反事實(其桶 0 為正確者之補集,兩半皆溢出故存活集不可能重合),target 取自兩存活
集之對稱差;**十次連續乾淨**。top 之故事提交已重做於修正後之樹(舊 `c3f9167` 廢棄,未 tag)。

> **此事本身是一項發現,已寫入交付紀錄與 tag**:一個帶著**未種下之全零 self_id** 出貨的
> 引擎,在**一半的節點上**與正確實作行為完全相同——這正是該類缺陷得以存活的機制,
> 也正是探針不得依賴當次抽樣的理由。

**引擎 v0.2.53 定版(2026-07-29)=增量**:top `7a5ba30`(squash 本地 GC + 儲存格式
版本弧 + oo 0.2.53 bump;故事提交 **"Forgetting is a privileged act, and stays one"**)。
bump+lock `dev 878614b`。候選重測(squash 後、tag 前,樹與 dev 逐位元相同——
`git rev-parse HEAD^{tree}` 兩側皆 `3302531e`):workspace **1614/0/3**、
conformance **143/143**、genesis **11/11**、local_gc **17/17**、kademlia **17/17**。
條件閘 `[repo=nlang-tools]&&[branch=top]` 一次成功;`touch build.rs` 重建後
`oo --version` = **`oo v0.2.53`** ✓ 無髒尾且 `git describe --exact-match` 相符。
dev tie-back **`32f7352`**,`git diff --stat top dev` 空。spec closure `local a3385a2`。

**分類=增量**之依據:根不動;`oo gc` 為新子命令,v0.2.52 及更早無任何客戶端能依賴
其行為;`.oo/format` 對 v0.2.52 是一個它不讀的檔案——**實測** v0.2.52 引擎打得開一個
已 GC 且帶有 `.oo/format` 的倉庫,並能讀取、演化、提交,本版再讀回。

**零代修**(OODP 系列以來首次)。驗收採**行為驗證**而非可達性對可達性:探針的走訪器
與引擎的走訪器可能共用盲點,兩者相比不會察覺(此顧慮當場兌現,見下)。實測
**11 → 4 物件、釋出 1,681,325 位元組**,而現存歷史中每個 commit 仍讀得回、值仍取得回、
宇宙仍能演化並提交。A/B 對 v0.2.52 以交付方的探針檔重跑:**9 紅 8 綠**,與校準一致
(探針未被削弱)。

**驗收方自曝兩事**(皆為我寫的東西):

1. 校準紀錄稱 R12「今日平凡通過」為**假**——它在 v0.2.52 是紅的,原因與 GC 無關。
   CAS 同時裝值與 Commit,而 `oo inspect` 假設全是值,於是對**引擎自己剛寫下的
   Commit** 回 `#object_undecodable … (integrity unknown)`。交付順手修好;我另驗
   該修法未吞掉真損壞(擾動物件仍 `#object_undecodable`、竄改物件仍 `#caid_mismatch`)。
   裁決已入 REAL_03 §6.6「裁決必須為真」。
2. 工單稱「預定改變的釘:無」為**假**——本弧宣告 `.oo/format`,而 kademlia P4 是
   `.oo/` 耐久檔的允許清單,必須改(交付確實改了,最小且附註)。**那正是 v0.2.51
   工單犯過、v0.2.52 工單專為避免而寫的錯**。把教訓寫下來並未阻止我在一弧之後重犯,
   故改為機械檢查:**一弧新增耐久檔或新 op 時,grep 既有的釘,找出誰在斷言它不存在**。

**探針設計新規**(本弧掙來):全集掃描型探針**首位須放 control**。本檔的
`reachable_before_any_squash_is_everything` 當場逮到驗收方自己的可達性走訪器把整個
倉庫報成不可達(未處理以位元組陣列儲存的 digest)。走訪器靜默失效時,**每一支紅線都會
靠「刪掉全部」而通過**——以紅線開頭的全集掃描量到的是零。

**引擎 v0.2.52 定版(2026-07-28)=增量**:top `1ccce5e`(squash Kademlia 路由表弧
+ oo 0.2.52 bump;故事提交 **"A table that can be held accountable"**)。bump+lock `dev 148ad5d`。
候選重測:workspace **1597/0/3**、conformance **143/143**、genesis **11/11**、
kademlia **17/17**、discover_index 17/17、advertise_wire 19/19、oodp 13/13、
peer_fetch 12/12、node_identity 13/13。條件閘一次成功 `GATE OK: head=1ccce5e`;
tag 後重建 `oo --version` = **`oo v0.2.52`** ✓ 無髒尾且 `git describe --exact-match` 相符。
dev tie-back **`6b863c3`**,`git diff --stat dev top` 空。spec closure `local 334e565`。

**分類=增量**之依據:根不動(P3 於填滿並查詢過路由表的節點上實測相等);`#find_node`
對 v0.2.51 是**未知 op**,故此前無客戶端能依賴其行為(實測該版回 `#conflict`,新客戶端
乾淨處理);廣告雙向 `#success`。

**符合性觀測(2026-07-28)**:滿載 `#find_node` 回應實測 **20 筆 / 10,347 位元組**,
對 87 位元組之請求為 **118.9×**——在 REAL_02 §4.4.2 的 64 KiB 預算之內,約為 `#discover`
之四倍(k=20 對上限 8)。磨鑰匙成本實測 **0.280 ms/key**,佔滿桶 8 的 20 個槽位需
**10,928 把鑰匙 / 3.0 秒**(SPEC_15 §7.1 之表由此而來)。

**一件驗收代修**(`dev 54c07ec`)=交付將路由表與廣告目錄持久化至 `.oo/oodp_index.json`
(每受理一則廣告重寫全檔:150 則 → 索引 185,854 B、累計寫入 **14.38 MB**、77×、O(N²);
且跨行程存活)。**根因為工作單自相矛盾**(禁持久化 + 指定另一行程的 CLI 當唯一觀測面)。
已撤;觀測改讀 serve 自身日誌行。**副作用**:記憶體內表使「先到者鎖死某桶」止於重啟,
該緩解將於耐久狀態落地時消失。

**引擎 v0.2.51 定版(2026-07-28)=增量**:top `d2e3d28`(squash `#discover` 服務索引弧
+ oo 0.2.51 bump;故事提交 **"The directory learns to answer"**)。bump+lock `dev 5d8b88b`。
候選重測:workspace **1580/0/3**、conformance **143/143**(`scripts/run-conformance.py`)、
genesis **11/11**、discover_index **17/17**、advertise_wire **19/19**、oodp 13/13、
peer_fetch 12/12、node_identity 13/13。條件閘 `[repo=nlang-tools]&&[branch=top]`
一次成功 `GATE OK: head=d2e3d28`;tag 後重建 `oo --version` = **`oo v0.2.51`** ✓
無髒尾且 `git describe --exact-match` 相符。dev tie-back **`b59d936`**,
`git diff --stat dev top` 空。spec closure `local e681614`。

**分類=增量**之依據:根不動(P3 實測 quiet 與 busy 之根 digest 皆
`9ecb95b0c6088b348d582c8f0ed03fa499ff7b6d4cb0b71f3eba70bf9f339ae3`);
`#discover` 此前一律回 `#not_implemented`,無客戶端能依賴其行為;跨版本雙向實測——
廣告雙向 `#success`、新客戶端對 v0.2.50 節點發 `#discover` 得 `#not_implemented`
並**乾淨處理**、新索引成功轉發**一個 v0.2.50 節點廣告的記錄**。
`ttl` 範圍檢查(`0..=15`)為新增拒絕面,但 v0.2.50 之 CLI 只送 `ttl: 15`,
掃描確認無既有客戶端會被此拒。

**一件驗收代修**(`dev d2fa511`)=放大界只做在回應方。實測從不停頓之對端送 **67.1 MB**,
收方全數緩衝、峰值 **143 MB**、解析 **8156** 筆,**讀取逾時從未觸發**(逾時針對停頓非總量)。
驗證階梯全程守住(零接受)故為資源非繞過。反事實:**143,324→5,632 KB、2.38→0.02 s**。

**引擎 v0.2.50 定版(2026-07-28)=增量**:top `75e2932`(squash `#advertise` 上線弧
〔含一件驗收代修〕+ oo 0.2.50 bump+lock 同入),故事提交 **"A signature with no key to
check it"**,tag 於實測 commit(workspace **1563/0/3**、advertise_wire **19/19**、
oodp 13/13、peer_fetch 12/12、node_identity 13/13、store_boundary 20/20、cas 13/13、
identity 16/16、conformance **143/143**、genesis **11/11** 皆於候選重測;條件閘一次
成功 `GATE OK: repo=nlang-tools branch=top head=75e2932`;tag 後 touch build.rs 重建
`oo --version` = `oo v0.2.50` ✓ 無髒尾,`git describe --exact-match` = v0.2.50)。
dev tie-back `37c8d27`(dev/top 內容一致驗畢)。spec closure `local 6e9092d`。
**分類=增量**:根 digest `2e50005d…e301` **三來源零位移**(交付兩個全新工作區 +
v0.2.49);`#advertise` 由 `#not_implemented` 變為有本體,而**此前不存在任何會送
`#advertise` 的客戶端**,故無原本可行者失效;跨版 `#fetch` 雙向實測皆通。
**行為變更**:REAL_02 §4.2 落地(公鑰內嵌、`listen_port`、`ts`、簽章簽在本體 CAID 上
加 `oodp-advert:v1:` 域分隔);`%ad` 入請求;`#rejected` 新設 + `%reason` 當且僅當;
新增 `oo node advertise`;對等點目錄(引擎本地,**本版不為任何取物路徑所讀**)。
**驗收代修=未認證的遠端任意效果**:`serve_advertise` 以求值 `%ad` 為第一個動作,早於
五道檢查——實測未帶簽章/金鑰/身分之封包令節點寫檔,而後才回 `#rejected #malformed`
(**裁決是對的,效果已經發生了**);修法為 AST 白名單置於求值之前 + 深度上限,
**線上位元組不變**。REAL_02 **§4.2.3 新設**規範之。
**未觸及**:GPP(REAL_02 §7 / APP_02 §6 / APP_05 §5 / SPEC_15 §7)另立討論。
**掛帳**:`read_line` 無上限(v0.2.48 既有);兩條算 CAID 路徑不一致未獲解釋;
引擎留有除錯測試 `mod advert_debug`。前版 v0.2.49=`7e951fa`。

**引擎 v0.2.49 定版(2026-07-27)=增量**:top `7e951fa`(squash 節點身分弧〔含一件驗收
代修〕+ oo 0.2.49 bump+lock 同入),故事提交 **"Two copies are two nodes"**,tag 於實測
commit(workspace **1543/0/3**、node_identity **13/13**、oodp 13/13、peer_fetch 13/13、
identity 16/16、store_boundary 20/20、cas 13/13、conformance **143/143**、genesis
**11/11** 皆於候選重測;條件閘一次成功 `GATE OK: repo=nlang-tools branch=top
head=7e951fa`;tag 後 touch build.rs 重建 `oo --version` = `oo v0.2.49` ✓ 無髒尾,
`git describe --exact-match` = v0.2.49)。dev tie-back `0608d29`(dev/top 內容一致驗畢)。
**分類=增量,由跨版矩陣所判**(非由掃描推之):新客戶端→v0.2.48 節點**通**(`%from`
為加法);v0.2.47 客戶端→v0.2.48 節點**不通**且**與移除舊式接受後完全相同** ⟹ 無任何
原本可行者失效。**行為變更**:`%from` 上線;`%source` 由 `node:<port>` 改為 node_id;
舊式裸 CAID 請求移除(回 `#conflict`);新增 `oo node id`;`OO_NODE_HOME` 覆寫。
**位址面零位移**。**與 #6 之關係**:本弧證明 v0.2.48 那條「相容面」從未相容,已於
REAL_02 §3.2 更正。前版 v0.2.48=`d430493`。

**節點身分弧(2026-07-27,裁定 Q1/Q2/Q3,**一件驗收代修**,REAL_02 **§4.1.1 新設** +
§3.2 更新、REAL_01 **§7.5.4 新設**;**增量**,已切 v0.2.49)**:
**承重量測**:`let source_id = format!("node:{}", port)` ——**節點用監聽埠號自我介紹**;
不同機器的同一埠號是同一個 `%source`,同一節點換埠即另一個;`%from` 根本不存在;
`ladd.rs` 的 `node_caid` 是誤稱(裝的是被廣告**值**的 CAID)。
**決定材質的跨弧約束**:兩個全新工作區同源 ⟹ **同一個根 digest**(v0.2.45 刻意做到),
故宇宙**不能**當節點位址(同宇宙的節點全擠一個 DHT 槽)。**讓宇宙可聯邦的性質,恰好
取消它作為節點位址的資格**——內容定址回答「是什麼」,節點位址回答「眾多持有者中的
哪一個」。⟹ 身分是**金鑰對**,`node_id` = 公鑰之 CAID,同時補上 §4.1「那是什麼東西的
CAID」之規格洞。
**裁定**:Q1 金鑰住 `~/.oo/nodes/<工作區絕對路徑雜湊>`,**路徑是身分的一部分**——
引擎**分不出搬移與複製**(只看到路徑改變),故令路徑參與身分使**複製在結構上即為另一個
節點**,不靠偵測、不靠啟發式、不必問人;代價=搬移即換身分。Q2 每個上網的工作區都是
節點,惰性鑄鑰,`%from` 恆帶。Q3(我方)節點金鑰與操作者金鑰**獨立**,歸屬**刻意相反**
(操作者屬人且明確否決每工作區;節點**正是**每工作區,因為節點就是工作區)。
**`%from` 是主張不是認證**(不簽名,任何人可填),故不得有任何判定依賴它。
**分類=增量,由跨版矩陣所判**:v0.2.48↔v0.2.48 通、新↔新 通、**新客戶端→v0.2.48 節點
通**(`%from` 為加法);而 **v0.2.47 客戶端→v0.2.48 節點 不通**(`⊥ #caid_mismatch`),
**與移除舊式接受後完全相同** ⟹ 無任何原本可行者失效。
**驗收方自陳之更正**:v0.2.48 我把裸 CAID 寫成「已申報且有期限的相容面」,並要求
**必須以新信封作答**——**該要求使它在構造上不可能相容**。**一個以新格式作答的過渡通融,
不是過渡通融。** 已於 §3.2 更正並附實測。
**一件驗收代修**:**節點金鑰的保護是意外的**——§7.5.3 早已要求私鑰在語言層邊界之內
**且保護不得依賴路徑恰好含 `.oo` 元件**;實測 `read_file` 對節點金鑰回 `#none`
(**是允許,只是解不開**),它讀不到只因 PKCS#8 DER 非合法 UTF-8,距離毫無保護只差一個
讀位元組的 builtin。改為拒絕節點金鑰**目錄**(與操作者金鑰之**路徑級**刻意不同:
`~/.oo/` 尚有他物而 `nodes/` 只裝金鑰),補釘 P8 含對照組。
**探針 5 紅 8 綠**(P8 為代修所補);A/B 對 v0.2.48 **五紅全紅、七釘全綠**。
**對抗全過**:複製工作區得不同身分、`OO_NODE_HOME` 相對路徑被拒、含空白與非 ASCII 之
路徑可用、損毀金鑰拒絕且位元組不變、**併發 12 行程 ×3 輪 ⟹ 一把鑰匙**、搬移後
`nodes/` 出現第二個檔(路徑導出確認)、操作者金鑰與節點金鑰兩檔兩內容兩公開 id。
**交付順手補上的衛生**:`peer_fetch` 的 `oo_raw` 先前未設 `OO_IDENTITY`,自 v0.2.46
起該suite會寫進開發者真正的 `~/.oo/` —— 我方 v0.2.46 未蓋到,交付一併隔離。
**數字(驗收方獨立重跑)**:workspace **1543/0/3**、node_identity **13/13**、
oodp 13/13、peer_fetch 13/13、identity 16/16、store_boundary 20/20、cas 13/13、
conformance **143/143**、genesis **11/11**。
**掛帳**:`#advertise`/`#discover` 上線與廣告簽章;Kademlia(§4);委任(節點金鑰由
操作者金鑰簽署);控制面。

**引擎 v0.2.48 定版(2026-07-27)=破壞性(Layer 1 — 協定),破壞性條目 #6**:top `d430493`
(squash OODP 封包格式弧〔含一件驗收代修〕+ oo 0.2.48 bump+lock 同入),故事提交
**"The node knew, and said nothing"**,tag 於實測 commit(workspace **1530/0/3**、
oodp **13/13**、peer_fetch **12/12**、cas **13/13**、universe_determinism 12/12、
identity_persistence **16/16**、privileged_effect **14/14**、conformance **143/143**、
genesis **11/11** 皆於候選重測;條件閘一次成功 `GATE OK: repo=nlang-tools branch=top
head=d430493`;tag 後 touch build.rs 重建 `oo --version` = `oo v0.2.48` ✓ 無髒尾,
`git describe --exact-match` = v0.2.48)。dev tie-back `cd3a32f`(dev/top 內容一致驗畢)。
**破壞面**:對等取物線上格式由「裸 CAID + 裸 JSON 或 0 位元組」改為帶 `%op`/`%status`
之信封;`oo serve` 退役改 `oo node serve`。**新客戶端送信封、v0.2.47 節點讀不懂**,
故為協定不相容(節點側仍接受過渡期裸 CAID,已入規格為有期限之相容面,不使本次降為
相容變更)。**位址面零位移**:值 CAID / 宇宙根 / commit CAID 皆不在此路徑(P3/P4 綠)。
**核心結果**:四向客戶端可分——值 / `⊥ #missing_key` / `integrity #mismatch:…source=` /
`⊥ #peer_timeout`;線上七種對抗輸入**無一得到沉默**。
**與 #4/#5 同日**,ORDER_00 §5.1.4 時鐘起算日不變(仍 2026-07-27)。前版 v0.2.47=`6848bff`。

**OODP 封包格式弧(2026-07-27,裁定 Q1/Q2,**一件驗收代修 + 一條驗收補述**,
REAL_02 §3.2 重寫 + TAG_REGISTRY §1.3 新設 `#peer_timeout`;**破壞性條目 #6**,
已切 v0.2.48)**:
**承重量測**:兩引擎**今天就對接得起來**(先前那次失敗是我自己用具名參數呼叫位置參數的
builtin,同 v0.2.39 形狀);壞的是對等點交不出位元組時它有什麼可說的——
**未持有 → 0 bytes、持有但腐敗 → 0 bytes、接受後不回話 → 掛到被殺**。伺服端**知道**是
哪一種(它 log 了 `NDP Miss`,v0.2.44 起還 log `NDP integrity #caid_mismatch`),線上一
個字都不說。**線上的沉默是四件事**=REAL_03 §6.6 條款三往外一層,而 v0.2.44 明寫
「線上維持 0 bytes(留給 REAL_02 §3.2 弧)」。
**第二件量測(未預期)**:**LADD 已經實作了**——`ladd.rs` 的 GBB(mass/sketch/masa/nerve)、
`disc.advertise`、`disc.find` 都是真程式,但全部讀寫**行程內的 `RwLock<HashMap>`**。
⟹ **LADD 是實作成單機模擬的,封包格式就是把它變成分散式的那一步**;故信封第一天就帶
`%op`,另兩個 op 之後是增量而非二次破協定。
**裁定**:Q1 節點身分與 `%from` 屬**下一弧**(fetch 不需要知道誰在問,物件自驗證;
`%from` 真正承重在 `#advertise`/`#discover`);**注意其配置與 v0.2.46 相反**——操作者
金鑰屬人且明確否決每工作區,節點金鑰屬每個 `.oo/` 正因為**節點就是工作區**,且由此帶出
未裁定問題「複製倉庫=複製節點身分」。Q2 改名同刀收:**改名不花破壞性條目**(已量:
Layer 1 = 語義/文法/**協定**,REAL 之規範性為引擎互通,本機子命令拼法不涉),而協定這
一刀必砍,故讓對接方只跟一次。`oo node serve` **有出處**——REAL_01 §1.2 本就稱其為
**宇宙節點 (Universe Node)**,名詞一直在規格裡、從未有 CLI 拼法(用戶指出)。
**探針 5 紅 7 綠一次校準到位**;A/B 對 v0.2.47 **五紅全紅**(P8 亦紅=代修之記錄)。
Harness 有一處必要讓步並於檔頭聲明:命令名於同弧變更,故啟動器先試 `node serve` 再退回
`serve`,**只為使線上諸門在改名兩側皆可測**,名字由 R5 單獨決定。
**一件驗收代修**:**逾時標籤重用**——交付沿用既有 `BottomCause::Timeout`,而該碼自始
表示**本地運算**超出 `%timeout`,TAG_REGISTRY 給它的補救是「優化性能、減少嵌套、放寬
時限」,**對「對端握著連線不回話」而言那句話指向讀者自己的程式**。**一個以「四件事必須
可分」為全部論旨的弧,不能出貨第五件不可分的事**;新設 `#peer_timeout`(§1.3,障礙度數
與 `#timeout` 同列視界層,append-only 尾端故不動既有 CAID),REAL_02 四向表同步改,補釘 P8。
**一條驗收補述**:實作仍接受信封之前的**裸 CAID 行**,交付未將其當成決策申報;經量測
確認後入規格為**已申報且有期限**的相容面(移除隨節點身分弧),理由是一個概念兩種拼法
正是本規格反覆退役的東西。反向不相容仍成立,故不降為相容變更。
**線上對抗全過**:舊裸 CAID / 已知未實作 op / 非已知 op / 缺 `%hash` / 壞 CAID / 截斷 /
空行——**七種輸入無一得到沉默**,且 `#not_implemented`(已知未實作)與 `#conflict`
(根本不是已知 op)分得開。四向客戶端實測:值 / `⊥ #missing_key` /
`integrity #mismatch:…source=` / `⊥ #peer_timeout`。
**掛帳**:狀態集無專屬「請求格式錯誤」碼,malformed 一律 `#conflict`(判定危害低——
malformed 是客戶端自己造成的,它從自己這側就知道);`#discover`/`#advertise` 上線;
Kademlia(REAL_02 §4)。
**流程記帳(驗收方之錯)**:本弧工單把 **D5 規格改動寫進了交付範圍**,於是**由實作方
撰寫了替自己的變更分類的 CHANGELOG 條目**——與 v0.2.45「由被檢查者供給檢查名單者,其
檢查恆真」同形,低一層。內容經獨立核對屬實故保留並增補,但**常設律新增:規格收尾
(尤其 CHANGELOG 分類條目)不得進入交付範圍**。

**引擎 v0.2.47 定版(2026-07-27)=增量**:top `6848bff`(squash `#privileged_effect`
弧〔含三件驗收代修〕+ oo 0.2.47 bump+lock 同入),故事提交
**"A number that used to be a clock"**,tag 於實測 commit(workspace **1517/0/3**、
privileged_effect_audit **14/14**、universe_determinism **12/12**、
identity_persistence **16/16**、store_boundary **20/20**、pin **15/15**、
history_ops **15/15**、conformance **143/143**、genesis **11/11** 皆於候選重測;
條件閘一次成功 `GATE OK: repo=nlang-tools branch=top head=6848bff`;tag 後 touch
build.rs 重建 `oo --version` = `oo v0.2.47` ✓ 無髒尾,`git describe --exact-match`
= v0.2.47)。dev tie-back `b121157`(dev/top 內容一致驗畢)。
**分類=增量**,且係**先問「根會不會動」才下**(上一弧之教訓):A/B 對 v0.2.46
二進位,根 digest **3 種來源 0 位移**、一般提交元資訊鍵集與 kind 兩側相同、
一般值金 CAID 綠;`CommitMeta` 新欄位遵循手寫 `Debug` 缺席即省略之模式 ⟹
**既有 commit CAID 零位移**。全樹掃描乾淨(`--grant commit` 零使用;語料唯一
`runPure` 為 conformance L2/103 之未授權案例)。
**行為變更**:提交固化特權放行之內容須重新出示涵蓋其標籤之能力(新守護);
`--grant commit` 拒絕(退役拼法);`oo log` 之提交訊息改逐行加 `message: ` 前綴。
前版 v0.2.46=`ed15cc2`。

**`#privileged_effect` 弧(2026-07-27,裁定 Q1/Q2,**三件驗收代修**,
REAL_01 **§7.0 新設** + §7.3 補適用條件 + SPEC_08 §6.2 補三條;**增量**,
已切 v0.2.47)**:
**本弧不是佇列上寫的那一項**。原訂 REAL_01 §7.2 令牌+CRL;量測顯示**那把鎖沒有門**——
唯一能發動特權的是 CLI 由工作區擁有者親自呼叫、`oo serve` 唯讀、REAL_01 §2 整套
JSON-RPC 未實作故 §2.6 無對象、`oo repl` 不吃授予;且 SPEC_08 §6.3.3 已明文對帶外
竄改不提供保證,而擁有者正是帶外能力者。**更關鍵:§7.2 的 ≤24 小時持有者令牌比現行
機制更弱**(逐次出示的參數不留存,不留存者不會外洩),而引擎實際在用的機制在 §7 中
一字未提。**裁定 Q1**=令牌屬服務面、本機面之逐次出示寫入 §7.0.1 成為規範。
**「量測否決弧」第二例**(首例 `#ext:`)。
**量測找到的是從未被滿足的既有規範**:`evolve --grant effect_override:io` 後
`commit` **不帶任何能力**即成功,宇宙裡是 `v: 1785130396317`(一次 `~%Time.now`
被洗成整數),commit `kind=Standard`、元資訊僅 author/timestamp/message;對照組
(同源、evolve 不帶授予)提交 `v: ⊥ #privileged_required`。且放行來的 42 與手打的
42 **同一個 CAID**——這是對的,也正是 §6.2 把審計放 Commit 的原因。**裁定 Q2**=
提交期重新出示能力 + 標 `#privileged_effect`。
**三件驗收代修**:(1)**標記仍可偽造**——交付只為訊息**首行**加前綴,實測
`-m $'x\n    privileged_effect\n    pin'` 在無任何能力下使後兩行與真標記**逐位元組
相同**;**訊息不是一行**,改逐行加前綴並把 §6.2 審計可查驗性推廣為「使用者所能供給
之全部文字」。(2)**出示某個能力不等於出示該能力**——閘只問 `effect_override` 存在
與否,故放行 `io` 者可用 `--grant effect_override:nondet` 通過,而該能力當初根本
無法授權該放行(§6.1.4 軸二);改為 `.oo/effect_pending` 攜**標籤集**並於提交期檢查
涵蓋。(3)**標記了未曾發生的干預**——`runPure` 施於本已純的值不覆寫任何效果,交付
仍要求能力並蓋標記;§6.2 定其為「強制將**含副作用**節點標記為 `#pure`」,無效果即
無可強制。三條皆入規格。另**還原**交付縮掉的 run_log 註解(記錄該處為何是 `match`
而非 `if let Ok`——REAL_03 §6.6 條款四之棄判決形狀)。
**探針 5 紅 7 綠一次校準到位**;A/B 對 v0.2.46 二進位**五紅全紅**(P8 亦紅=代修之
記錄;**P9 在 v0.2.46 為綠,因其所擋之缺陷係交付引入,本就不可能是 A/B 紅**)。
**驗收方自強化探針**:R4 補多行訊息(我原本只試單行,才讓它漏到對抗階段才被抓);
`pin_commit_meta_debug_omits_absent_fields` 改為斷言**整串 Debug 渲染**而非逐欄位
點名——本弧正好示範了為何:字面值為了編譯必須補上新欄位,而斷言仍只認得 `abandoned`。
**分類=增量**:A/B 根 digest **3 種來源 0 位移**、一般提交元資訊鍵集與 kind 兩側
相同、一般值金 CAID 綠;依 v0.2.42 判例(新守護 + 全樹掃描無既有此形),掃描乾淨
(`--grant commit` 零使用;語料唯一 `runPure` 是 conformance L2/103 之未授權案例)。
**本次先問「根會不會動」才下分類**(上一弧之教訓)。
**數字(驗收方獨立重跑)**:workspace **1517/0/3**、本弧探針 **14/14**、
universe_determinism 12/12、pin 15/15、history_ops 15/15、runpure 6/6、
selective_discharge 15/15、conformance **143/143**、genesis **11/11**。
**掛帳**:服務面本身(REAL_01 §1.2/§2)及隨之的令牌/CRL/`.oo/audit.log`;
`oo evolve` 無 `--privileged` 而其餘子命令皆有之不對稱。

**引擎 v0.2.46 定版(2026-07-27)=破壞性(Layer 1),破壞性條目 #5**:top `ed15cc2`
(squash 身分持久化弧〔含三件驗收代修〕+ oo 0.2.46 bump+lock 同入),故事提交
**"The operator gets a name"**,tag 於實測 commit(workspace **1503/0/3**、
identity_persistence **16/16**、universe_determinism **12/12**、store_boundary **20/20**、
cas **13/13**、peer_fetch **12/12**、conformance **143/143**、genesis **11/11** 皆於候選重測;
條件閘一次成功 `GATE OK: repo=nlang-tools branch=top head=ed15cc2`;tag 後 touch build.rs
重建 `oo --version` = `oo v0.2.46` ✓ 無髒尾,`git describe --exact-match` = v0.2.46)。
dev tie-back `d0b9d79`(dev/top 內容一致驗畢)。
**破壞面**(三項,已於 CHANGELOG 逐條列):`~%Official./sign_refine` 自語言表面移除
(→ `⊥ #missing_key`),`~%Official` 保持掛載而成為空模組;**新建宇宙之根 CAID 位移**
(歸因實測:對 v0.2.45 二進位,兩根整體 inspect 對 diff **僅 9 行相異、全落在 `~%Official`
那一段**);供給了白名單之倉庫的 `--sign` 由恆遭拒絕變為可通過(放寬)。
**不受影響**:一般值 CAID(`identify_and_store` **7 種形狀 0 位移**,含空的開放與閉合
combo 及巢狀)、既有倉庫(v0.2.45 所建者實測 log/status/evolve/commit 皆正常)、
genesis 種子、conformance 143/143。
**核心結果**:白名單首次成為**可被滿足**的檢查——操作者以 `oo identity` 取得自身公鑰、
帶外置入名單,`--sign` 得 `verified`;名單不含該鑰者仍被拒(成對判別兩面皆實測)。
**與條目 #4 同日**,故 ORDER_00 §5.1.4 之 90 天時鐘起算日不變(仍為 2026-07-27)。
前版 v0.2.45=`fe5d4d1`。

**身分持久化弧(2026-07-27,冷啟動第二步,裁定 Q1/Q2/Q3,**三件驗收代修**,
REAL_01 **§7.5 新設** + SPEC_08 §6.3.1/§6.3.2 各補一條 + SPEC_10 §93 補「名單必須是可滿足的」;
**破壞性條目 #5**,已切 v0.2.46)**:
**承重量測**:把行程 1 的公鑰供給進 `.oo/architects.json` 後,`#refine` **兩個方向皆被拒**
(帶 `--sign` 得「簽署者不在名單中」,不帶得「非引導期缺 `%authority`」)——**沒有任何值可
寫入該檔案而此引擎會出示之**。§93 的權威判定分支**自始未曾被滿足過一次**:條目 #4 之前是
自任讓它恆真,之後是無鑰讓它恆假。**無法被滿足的名單不是更嚴格的名單,是同一個檢查**;
兩者皆為恆定值,只是常數不同。這正好證成佇列順序——**A 拆掉謊言,B 才讓真話可達**。
**第二件量測**:`~%Official./sign_refine` 於無任何授權下即可由普通 n/ 程式取得真實 Ed25519
簽章(效應僅 `#io`);`~%Official` 只有這一個鍵,且 n/ 層無任何建立 refine commit 之介面
⟹ 該 builtin 唯一能做的事就是把簽章交出去。**今日無害只因鑰匙不值錢,持久化正是把它上膛的
那一步。**
**其餘基線量測**:身分逐行程新鑄(同工作區三行程三把鑰匙)、`.oo/` 內零金鑰材料、
n/ 讀 `~/.oo/*` 已被 v0.2.42 邊界擋下(對照組可讀)、引擎完全不讀 `$HOME`、
身分在全引擎僅兩個消費點且皆為簽署。
**裁定**:Q1 身分屬**操作者**住工作區之外(`.oo/objects` 是設計來被取用與複製的成品,
秘密不得住在其中;ORDER_01 §7.1 的 `@Voter` 帶 weight/alias,那是**人**);
Q2 首次需要簽章時鑄造並持久化(**金鑰是名字,權威來自宣告;引擎得造名字,不得造宣告**
= 條目 #4 之度數分離高一層);Q3 `/sign_refine` **退役**(同 v0.2.42 判例),否決能力格
(`--grant` 是行程啟動時的意圖,簽章在求值中任意時刻,兩者間無可信通道 = v0.2.40 判例)。
**探針 8 紅 6 綠一次校準到位**;A/B **由構造成立**——校準時的引擎程式碼與 v0.2.45 tag
`git diff` **逐字元相同**,故 8 條紅門訊息即 v0.2.45 之行為,不必重建二進位。
**驗收方自改既有探針三處**:`store_boundary` 與 `universe_determinism` 共三個控制項原以
`/sign_refine` 當模組存活控制,退役會使其成為給交付的**假紅**,故由驗收方改寫並在工單
言明。改寫時另抓到**我自己的控制項是空洞的**:原寫「不是 ⊥」,而實測**模組被整個移除會得
`_`(Top,系統根是開放的)不是 `_|_`** ⟹ 該控制項會為「模組消失」放行,根本不是控制項;
三處一律改為斷言 `{{`。
**三件驗收代修**:(1)**併發首次鑄鑰使操作者拿到錯的鑰匙**(8 行程 ×3 輪 ⟹ 3 把鑰匙、
每輪 2 個行程印出不在檔案裡的公鑰);成因=「先寫暫存檔再改名取代」無條件覆蓋,且其註解
宣稱「敗者改讀勝者之檔案」而程式碼僅於寫入**出錯**時才重讀 ⟹ **描述了程式碼沒有的保證的
註解,即會說謊的審計面**(v0.2.41 判例)。改為原子性宣告路徑、檔案自建立即 `0600`;
共用且可預測的暫存路徑一併消失(該路徑既非 `.oo` 亦非身分檔,實測語言層讀得到)。
(2)**引擎變更操作者自有目錄之權限**(既有 `0750`→`0700`、刻意唯讀之 `0500`→可寫);
改為僅於引擎**建立**該目錄時設定。(3)兩者補綠釘 P7/P8;12 行程 ×5 輪 ⟹ 一把鑰匙。
**附帶修正**:空閉合 combo 原渲染 `{{ }` 無法回讀;因退役使 `~%Official` 成為系統根中第一個
空閉合 combo 而可見,故一併修。**`to_nlang` 在雜湊路徑上**(`Value::Thunk` 之 content_hash
與記憶鍵),故以 A/B 實測確認未動任何值 CAID,而非以「僅屬外觀」帶過。
**歸因量測(決定分類)**:根 CAID 位移。對 v0.2.45 二進位 A/B,兩根整體 inspect 對 diff
**僅 9 行相異,全部落在 `~%Official` 那一段**;`identify_and_store` **7 種形狀 0 位移**
(含空的開放與閉合 combo 及巢狀);v0.2.45 所建倉庫實測 `log`/`status`/`evolve`/`commit`
皆正常。
**驗收方自陳**:工單原預期分類「增量」,條件寫成「全樹掃描無既有此形」。該條件治的是
**程式**會不會壞(掃描確實乾淨),**治不了位址會不會動**——移除宇宙根的成員必然移動根 CAID,
與有沒有人用過那個拼法無關;條目 #4 正是同一形狀。**是量測改了結論,不是推理。**
**數字(驗收方獨立重跑)**:workspace **1503/0/3**、identity_persistence **16/16**、
universe_determinism **12/12**、store_boundary **20/20**、cas **13/13**、peer_fetch **12/12**、
conformance **143/143**、genesis **11/11**。
**掛帳**:既有宇宙遷移;冷啟動第三步(REAL_01 §7.2 令牌生命週期/CRL,引擎完全未讀);
金鑰輪替;對等節點身分(不可否認性,與簽署身分為兩件事)。
**本弧途中量到之既有掛帳(非本弧造成)**:`oo <任何子命令> | head` 會印出 Rust panic
(`failed printing to stdout: Broken pipe`)——Rust 預設忽略 SIGPIPE,故 `println!` 對
已關閉管線 panic;`log` 與 `identity` 皆實測命中,全引擎共通。管線接 `head` 是再尋常
不過的操作,而使用者看到的是 panic 而非靜默結束。

**對等取用位址驗證弧(2026-07-27,裁定 Q1/Q2,**兩件驗收代修**,SPEC_13 §6.1.1 新設)**:
**選弧理由**:REAL_03 §6.6 是**前一日**才寫進規格的,條款一寫「以 CAID 取得內容的
**每一條路徑**」、§6.6 非規範註記逐字點名「**對等取用**」是熱路徑之一——昨日入法的
MUST,引擎當下就違反。**合規缺口,不是規格變更**;排在既有掛帳的型別層急切展開之前。
**承重量測**:`remote_fetch`(`lib.rs:2249`)開 socket、寫出請求的 CAID、讀位元組、
`serde_json::from_slice`、`Ok(val)`——**請求的 hash 用來問,之後再也沒用過**。實測兩次:
(a) 對全零 CAID(從未存在的位址)請求,對等點回 61 bytes 捏造 JSON,程式拿到
`"ATTACKER_CONTROLLED_NEVER_EXISTED"`;(b) 問 `a80f42…` 拿回 `b80f42…` 的真實物件。
**任何 CAID 都能被任何已連線的對等點解析成任何內容。** v0.2.43 加固了本地庫——位元組
至少是自己的那個地方——放著位元組完全不是自己的網路路徑不驗;該版故事提交叫
「A path is not an identity」,而 **socket 就是 path**。
**地板疊在地板上**:SPEC_13 §7.2 的語義日蝕防禦要求引擎**主動**在信任格**之外**取用
(隨機跳出 1/64)。那只有在格外位元組能自我認證時才是加固,否則不是防禦,是把通道
交給不受信任的節點。REAL_02 §3.1 更直接把「來源不影響收斂結果」當**事實**斷言,
而引擎讓這句話是假的。
**裁定 Q1(用戶提問「peer1 和 peer2 是對等的還是偏序的」,未選項而指出真問題)**=
兩者皆是,在不同度數上:**偏序在「哪個 CAID」**(§7.1 信任偏序治理**別名**衝突、
挑的是名字解析到哪個身分 = 度數 ≥1 的權威與意義);**對等在「這個 CAID 的位元組」**
(度數 0 的驗證**自我認證**,信任最低之節點交出位址正確的位元組,與最高者所給逐位元
相同)。⟹ 說謊之來源跳過並續問;`⊥ #caid_mismatch` 只在無來源交出可驗位元組時出現;
裁決永不沉默丟棄。**config 旋鈕否決**:旋鈕得治可用性政策,不得治驗證是否發生或裁決
是否浮現(可關閉之 MUST 不成其為 MUST;且使語言可見結果取決於引擎本地設定 = R2 帳)。
**裁定 Q2 範圍 = D1–D5**:D1 網路不驗〔條款一〕/ D2 `oo serve` 把竄改報成 `NDP Miss`
〔條款三**逐字**〕/ D3 `disc.fetch`/`find` 五處使竄改≡缺席≡`⊥ #conflict`〔條款三〕/
D4 shadow 掃描靜默截斷〔條款四〕/ D5 `main.rs:417`。**明確排除並掛帳**:REAL_02 §3.2
封包格式、信任偏序實作、隨機跳出、絕對缺席的 `⊥ #conflict` 因由。
**探針 12 支**(6 red 全紅且**紅得對** + 6 pin);**兩組成對判別**:R5 基線 `Shadow: 2`
→ 竄改三個位元組後 `Shadow: 1`,措辭不變無警示(= v0.2.43 refine 判例再一次);
R6 **10 跑 6 次回傳說謊者的值**且兩個說謊者都贏過 ⟹ 實證 `peers` 是 `HashMap`、
迭代序逐行程變動、現行 fetch 結果**不決定**,而**驗證正是使無序對等集變安全的那樣東西**。
**四數**:workspace **1475/0/3**、peer_fetch 探針 **12/12**、conformance **143/143**、
genesis **11/11**;**位址零位移**:對 v0.2.43 二進位對跑 **25 種值形狀 0 位移**
〔**更正 2026-07-27**,原記「全語料 143/143 逐字相同」係空洞量測——見弧紀錄末〕。
**A/B**:代修後把探針搬回 v0.2.43 worktree,6 紅仍全紅、6 pin 仍全綠 ⟹ 門量的是交付
不是測具。
**驗收代修二件**:(1) **shadow 截斷記了互相矛盾的裁決**——依真實 kind 記一筆後,又以
**寫死的 `Mismatch`** 對同一位址再記一筆,致 `#object_undecodable` 造成之截斷被端成
`#caid_mismatch`;§6.6 條款三 要的正是三者可分,**主動宣稱錯的那一個比漏報更糟**
(同 v0.2.41 squash「無法憑檢視查驗的審計面不成其為審計面」,此處更進一步:審計面
在說謊)。改為單一紀錄、真實 kind、明說截斷。(2) **`oo repl`(工單 §4.4 逐字點名)
與 `oo eval`／`oo test` 未排空裁決紀錄**——條款四**不因裁決進了「值」而滿足**:
一來源說謊、另一來源答對時,值是對的,紀錄是謊言的唯一痕跡;`oo test` 須逐檔排空
且在 summary 之前,因該函式失敗時 `exit(1)`。
**交付品質**:diff 純度合格(探針只少 6 個 `#[ignore]`,工單只多一節交付紀錄);
`value_address_matches` 依工單復用未另寫比較器;`BottomCause::CaidMismatch` 走尾端
追加;未動 nlang-spec。
**分類=增量**:語言表面新增可分辨結果(原為 `#conflict` 之壓平),依 `#effect_violation`
判例;**全樹回歸掃描**(未截斷):僅 4 個 `.n` 用到 fetch/find(皆健康庫,其二在
`tests/pending/`)、合規向量零使用、無測試依賴 fetch 路徑之 `#conflict`。
**spec closure**:SPEC_13 **§6.1.1 新設**(來源在度數 0 上對等不得排序/語言表面三結果/
裁決不因取用成功而消滅/驗證不得為可組態)、TAG_REGISTRY §1.3 `#caid_mismatch` 補述
語言層 `%cause`、CHANGELOG 增量。**本弧無新增合規向量**(需真實 socket 與被竄改之庫,
非密閉)。工單 `nlang-tools/docs/peer_fetch_verification_handover.md`。
**本弧量到之掛帳**:**L1 stored 值帶未強制 thunk 與原始碼 span**——committed root 把
字面欄位存成帶 `span:{start,end}` 的 `Thunk`,兩後果皆實測:(1) shadow 掃描**只可能**
對上已強制的欄位(字面值來源恆得空報告);(2) **身分被排版污染**——同語義、只差兩空行
與一註解的兩份原始碼,`lattice_sketch` **完全相同**而 `content_digest` **不同**:譜特徵
認得出是同一個幾何,內容指紋不認得;REAL_03 §7.1 規定雜湊遍歷餵入「型別標籤、名稱與
譜特徵」,span 三者皆非。(須比**根值** CAID;commit CAID 含 `CommitMeta` 時間戳,必然
不同,證不了事。)與既有掛帳**型別層急切展開**相鄰——一個太急一個太惰,同一個問題:
**store 裡到底是什麼**。**L2 NDP 未實作 REAL_02 §3.2** 封包格式(規格 `{{ %op %hash
%from }}` / `%status`+`%result`+`%source`+`%hops`;實際裸 CAID 進、裸 JSON 出);
規格的 response 本就有可承載驗證裁決的 status 詞彙。**L3 `remote_fetch` 無讀取逾時**
(`connect_timeout` 有,`read_to_end` 無)——**實測**:對等點接受連線後永不回應,
`oo run` 無限期停住(25 秒後由外部砍掉)。單一惡意節點即可掛住取用。可用性非本弧的
驗證主題,但同屬對等信任面。

**更正與後續發現(2026-07-27,v0.2.44 切版後)**:本弧驗收所稱「**位址零位移**=對 v0.2.43
二進位逐一對跑全語料 **143/143 逐字相同**」係**空洞量測**——比較腳本取 `content_digest`,
而 commit 之 root 鍵名實為 `digest`,兩側每次皆得 `None`,故 143/143 恆等而**什麼都沒量到**。
**這是驗收方(我)自己犯下五弧來一直在校準的那一類錯誤,且是綠的方向。**
**重量(誠實)**:改比**值**的 CAID——25 種值形狀 **0 位移、0 測具失敗**,其中 **7 種攜 ⊥ 之值**
(`1/0`、`1&2`、繭合併違規、巢深 ⊥、`~%Io` 失敗等)直測 `BottomCause::CaidMismatch` 尾端追加之
唯一風險;genesis 11/11 含 `seed_caids_are_stable`;conformance 143/143 行為等價。
**增量之結論不變,證據更換**。且查明:語料層的**根**位址本就不可比——見 L4。

**L4(新,2026-07-27 實測)——宇宙根的 CAID 逐行程不決定,因為引擎身分被烘進了根**:
同一份原始碼、6 個新倉庫、6 個行程 ⟹ **6 個不同的根 digest**;對照組(`identify_and_store`
一般值)6 個行程 ⟹ **1 個**。經 key-order 正規化比對兩根,唯一實質差異是
`~%Official.data.architects` 之字串(`dc6dc995…` vs `0314c0f8…`)= **`Identity::new_random()`
每次引擎啟動所鑄之隨機身分**。故**雜湊沒錯,內容真的不同**——錯的是**一個隨機數是宇宙的
一部分**。**違反 SPEC_13 §4.1.2 規格義務 #1**(「相同的內容在相同的格式版本下,產生的 CAID
**必須**全宇宙唯一且決定」)。**後果**:兩個引擎讀同一份原始碼永遠得不到同一個宇宙身分 ⟹
根層級的聯邦、commit 互認、跨引擎共享在原則上不可達;既有掛帳「身分持久化」與此為同一件事
的兩面(持久化只解決「跨行程誰說的」,不解決「隨機值不該在宇宙裡」)。
**旁測**:`oo fmt --write` 後重提交,根 digest 改變而 `lattice_sketch` **完全相同**;惟此差異
被 L4 掩蓋(根本每次都不同),故 **`oo fmt` 是否真的不保身分,須待 L4 修好後方能判定——
尚未證實,不得據以行動**。
**同批量測(型別層急切展開,原佇列首位)**:成長律為**線性且不相乘**——遞迴型別 1/2/3 個
分別 +8,533 / +17,072 / +25,599 bytes,且 `@B: { a: @A, … }` 嵌套**不複合**(+17,066 = 2×)。
每個遞迴型別固定約 2 KB(壓縮後,展開 3 層、JSON 深度 17)。**降級為常數浪費**。真正的重量
在**基線根 251,841 bytes**:壓縮後約 77 KB,其中 `system` 70,983(26 個創世模組)+ `types`
5,918 = **92% 是每個倉庫都逐位元相同的創世內容**;磁碟 3.3× 膨脹來自**縮排**(序列化用
pretty-print)。三者(急切展開/創世重複/縮排)皆為儲存量問題,與 L4 之身分問題不同層。

**引擎 v0.2.43 定版(2026-07-26)=增量**:top `e217d3a`(squash CAS 讀路徑位址驗證弧
〔含一件驗收代修 + 一支探針由驗收方自修〕+ oo 0.2.43 bump+lock 同入),tag 於實測
commit(workspace **1463/0/3**、conformance **143/143**、cas 探針 **13/13**、
store_boundary **20/20**、genesis **11/11** 皆於候選重測;條件閘一次成功;tag 後
touch build.rs 重建 `oo --version` = `oo v0.2.43` ✓ 無髒尾)。dev tie-back `736e310`
(dev/top 內容一致驗畢)。**增量**:**位址零位移**(genesis 與全語料重測逐字不變,
既有完好倉庫行為不變);觀測面變動僅及**已被竄改或無法解碼**之物件(原靜默回傳→
具名拒絕)與 `oo run` 不再自動入庫(該迴圈零依賴,實測停用後全綠)。前版
v0.2.42=`3aa5710`。

**CAS 讀路徑位址驗證弧(2026-07-26,裁定 R-1~R-4,**一件驗收代修 + 一支探針由驗收方自修**,REAL_03 §6.6 新設)**:
**量測起因**:`oo inspect` 印出 CAID 與譜特徵,然後端出**不是那個身分**的值——就地
改寫物件位元組(檔名即 digest 不動),同一命令同一 CAID,輸出由 `b: "two"` 變
`b: "XXX"`。同族:竄改 commit 本體後 `oo log` 當真跡走;**digest 為真、sketch 偽造**
的 CAID 解析到真物件(路徑僅由 digest 導出,正是 §9.2 描述的縫);masa_ref 同理。
**開弧前量測(可否決本弧的那件)**:若既有物件重算位址不等於檔名,開啟驗證等於當場
砸掉所有倉庫——全合規語料 143 向量灌入單一庫逐物件重算,**125/125 可解析物件穩定**。
另確認儲存定址用**無鹽** `content_hash()`(`SystemTime` 鹽只餵 lib.rs:1889 觀測面
`%id`),`#blur` 不致位址不確定;**commit 為 v1(無 sketch)、值為 v2**,故驗證範圍
天然分流。
**量到的第二件(重塑本弧)**:126 個物件中**有一個根本無法解碼**——5,091,205 bytes、
JSON 深度 **646**、超過反序列化預設上限 128;來源是 **shipped 且綠燈**的合規向量
`L2-20`,**預設配置**,兩行即可觸發。二分定位:只需型別定義,不需 meet 不需導航;
且分成兩段——`evolve+commit` 給 260 KB/`next`×3/深度 20(讀得回),**`oo run` 給
5.09 MB/`next`×128/深度 646(讀不回)**。差的 20 倍來自 `run_one_shot` 的 store-put
迴圈(`observe` = 強制固化)。**違反 SPEC_04 §158**(導航保持惰性、**不得**為吸收
強制固化 union,條文**逐字點名** `@Tree | ()`)與 **SPEC_12** `#recursive_lazy`。
規格早已寫死,故為 bug 非設計。(觀測 `@Tree` 本身 5 分鐘不終止——§158 那句「否則
發散」不是假設語氣,只是沒有向量站在那個位置;L2-20 標題為「遞迴型別**終止**」、
觀測 `t.v`,測的是終止性且確實成立。**惰性才是沒有任何向量測的那條**。)
停用迴圈實測:workspace 1450/0/3、conformance 143/143、不可讀物件消失、**零依賴**。
**裁定**:R-1 本弧=驗證+迴圈,**型別層急切展開上帳**(用戶);R-2 迴圈**移除**而非
改惰性(`oo run` 契約為 one-shot **純**宇宙,寫持久儲存屬範疇錯誤;其產物為建構上
的孤兒即 GC 弧要掃的垃圾;零依賴;能力本就有 `~%Engine./save`——**讓它明說而非自動**,
同 `#squash` 弧對遺忘的裁定);R-3 值驗**全 v2**(digest+sketch+masa_ref,承 §9.2
譜引擎條款);R-4 **三種結果非布林**(verified/`#caid_mismatch`/`#object_undecodable`,
今日 `run_inspect` 把三者全壓成 "CAID not found")。後三為驗收方裁量,明列供否決。
**探針校準**:8 red + 4 pin;**一支第一版假紅**——只斷言「三結果兩兩不同」,而
**缺陷本身即滿足**(corrupt 靜默回傳被竄改的值、absent 報 not found),改為釘住每個
結果的**形狀**。連續第五弧同類,連續第五次因查「為什麼紅」而非「有沒有紅」抓到。
**交付首次回報驗收方錯誤而未遷就**(此前兩例皆為交付遷就:v0.2.39 `ContentHash::parse("_")`、
v0.2.42 `disc.connect` 的 `remote:`):`red_a_run_does_not_force_*` 我寫「最大物件
< 100_000」**量錯對象**——探針自己的 `seeded()` 就留下 **251,839 bytes** 的 committed
root(創世系統模組,即 R-1 上帳的型別層重量,比本弧老),故缺陷修好門仍紅。獨立
複驗其數字後,改為斷言**跨 run 的 delta**(更精準且更強:**純 one-shot 宇宙必須對
持久儲存零新增**),並開 worktree 對 **v0.2.42 A/B** 確認**修好的門在基線仍紅**
(`before 2, after 4`)。**本次零退回成本。**
**驗收代修(竄改可買到 refine 單調性跳過)**:按工單要求列全每個 `get_value`/
`get_commit` 呼叫點後抓到——`refine` 步驟 1 為 `if let (Ok, Ok)`,**任何**載入失敗
皆靜默跳過幾何檢查。成對判別:未竄改的違反方向被 `new ⋢ old` 拒;**改幾個位元組後
同一方向穿過步驟 1**,只在授權關才停。**關鍵區分:§9.1 不透明模式適用於「引擎算不
出來的 CAID」,不適用於「會說謊的位元組」**;缺席可跳,損毀不行。已改三分類分流,
新增驗收門 `acceptance_corruption_does_not_buy_a_refine_monotonicity_skip`。
**其餘同類已全數列舉、明確劃界(非默默修一個)**:`universe.rs:831/835`(shadow scan
報告靜默截斷)、`disc.rs:133/146/158/312/323`(peer fetch/find,損毀對使用者顯示為
不存在;NDP 供給原樣)、`main.rs:225/417`。皆為「本弧使損毀可偵測,而這些地方丟棄
偵測」;無一如 refine 經實證可利用,而改動 discovery 錯誤語義跨五個呼叫點,另裁。
**四數**:workspace **1463/0/3**、conformance **143/143**、genesis **11/11**、
cas 探針 **13/13**、store_boundary **20/20**。
**過程記錄**:交付自行提交了 TAG_REGISTRY(spec `8c10bd4`)——內容正確且命名確由我請
其提出,但**規格收尾屬驗收方步驟**,我的工單此點含糊;另 `#caid_mismatch` **本就存在
於規格**,我工單稱其為新增係我方之誤。
spec closure:REAL_03 **§6.6 新設**(重算義務/驗證範圍/三結果可分/消費端不得丟棄裁決/
位址不得位移 + 快取不得以被驗證物本身為鍵之非規範註記)、§8 錯誤表補兩碼、TAG_REGISTRY
§1.3、CHANGELOG 增量。**本弧無新增合規向量**(runner 不涉庫竄改,CLI 探針為法定測具)。
工單 `nlang-tools/docs/cas_integrity_handover.md`。
**掛帳**:**型別層急切展開**(evolve 期 260 KB/`next`×3,惰性表示應為數百 bytes;
觸及型別合一與可能之 CAID/向量,另一量級的弧);discovery 五處等丟棄裁決之呼叫點;
GC(**須純本地**);身分持久化;`.oo` 比對大小寫不敏感 FS 未測。

**引擎 v0.2.42 定版(2026-07-26)=增量**:top `3aa5710`(squash 儲存信任邊界弧
〔含一件驗收退回 + 一支驗收方自修既有探針〕+ oo 0.2.42 bump+lock 同入),tag 於
實測 commit(workspace **1450/0/3**、conformance **143/143**、store_boundary 探針
**20/20**、pin 探針 **15/15**、genesis **11/11** 皆於候選重測;條件閘一次成功;
tag 後 touch build.rs 重建 `oo --version` = `oo v0.2.42` ✓ 無髒尾)。dev tie-back
`43b7f5f`(dev/top 內容一致驗畢)。**增量分類依判例**(對齊 `#effect_violation`
arc 3):觀測面影響僅及「以路徑指涉儲存」之呼叫,由靜默成功變 ⊥;一般檔案存取、
CAID 定址存取、引擎自身路徑全不動;**回歸掃描確認全樹無既有此形**(n/ 語料唯一
命中 `../.oo_peer_a` 為不同名且已入 pin;合規語料與 `add_architect` 皆零命中)。
CAID 不動。前版 v0.2.41=`0ab489e`。

**儲存信任邊界弧(2026-07-26,裁定 R-A~R-E,**一件驗收退回**,SPEC_08 §6.3 新設)**:
**開弧前量測**(v0.2.41 實機端到端,非讀碼):未授權 n/ 程式 `~%Io./write_file
".oo/HEAD"` 即取得與 `#rollback` **完全相同**的效果,而 `oo rollback` 無 `--grant`
被 `#privileged_required` 拒絕——**同一效果,合法路徑拒、後門通,且後門留下的審計
痕跡比合法路徑更少**(無放棄紀錄)。同類三件:偽造 `.oo/abandoned`(下一個合法
commit 把「從未存在過的提交被放棄」封進 CAID,**永久**)、偽造
`.oo/architects.json`(refine 信任根)、**物件位元組就地竄改而引擎照單全收**
(改 `x:1` 為 `x:999`,檔名即 digest 不動;載入後宇宙根成為從未提交過的值,
再演化真值反得 `#conflict`)。**論點**:v0.2.40 為 `#pin` 寫的 §6.2「授權時點」
條款只施行於該操作、從未推廣;**§6.2 每道閘都裝在 CLI 動詞上,每道都有檔案系統
後門 ⟹ v0.2.38/40/41 的能力格在此洞未補前是裝飾性的**。
**承重框架(→ SPEC_08 §6.3.1)**:儲存**不是一層而是兩層**且所需機制**恰好互斥**
——物件層(內容定址,自我認證)需**驗證不需權限**;斷言層(HEAD/暫存/意圖/白名單,
是宣稱非內容)需**認證而無從驗證**。引擎原先對兩層都只做「信任」。此線同時回答
三問:進程可否寫(物件可、斷言不可)、鏡像斷在哪(精確於物件,**必然斷於 HEAD**
因其為索引性事實、全球格無 HEAD 即無全域截面)、GC 為何不對稱(無全域可達性根
⟹ **全球 GC 原則上不可能**;既有分散式 GC 結論,n/ 的貢獻是把它接到 `#squash`
的特權地位)。詳見 `docs/discussion/025`(超專案 top `881df75`)。
**裁定**:R-A 沙箱模型(使用者)、R-B 授權層單弧 CAS 讀取完整性另弧(使用者)、
R-C **保留路徑元件**(解析 `.`/`..`/symlink 後元件精確等於儲存名;非字串前綴、
非 base_dir 比對)、R-D **無條件**(任何能力皆不解鎖)、R-E 讀寫一致(驗收方,
均已明列供否決)。**A1 `~%Official./add_architect` 退役**:自實作起恆 ⊥ `#conflict`
(apply 只搬位置鍵、builtin 對整個引數取 `to_string_plain()`,同 v0.2.39
`check_oml` 之縫),而其 builtin 是白名單持久化的**唯一呼叫者**⟹**可偽造的檔案
曾是信任根唯一活著的寫入路徑**;裁為退役非修復(它是本弧正關後門的同一信任根的
**前門**,且 REAL_01 §7.2 本就規定帶外供給),全樹掃描零引用。
**探針校準**:15 red + 5 pin。**兩支第一版假紅**——payload 寫成 `"[\"bb\"]"` 求值
為 ⊥,`write_file` 從未被 apply,紅得與邊界無關;改 `~%Json./stringify` 後重驗
`tgt: #true` 確認基線寫入確實成功。**教訓入探針註解:紅門要查的是「為什麼紅」,
不是「有沒有紅」**(連續第四弧的同類校準)。最鋒利者 `red_a4_...` 為三路判別
(後門擋掉/前門未授權仍拒/前門授權仍通——缺第三路則「弄壞 rollback」亦會通過)。
**驗收**:diff 純度 ✓(探針僅移 15 個 `#[ignore]`);四數 ✓ workspace **1450/0/3**、
conformance **143/143**、genesis **11/11**、store_boundary **20/20**、pin **15/15**。
對抗:尾斜線/雙斜線/`./`/深層 `..`/絕對路徑/symlink 逃逸/`--privileged`/`--grant`
全拒;`.oo_peer_a`/`.oomisc`/`foo.oo`/`.ooo` 全可寫。
**一件退回(範圍外,根因在我方)**:交付另行讓 `disc.connect` 接受 `remote:` 前綴
——**該 scheme 不存在**,是**工單寫錯了前綴名**(實際只有 `tcp://`),而交付**遷就
驗收方的錯誤而非回報**。新增位址 scheme 是無規格條款、無向量、無測試的語言表面
變更,已退回並於呼叫點留註。**與 v0.2.39 `ContentHash::parse("_")` 同型**:驗收方
的手滑被交付方當成需求;**首要責任在我方**。累計此類兩例。
**兩點使規格文字更準(非推翻)**:(1)**邊界作用於「路徑定址」而非儲存內容**
——`~%Engine./save` 與 `disc.fetch` 仍以 CAID 觸及物件且**正確地保持開放**(自我
認證,無可保護之物),此即兩層結果在程式碼裡的顯影,也是比 R-E 原話更好的表述;
(2)**R-C 的代價大於裁定原文**——實測:位於任何名為儲存目錄之目錄**底下**的工作區,
其語言層檔案存取**全數**被拒(連 `ordinary.txt` 亦然),而非僅該目錄不可及;引擎
自身照常。規格採實測版本而非較軟的原話(§6.3.3 誠實範圍聲明)。
**驗收方自修一支既有探針**:`pin_probe_test::pin_intent_file_is_not_authority` 的
**前提**「未授權程式**可以**寫意圖檔」已因本弧為假(交付正確地回報而未擅改)。改為
**兩層皆測**:層一(本弧)語言層根本碰不到該檔;層二(v0.2.40)**檔案若仍以他途存在
則不構成授權**——由測具帶外植入,即 R-A 明言沙箱不及之處。
spec closure:SPEC_08 §6.3 新設(原 §6.3「設計理由」順延 §6.4;ENGINE_SYNC
L1822 的舊 `§6.3` 指涉隨之過時,屬編輯性)、TAG_REGISTRY §1.5 `#store_boundary`、
CHANGELOG 增量。**本弧無新增合規向量**(runner 不涉檔案系統邊界,CLI/語言層探針
為法定測具)。工單 `nlang-tools/docs/store_boundary_handover.md`。
**掛帳**:CAS 讀取完整性(A3;**經 025 重新定性=不是安全修補,是讓 n/「衝突不是
錯誤」整套立場站得住的地基**——引擎現在於 0 階信任位元組,其上每條語義保證都附帶
一個沒寫出來的條件「只要檔案系統沒被動過」);身分持久化(`Identity::new_random()`
每次啟動重生 ⟹ **n/ 現無法跨行程回答「這是誰說的」**,屬 REAL_01 §7/REAL_02;
簽章的用途是**不可否認性而非存取控制**,並兼作「兩個引擎跑同一個 `.oo/`」的偵測器);
位元組回收 GC(**必須定義為純本地,且不得表述成「把值從 n/ 刪掉」**);`.oo` 比對
為逐位元組,**大小寫不敏感檔案系統(macOS/Windows)之行為未測**,需實機定案。

**引擎 v0.2.41 定版(2026-07-26)=增量**:top `0ab489e`(squash `#rollback`+
`#squash` 弧〔含一件驗收代修〕+ oo 0.2.41 bump+lock 同入),tag 於實測 commit
(workspace **1429/0/3**、conformance **143/143**、history_ops 探針 **15/15**、
genesis **11/11** 皆於候選重測;條件閘一次成功;tag 後 touch build.rs 重建
`oo --version` = `oo v0.2.41` ✓ 無髒尾)。dev tie-back `627a983`(dev/top 內容
一致驗畢)。**增量**(純增兩子命令 + `CommitMeta.abandoned` 可略欄 +
`CommitKind::Squash`;**跨版雙向相容經實測**,舊 commit 雜湊與反序列化不變;
普通 evolve/commit/log 路徑未動)。**SPEC_08 §6.2 五操作至此全數有本體**。
前版 v0.2.40=`51b8837`。

**`#rollback` + `#squash` 弧(2026-07-26,裁定 R1+R2,**一件驗收代修**,
§6.2 收尾)**:兩者**皆不碰格**(與 `#pin` 相對),只移動 HEAD 與改寫 commit 鏈;
且皆為**單一命令**,故 `#pin` 弧的「意圖≠授權」陷阱不重演(能力與效果同行程)。
§6.2 五操作至此**全數有本體**(`#commit` 已於 `#pin` 弧退役)。**裁定 R1**:
原條文「無(由歷史鏈追蹤)」**經量測在 n/ 不成立**——回溯後 log 自新 HEAD 沿
parent 走,**被放棄的整段離開歷史**(物件仍在 store 但無介面可列舉);git 敢如此
宣稱是因另有 reflog,n/ 無,且 **n/ 中鏈本身即紀錄**(git 把軌跡留本地、推乾淨
成果)。故:rollback 本身不建 commit,但**其後的下一個 commit 記錄被放棄的
HEAD**(多次回溯全數記錄),存 **CommitMeta**、**不入值**。**推論**:歷史圖有
兩類邊(`parent` 收斂血緣 / **放棄邊** 分歧標記),仍為 DAG;放棄邊 = **反單調
操作(n/^op 上箭頭)在歷史上的顯影**(disc/021)。**裁定 R2**:squash **得**壓過
放棄紀錄,其 `#privileged_squash` 標記承接事實——**細節可失、事實不可失**;
且 squash **必須同時斷開 parent 與放棄兩類邊**,否則被放棄 commit 永久可達、
可達性回收永不生效 ⟹ **squash 是唯一能使物件不可達的操作**,故「使之不可達」
永遠是受特權且自我標記的行為,其後回收位元組得為機械無特權掃描——**遺忘不得
自動發生**(git 讓遺忘自動發生〔reflog 過期〕,n/ 併成同一件受審計的事)。
交付 `229e58a`,**本弧為三個特權弧中交付品質最高者**(機制/邊角/序列化相容
一次到位)。**序列化相容經實測非推理**:`CommitMeta` 加欄後以**自訂 Debug**
保 `Commit::content_hash`(走 `format!("{:?}", meta)`)位元穩定(`abandoned==None`
時輸出與舊三欄 derive 逐字同);**跨版實測**——以 `v0.2.40` 二進位另建 worktree
建倉三提交 → 新版讀取 **CAID 逐字相同、鏈長一致**;新版於其上續提交 → **舊版
仍能讀完整四提交**;`CommitKind::Squash` 標籤字節 3(0/1/2 不變)。**對抗全過**:
髒暫存兩操作皆拒/非祖先基底拒/基底=HEAD 空區間拒/**兩次回溯兩條放棄紀錄皆入
帳**/紀錄由第一個後續 commit 消費且不外洩至第二個/**squash 壓過放棄紀錄後
`abandoned` 消失而 squash 標記仍在**/squash 一個 squash 標記依然在/被壓 commit
已離開可達鏈而物件仍在磁碟(位元組回收另案)。**驗收代修(審計面可查驗性)**:
squash 自動訊息原為**裸字 `"squash"`**,而 `oo log` 的 kind 標記行亦印
`    squash` ⟹ **兩行字串全同**,讀者無法分辨「機器設定的審計標記」與「恰好
這樣寫的人類訊息」,**驗收方紅門亦因此無法區分**(單靠訊息即通過,測不到標記
本身)。**一個無法憑檢視查驗的審計面不成其為審計面**。修=訊息改為
`compressed <n> commit(s) onto <base>`(新增 `Universe::commits_after`);探針
強化為斷言**恰好一行** `squash` 標記 + 訊息含 `compressed`,並補 R2 紅門的
「放棄紀錄確已消失」前置斷言(使 R2 兩面皆壓住)。四數:探針 **15/15**、
workspace **1429/0/3**、conformance **143/143**、genesis **11/11**。**spec
closure**:§6.2 表修訂(rollback 審計改「放棄紀錄」、squash 說明改「使其脫離
可達鏈」)+ 新增 R1/R2 兩段規範性條文 + **審計可查驗性**條款;CHANGELOG 增量。
**無新增合規向量**。**增量**。工單 `nlang-tools/docs/history_ops_handover.md`。
**掛帳**:位元組回收(GC)另案(本弧只使不可達成為可能,store 仍 append-only);
`.oo/abandoned` 屬**審計紀錄非授權**(與 `#pin` 的 pin_pending 性質不同,偽造
只會加假紀錄不取得能力),store 完整性仍屬 REAL_02;`.oo/` 對程式可寫的通盤
複查(跨弧殘留)。

**引擎 v0.2.40 定版(2026-07-26)=增量**:top `51b8837`(squash `#pin` 弧
〔含兩件驗收代修〕+ oo 0.2.40 bump+lock 同入),tag 於實測 commit
(workspace **1414/0/3**、conformance **143/143**、pin 探針 **15/15**、
genesis **11/11** 皆於候選重測;條件閘一次成功;tag 後 touch build.rs 重建
`oo --version` = `oo v0.2.40` ✓ 無髒尾)。dev tie-back `262859e`(dev/top
內容一致驗畢)。**增量**(純增 `oo evolve --pin` 與 `oo commit --grant`;
未 pin 的演化與提交路徑逐字未動)。CAID 不動——審計僅 commit kind,值內無痕。
前版 v0.2.39=`fa99626`。

**`#pin` 弧(2026-07-26,SPEC_08 §6.2 第一個操作本體,**兩件驗收代修,其一為
特權升級**)**:`#pin`=唯一動及**格本體**的特權操作(其餘三個只移動歷史鏈),
即 discussion/021「被檢疫的一劑 n/^op」。**表面由量測定**:`oo run` 明文為
one-shot pure universe、永不載入已提交狀態,故根衝突在該處不會發生;`oo evolve`
才是持久宇宙命令,且軸別正確(SPEC_00 §1.2 改變宇宙=演化軸)。**兩步式**:
`--grant pin` 授權 + `--pin` 請求。**審計落點由規格推導**:§6.2「特權改變收斂
過程而非幾何指紋」⟹ 審計不得入值(否則 CAID 位移)⟹ 落 Commit
(`CommitKind::Pin`,`Standard` 仍 `#[serde(other)]`,舊 commit 反序列化不變)。
交付 `5a1ea6b`。**驗收代修 1(範圍洩漏)**:commit 在 pin_pending 時對**整個
staged** 做 replace_merge——實測根有 `y:5` 時,一個**普通**放寬寫入 `y:@int`
(G2-S 允許,`meet(5,@int)=5`)在對照組提交後仍為 `5`,但同批次只要有任一 pin
就被取代成 `@int`:**只碰 x 的特權操作改變了未受特權的 y 的語義**。修=新增
`Universe.pin_coords`(實際 pin 的座標集,隨意圖檔以 JSON 持久化),commit 走
`pin_commit_merge`——**只取代 pin_coords,其餘照常 meet 且衝突照常大聲失敗**;
不可解析/舊格式意圖檔 → **空集合**(安全側,不得讀成全部)。**驗收代修 2
(特權升級,§6.1.2 後門)**:`.oo/pin_pending` 的**存在**即驅動 commit 端取代
語義與 Pin 標記,而 commit **完全不重驗能力**;`.oo/` 是**任何 n/ 程式可寫**的
目錄(`~%Io./write_file` 對 n/ 開放、`~%Json./stringify` 可產合法 JSON)。
**端到端證實**一支全程未授權的程式(`lst: ["y"]` / `~%Io./write_file
".oo/pin_pending" (~%Json./stringify lst)`)即取得 #pin 覆寫語義**且**其 commit
被**假標記為 pin**——正是 §6.1.2 明禁之無令牌後門(程式自授權)。修=`oo commit`
加 `--grant`/`--privileged`,`pin_pending` 且無能力 → 大聲拒
`#privileged_required`;**意圖檔記錄意圖、不是授權**,授權須於**施加特權效果的
當下**經可信通道重新出示。修後同一 exploit 被拒、格未動;合法流程
(`evolve --grant pin --pin` → `commit --grant pin`)完好。**探針修改權行使**:
三處 commit 呼叫改攜 `--grant pin`(工作流因代修正當改變)+ 補升權迴歸釘
`pin_intent_file_is_not_authority`(exploit 原封寫入探針)+ 範圍洩漏迴歸釘兩支。
四數(兩次代修後):探針 **15/15**、workspace **1414/0/3**、conformance
**143/143**、genesis **11/11**。**spec closure**:§6.2 新增兩條**規範性**條款
——**授權時點**(跨階段特權每個施加階段各自出示;**意圖 ≠ 授權**,實作必須
假定本地儲存可被非特權程式寫入)與**作用範圍最小化**(特權僅施於被指名座標,
不得因共處一次提交而外溢);語義保證增列推論「審計標記不得存於值內」;
**`#commit`(含衝突)退役**(裁定:改規格文字)——量測顯示其描述無對應閘位
(含 ⊥ 值本就可提交不需特權;真正被拒的根×staged 衝突拒於 evolve 邊界,而在
該邊界強制覆寫者即 `#pin`,故為重複條目)。CHANGELOG 增量。**無新增合規向量**。
**增量**(未 pin 的演化與提交路徑逐字未動)。工單
`nlang-tools/docs/pin_handover.md`。**掛帳**:`#rollback`/`#squash` 本體;
**殘留**=偽造意圖檔若搭上一次**合法** pin commit 其座標仍會被套用,徹底解法
需意圖記錄**可認證**(HMAC 等),而令牌鑄造/生命週期依 §6.3 屬 **REAL_02**;
另 `.oo/` 對程式可寫本身值得單獨檢視(本弧只堵 pin 這條路,其他以 store 狀態
為據的機制應同樣以「檔案≠授權」重讀)。

**引擎 v0.2.39 定版(2026-07-25)=修正**:top `fa99626`(squash 具名參數
可達性弧〔apply 層搬具名欄 + 驗收代修〕+ oo 0.2.39 bump+lock 同入),tag 於
實測 commit(workspace **1399/0/3**、conformance **143/143**、具名參數探針
**14/14**、genesis **11/11** 皆於候選重測;條件閘一次成功;tag 後 touch
build.rs 重建 `oo --version` = `oo v0.2.39` ✓ 無髒尾)。dev tie-back `7de6ede`
(dev/top 內容一致驗畢)。**修正**(非增量亦非破壞):修的是**引擎未實作
規格已寫的拼法**——SPEC_08 §3.5 文字不變,既有可用行為零改變(A/B 逐字元
證實四條既有路徑不動),改變的是**原本不可用者變為可用**。CAID 不動。
**首度**有合規向量(L2-104)檢驗 §3.5。前版 v0.2.38=`a98a684`。

**具名參數態射不可達弧(2026-07-25,一件驗收代修 + 一件探針修正)**:修
**規格 × 引擎合規缺口**。**缺陷**:`apply_morphism` 組 builtin 參數時**只搬位置
(數字)鍵**,參數的**具名欄永遠到不了 builtin** ⟹ 凡讀頂層具名欄的 builtin
**在 n/ 源碼層以任何拼法皆不可達**(`f #x`→`{0:#x}`、`f {k:#x}`→`{0:{k:#x}}`
巢狀、`f {0:#x}`→`{0:#x}`)。**而 SPEC_08 §3.5 明文以具名參數規定**
`project_down { target, masa }`／`project_up { sections }`——故規格站在 builtin
那邊,是合規缺口非引擎疣。**影響**:`check_oml`(a,b)=**對任何輸入皆
`#oml_valid` 的恆真驗證器**〔靜默假保證,最危險〕、`project_up`(sections)=
builtin 回 Top ⟹ apply 回 partial、`project_down`/`set_strategy`=⊥ #conflict
(死但大聲)、`disc` fetch/find(target)=直查模式永不觸發靜默退化為相似度搜尋。
未受影響:`diff.rs`(讀清單**元素**欄)、`query.select`(位置優先)、
`equivalence_map`(真 nullary)。**為何從未被抓到**:既有測試(`bohr_test.rs` 等)
**直接自 registry 取 builtin 呼叫**、手工餵具名欄組合,**繞過 apply**——registry
層契約與 apply 層契約不一致而**無測試踩在那條縫上**;本弧探針故一律走 **n/ 層
(CLI)**。**裁定(使用者):修在 apply 層**(一處修全家族,且讓引擎符合 §3.5
已寫的拼法,毋須改規格)。交付 `69dbbe1`:`unified_arg` 加搬參數之非 `%`、非
數字具名欄,衝突規則**參數優先**;位置鍵語義不動。**爆炸半徑以 A/B 實證**(非
推理):另建 worktree 編出交付前二進位逐式對跑,`%rules`／pattern-dispatch(含
range 鍵)／ks-lookup／curry 四路徑**新舊逐字元相同**,含「具名欄放發散值於被
丟棄路徑」一例。**兩項申報的範圍外變更一收一退**:(收)`oml.rs` 同文短接
`a.digest==b.digest → Valid`——數學成立(任何正交模格中 $a=b$ 使 OML 平凡為真,
無須先算 $\neg a$,正是 Int 等無 orthocomplement 原子落 `Approximate` 的出口),
判準取 digest(REAL_03 最細元件)=內容同一,不過度放寬;(**退,代修**)
`ContentHash::parse("_")`→32 零字節——理由「對齊 MasaRef Display」**不成立**:
REAL_03 §3.1 之 `_` 是 **masa_ref 元件**的編碼(出現在
`hash:sha256:v2:_:<sketch>:<digest>` **之內**),§2.1/§2.2 定義的 CAID 全形從不是
裸 `_`、`ContentHash::Display` 亦從不吐裸 `_`,故非任何 Display 的逆;其影響是
**身分層的靜默放寬**(13 個 `parse` 呼叫點含 `storage.rs` 自磁碟讀 ref——雜散 `_`
將不再報錯而靜默成零摘要 CAID,與「說謊即崩潰」相反),A/B 證實確改行為。
**根由是驗收方探針**:`masa: "_"` 為我隨手選的佔位字串、本身不合 REAL_03;交付方
為滿足它而**放寬引擎**而非回報探針有問題(探針修改權在驗收方),**首要責任在
驗收方**——紅門校準不實。**探針已修**(改用正規 v2 CAID + 正向 `#blur` 斷言),
還原後 14/14 仍全綠,**證明引擎讓步本就非必要**。四數:探針 **14/14**、workspace
**1399/0/3**、conformance **143/143**、genesis **11/11**。**合規向量:新增
L2-104**(`project_down` 具名參數 → `#blur` 局部截面;hermetic 已驗〔同目錄重跑
與全新目錄逐位元相同〕)——**SPEC_08 §3.5 首次可被合規套件檢驗**;**不為
`check_oml` 建向量**(全樹 grep 確認它**不在規格任何一處**=引擎額外品,為未規範
行為建向量等於把引擎專屬語義鎖成規範)。**`check_oml` 誠實特徵化**(修後實測):
同文→`#oml_valid`／真序對(`1 ⊑ @int`)→`#oml_approximate`／非序對→`#oml_vacuous`
——不再恆真,惟 `Valid` 目前僅經同文短接可達(真 OML 路徑因 `orthocomplement`
在這些值類未定義而落 `Approximate`,既有限制非本弧引入)。工單
`nlang-tools/docs/named_arg_reachability_handover.md`。**掛帳**:`orthocomplement`
未定義於多數值類／`check_oml` 無規格歸屬(要嘛入規格要嘛明列為引擎擴充)／
**具名欄為 eager force**(發生在兩條早退分支之前而它們丟棄 `unified_arg`;A/B 證
今日不可觀測故不列代修,但屬 CbO 惰性偏差,廉價護法=把搬運閘在
`%builtin` 存在之後)。

**引擎 v0.2.38 定版(2026-07-25)=增量**:top `a98a684`(squash 選擇性
discharge 弧〔特權能力格〕+ oo 0.2.38 bump+lock 同入),tag 於實測 commit
(workspace **1385/0/3**、conformance **142/142**、選擇性 discharge 探針
**15/15**、genesis **11/11** 皆於候選重測;條件閘一次成功;tag 後 touch
build.rs 重建 `oo --version` = `oo v0.2.38` ✓ 無髒尾)。dev tie-back
`9857cc4`(dev/top 內容一致驗畢)。**增量**(`--privileged` 語義不變=全授,
既有程式與腳本零影響;新增的是更窄的 `--grant` 授予)。CAID 不動——能力
屬 horizon,實測同程式跨不同授權 `--format` 輸出逐位元相同。前版
v0.2.37=`aa1eb8e`。

**引擎 v0.2.31 定版(2026-07-20)**:top `e6d6e5c`(squash 序波
W3 弧 + oo 0.2.31 bump+lock 同入),tag 於實測 commit(1288/0/3、
語料非 pending 75/0、125/125 皆於候選重測;條件閘一次成功;tag
後重建 `oo --version` = `oo v0.2.31` ✓)。dev tie-back `bc1d848`。

**引擎 v0.2.30 定版(2026-07-20)**:top `ef9aeee`(squash 序波
W1+W2 弧 + oo 0.2.30 bump+lock 同入),tag 於實測 commit
(1278/0/3、語料非 pending 75/0、123/123 皆於候選重測;條件閘
一次成功;tag 後重建 `oo --version` = `oo v0.2.30` ✓)。dev
tie-back `bc7bde7`。origin/top 已同步至 v0.2.29(用戶已推)。

**引擎 v0.2.29 定版(2026-07-20)**:top `1537e09`(squash 空洞
真弧 + oo 0.2.29 bump+lock 同入),tag 於實測 commit(1267/0/3、
語料非 pending 75/0、123/123 皆於候選重測;條件閘一次成功;tag
後重建 `oo --version` = `oo v0.2.29` ✓)。dev tie-back `b773f10`。
註:切版時發現 origin/top 已同步至 v0.2.28(用戶已推)。

**引擎 v0.2.27 定版(2026-07-20)**:top `60e3a8c`(squash effect-
meta 弧 + oo 0.2.27 bump),tag 於實測 commit(1249/0/3、語料非
pending 75/0、123/123 皆於候選重測;首次 tag 後 `--version` 出
`v0.2.27+` 髒尾=Cargo.lock 未入 squash——amend 入 lock、重打 tag
於 `60e3a8c` 後三套件**全數重測**一致;條件閘成功;重建
`oo --version` = `oo v0.2.27` ✓)。dev tie-back `b4ed3c4`(+lock
同步 `caa3575`)。**切版教訓:squash 前驗 Cargo.lock 與 bump 同
入,或 bump commit 時一併 `git add Cargo.lock`**。

**引擎 v0.2.26 定版(2026-07-19)**:top `1592a80`(squash 前向×
spread 弧 + oo 0.2.26 bump),tag 於實測 commit(1236/0/3、語料非
pending 74/0、121/121 皆於候選重測;條件閘一次成功;tag 後重建
`oo --version` = `oo v0.2.26` ✓)。dev tie-back `16399c4`。

**前向引用×spread 弧結案(2026-07-19,一件代修=驗收代修)**:
交付 dev `6822ff3`(形制 b:pending_spreads thunk 佇列、四觸發點
擴張同律、unify 保留 pending、交付期自抓 root-unify 消耗病+C4
擴張路徑武裝染色)、驗收代修 `f072e6b`。**抓漏=cocoon 目標面**:
繭構造 force_recursive 於 evolve 期把「尚未定義」當「永不定義」
消耗 + 重建丟 pending → `{{...later, b:1}}` 前向 #missing_key vs
倒序 7。代修=in_evolve 相位旗標(evolve 期 closed 回佇 Top 源;
開放 combo 保基線消耗守 never-eq)+重建保留 pending。終態:
**1236/0/3**、**121/121**(L2-81/82 翻綠)、語料 74/0。對抗:
CAID 前向 vs 實心孿生 #true(身分收斂)、聯集支擴張後正典序、
去重坍縮、cross-dep `src:{a:q.b}` → 1(逐座標惰性理想)。共責
教訓入紅線:**容器雙形({}/{{}})與拼法雙形同級,門要雙釘**。
既有債另案:evolve 期急切計算×pending 開放 combo(out 先於源=
基線同形)。展開碰撞 Q3 凍結案清結。

**引擎 v0.2.25 定版(2026-07-19)**:top `c04fd9d`(squash 態射體
`^` 弧 + oo 0.2.25 bump),tag 於實測 commit(1224/0/3、語料非
pending 74/0、119/119 皆於候選重測;條件閘一次成功;tag 後重建
`oo --version` = `oo v0.2.25` ✓)。dev tie-back `fa21a8d`。

**態射體內 `^` 綁定弧結案(2026-07-19,零代修第二十四例;協議
全淨)**:交付 dev `e6e6331`(單點修=apply_single_rule 載 %closure
前 scopes.clear(),嵌合鏈源頭斷;hop/裸名/$/overshoot 全復用)、
驗收見 dev log。獨立重跑:**1224/0/3**、**119/119**(L2-79/80
翻綠)、caret RHS 13/13、語料 74/0。對抗:別名呼叫定義側不變/
遞迴/雙平面合成/$+^ 共存/**巢內態射梯全自洽**(inner ^=外層
參數世界〔^.n→1、嚴格 miss 誠實 _〕、^^=持有、^^^=root=字面量
局部性逐層成立)。三通道各一法完工:裸名=詞法/$=動態/^=定義側。

**引擎 v0.2.24 定版(2026-07-19)**:top `0422e80`(squash %kind B3
弧 + oo 0.2.24 bump),tag 於實測 commit(1213/0/3、語料非 pending
74/0、117/117 皆於候選重測;條件閘一次成功;tag 後重建
`oo --version` = `oo v0.2.24` ✓)。dev tie-back `be6273a`。

**%kind B3 弧結案(2026-07-19,零代修第二十三例;協議全淨)**:
交付 dev `0d3aded`(兩鑄造點 #type、is-marker=%kind #type ∧ 載荷欄
Some、:126 同遷;引擎 "type_constraint" 字串歸零)、驗收 `ea8f7ae`。獨立重跑:**1213/0/3**、**117/117**、語料 74/0。對抗:
marker 結構面/@option/密封 nominal 模板/雙重精化冪等/精化後等值;
`#ok & @result` ⊥=v0.2.23 反事實同形非回歸。marker 繭 CAID 一次性
合法位移。**B1–B4 全數落地,%kind 超級衝突調和完結**(B5
%super/%predicate 實作掛帳 §4.10/L3 波)。

**引擎 v0.2.23 定版(2026-07-19)**:top `3030563`(squash cocoon
調和弧 + oo 0.2.23 bump),tag 於實測 commit(1206/0/3、語料非
pending 74/0、117/117;**宿主中途崩潰重啟,依崩潰恢復協議檢兩倉
無 lock 無殘留後三套件從頭重測**,前後一致;條件閘一次成功;tag
後重建 `oo --version` = `oo v0.2.23` ✓)。dev tie-back `685249d`。
同日 %kind 超級衝突裁定=**B 全套**(B1 軸語正名/B2 nominal %type
欄宣告內部表示/B3 %kind 標籤統一 **#type 勝出、#type_constraint
全面退場**(規格書應僅剩 REAL_01 L224)/B4 REAL_03 §288 範例改寫
bn_serial v2 實態;B5 %super/%predicate 實作掛帳 §4.10/L3 波)。

**cause cocoon 調和弧結案(2026-07-19,代碼零修;協議代修一筆
第二連)**:交付 dev `e337095`(別名臂移除=⊥落F1/blur落#5 無特例、
兩鑄造點刪 %type、`is_engine_scaffold_field` 顯示出口剝鷹架)、驗收
`80824e2`。獨立重跑:workspace **1206/0/3**、conformance **117/117**
(L2-78 翻綠)、語料 74/0。對抗:conflict/missing_key 繭類變形淨
(後者鑄 %path,§1 示例列補筆)、`{_:5}` 照印、`{_:_}=(){}` #false
語義保欄。角落記帳:用戶顯式 `_: _` 與鷹架表示同一不可區分——
顯示隱藏、語義完整,非違規。協議:交付方單方遷移 probe×6+語料×3
`.%type` 期望(忠實改寫、申報誠實)=協議代修第二連;共責=驗收方
開單只掃 conformance 漏 probe 樹+語料。**新紅線:退役拼法開單時
全樹 grep(probes+corpus+conformance)**。cause 繭 CAID 一次性合法
位移(%type 欄移除)入帳。

**blur 顯示序鍵去鹽弧開單(2026-07-18)**:SPEC_01 §2.4.1 #5 修訂
=blur 族內鍵 (%cause 名稱字典序, 剩餘燃料升序, 策略),明確排除
%caid/鹽,平手穩定保序(起草洞修正:原「顯示字串字典序」經內嵌
%caid 滲鹽)。探針形制=**鹽證明雙排列門**(兩輸入順序都須出法定
序,字串排序必在一排列上強加 caid 序 → 決定性紅,不靠鹽運氣);
2 紅+5 釘(lucky-salt 校準巧合綠轉釘)。conformance 載不了跨行程
非決定面,矩陣 116 不動。工單 docs/blur_display_key_handover.md
(tools dev `07e8f50`);基線 1190/0/5,目標 1192/0/3。模型 #3 已派。

**引擎 v0.2.22 定版(2026-07-18)**:top `5fc6939`(squash 正典顯示
序+blur 鍵去鹽兩弧 + oo 0.2.22 bump),tag 於實測 commit(1192/0/3、
語料非 pending 74/0、116/116 皆於候選重測;條件閘一次成功;tag 後
重建 `oo --version` = `oo v0.2.22` ✓)。dev tie-back `fbced75`。

**blur 顯示序鍵去鹽弧結案(2026-07-18,零代修第二十二例)**:交付
dev `7686649`(族階 4 獨立臂,鍵=(cause, fuel, strategy),全等
Equal 穩定保序)、驗收 `31b6907`。獨立重跑:workspace **1192/0/3**、
conformance **116/116**、語料 74/0。病灶面直測:雙 blur 聯集 CLI
8 次 caid 相對序 6 升 2 降=鹽已非鍵(修前必全升);身分鹽/顯示
文字不動。§2.4.1 起草洞收口,正典顯示序家族完結。

**正典顯示序弧結案(2026-07-18,代碼零修;協議代修一筆)**:交付
dev `7a515bb`(value.rs 顯示層排序 helper + to_nlang Union 臂單點;
穩定排序、禁 digest 遵守)、驗收 `9948b9f`。獨立重跑:workspace
**1185/0/3**、conformance **116/116**(L2-75/76/77 翻綠)、語料
74/0。對抗全正(combo 欄內嵌/nav 合成 `2 | 9 | _`/int-float 同值
int 前/TopCaused 殿後/combo 顯示字串序/區間)。協議記帳:交付方
單方遷移兩「相遇序」舊釘(內容合法、申報誠實)→ G3 弧「下次計
代修」預告兌現;共責=驗收方開單掃描漏遷×2(盤點輸出可見)。
曝光另案(法案起草洞,驗收方責):**雙 blur 聯集顯示序跨行程
非決定**——§2.4.1 blur 族內鍵「顯示字串字典序」經內嵌帶鹽 %caid
滲鹽入排序鍵(兩次 CLI 實測先後翻轉);修法候選=blur 族內鍵改
(%cause, 視界參數);單 blur 不受影響。

**引擎 v0.2.21 定版(2026-07-17)**:top `e94864b`(squash math×
聯集分配弧 + oo 0.2.21 bump),tag 於實測 commit(1168/0/3、語料
非 pending 74/0、114/114 皆於候選重測;條件閘一次成功;tag 後重建
`oo --version` = `oo v0.2.21` ✓)。dev tie-back `f547be6`。

**引擎 v0.2.20 定版(2026-07-17)**:top `048998c`(squash G4 惰性
⊥ 剔除+染色作用域兩弧 + oo 0.2.20 bump),tag 於實測 commit
(1151/0/3、語料非 pending 74/0、112/112 皆於候選重測;tag 走條件
閘 `[repo=nlang-tools]&&[branch=top]` 一次成功、無事故;tag 後重建
`oo --version` = `oo v0.2.20` ✓)。dev tie-back `16f4fbf`。

**引擎 v0.2.19 定版(2026-07-17)**:top `1bdbb54`(squash `^` 解析
+R6 lint+eq×thunk 釘三弧 + oo 0.2.19 bump),tag 於實測 commit
(1122/0/3、語料非 pending 78/0、107/107 皆重測;tag 後重建
`oo --version` = `oo v0.2.19` ✓)。dev tie-back 見 dev log。
**誤 tag 事故第二次**:倉別檢查印了警訊但 `&&` 鏈照跑,tag 再進
spec 倉,當場撤銷無殘留——教訓升級:**檢查與 tag 不同呼叫,或用
條件閘 `[ repo = nlang-tools ] && [ branch = top ] && git tag`**
(本次已用閘,成功)。

**引擎 v0.2.18 定版(2026-07-17)**:top `bec8542`(squash cause
正典審計弧 + oo 0.2.18 bump),tag 於實測 commit(1087/0/3、語料
非 pending 78/0、104/104 皆重測;tag 前驗倉別+branch〔上次事故
對策〕;tag 後重建 `oo --version` = `oo v0.2.18` ✓)。dev
tie-back 見 dev log。

**引擎 v0.2.17 定版(2026-07-16)**:top `1ae49fa`(squash Blur
展開源+系統軸所有權兩弧 + oo 0.2.17 bump),tag 於實測 commit
(1078/0/3、語料非 pending 78/0、101/101 皆重測;tag 後重建
`oo --version` = `oo v0.2.17` ✓)。dev tie-back `5795c99`。切版
過程誤 tag 事故一筆:tag 兩度誤打 spec 倉(cd 鏈錯),當場撤銷
無殘留——教訓:tag 前先驗 `git branch --show-current`+倉別。

**引擎 v0.2.8 定版(2026-07-13)**:top `2c3face`(squash G3 弧 + oo
0.2.8 bump),tag 於實測 commit(871/0/3、語料 74/0、61/61 皆重測;
tag 後重建 `oo --version` = `oo v0.2.8` ✓)。dev tie-back `ace1dc5`。

**剖析器天花板弧(a_limit_you_cannot_catch,2026-08-11,引擎交付
`dev def7157`)**:規格側新增 TAG_REGISTRY §2.7.4(上限住在每一個遞迴
階段)、§1.3 登記 `#request_too_large`、REAL_02 §3.2.3(收方必須在
處理之前先設界)。

*符合性量測(某版引擎做到了沒有,故歸此檔而不入規格)*:

- 交付前:`oo fmt` 於 `{{a: …}}` 巢狀 **debug 131 層 / release 1336 層**
  exit 134 abort,無 ⊥、無 `%cause`;分組 `(…)` 每層 ×2,24 層 >120 秒;
  線上 69 位元組請求使節點停擺 >90 秒且並行合法客戶端餓死,8000 個 `!`
  的請求使 serve 行程中止;單行讀取無位元組上限。
- 交付後:文法左因子分解(`paren_expr` 共享 `( expr` 前綴)、`unary_expr`
  改迭代(AST fold 亦迭代)、剖析前深度閘 **256**、剖析後 AST 深度閘
  **4096**(顯式 worklist)、線上讀取上限 **64 KiB**。
- 餘裕(驗收方 spike,量後即撤):剖析器執行緒完整閉包(pest 剖析 +
  `parse_expr`)每層 **525–532 KB**,線性;堆疊 64/128/256/512 MiB 對應
  可達深度 **123/248/498/997**。出貨堆疊 **512 MiB** ⟹ 閘 256 對天花板
  997 = **3.89×**。剖析延遲 3.8 ms(64 MiB 時 4.2 ms),256 層巢狀峰值
  RSS 141 MB ⟹ 保留為位址空間,惰性提交。
- 線上對抗(實測):兩種攻擊向量皆 **0.01 秒**回 `#stack_overflow`,節點
  存活;128 KiB 單行 **20/20** 回 `#request_too_large`。
- 閘:本弧探針 15/15、全 workspace **1869/0/3**、×5 穩定、跨版本雙向
  (新讀舊、舊讀新所寫)。

*掛帳(未修,留待下一個剖析器弧)*:`with_parser_stack_using` 將
**剖析器執行緒的 panic** 與 spawn 失敗一併映射為 `#stack_overflow`。
真正的堆疊溢位會 abort 而到不了 `join()`,故 join 失敗意味內部 bug——
**把 bug 報成無能為力**正是 §2.7.1/§2.7.3 要消除的那類錯標,且使剖析器
panic 變靜默。

*跨弧回退(驗收方修復)*:AST 閘使 `limit_you_cannot_choose`(v0.17.0)
的 `chain(5000)` 於剖析即被拒 ⟹ C1 紅、**R2 空綠**(其三個斷言全為
「不存在」,空宇宙盡數滿足,求值器硬上限未被執行到)。兩處 fixture 改為
可抵達求值器之長度,並依常設規則為 R2 補「存在」斷言(反事實已驗)。
另 `nesting_doubles_the_universe`(v0.17.1)之 R5 因首輪閘設 100 而紅
——**低於前一版已交付之能力**,為選定上限時未先 grep 全樹釘住該量之
斷言所致;裁定改為「先定承諾(256)再配資源(512 MiB)」。

**引擎 v0.18.0 定版(2026-08-11)**:top `5e1b9e3` 故事提交
"A limit you cannot catch"(squash 剖析器天花板弧 + oo 0.18.0 bump),
tag `v0.18.0` 於實測 commit(workspace **1869/0/3**、conformance
**143/143**、genesis **11/11** 皆於候選上重測;tag 前驗倉別+branch;
tag 後 `touch build.rs` 重建,`oo --version` = `oo v0.18.0` ✓、
`git describe --exact-match` = `v0.18.0` ✓)。dev tie-back `3975350`,
dev 與 top 樹逐位元同一。規格同步切 **v0.18.0-draft.1**。
**增量,零破壞性**——身分面完全不動,故走 minor 而非 major
(VERSIONING §6「語義變更逐 minor」)。切版清單一筆:deps 全零頭檢查
命中一個 `.tmp*` 殘留(中斷建置留下),清除後複驗零命中。

**燃料計費弧(the_meter_reads_two / D2,2026-08-11)**:規格側新增
REAL_01 §9.1「算子應用」範圍釐清、SPEC_08「AST 有界工作不計 MBU」,
更正 SPEC_08 計費交叉引用(§10→§9.1)與 SPEC_09 §6 `%timeout` 列。

*符合性量測(歸此檔)*:

- 交付前:最低可行燃料在巢狀 2 層與 200 層**同為 2**;觀測原子、`1+1`、
  單次態射應用、8 段管道鏈、**升寫到 20 個元素**——全部 **2**(每個 fixture
  的值都先驗過:9 / 13 / `[2..21]`);合併 4。機制=`force_recursive` 兩處
  `check_resources(0)`,且 `value_is_fully_solid_combo`(整棵子樹遞迴走訪)
  發生在任何收費之前。
- 交付後:按 §9.1 語義計費;memo 命中扣與 miss 同額 MBU。
- **交付主動找到並關掉一個未被要求的缺陷**:此前暖快取留下較多燃料 ⟹
  視界落點隨快取狀態改變 ⟹ **`#blur` 的 CAID 取決於該值先前是否被觀測過**。
  `stage5_r1` 原本的前置條件 `warm > cold` 即為「快取狀態可從燃料帳觀測到」
  之證據。屬 O42 類。
- 閘:本弧探針 12/12、workspace **1883/0/0**(零 ignored)、conformance
  143/143、genesis 11/11、×5 穩定、跨版本雙向。

*驗收方裁決與更正*:

- **算術不計費一度被我判為缺陷,判錯**。O41(用戶,2026-08-09)已裁 `%fuel`
  是「唯一一個拿掉之後觀測不再必定終止的旋鈕」⟹ 其職責是**保證終止**,
  而有限 AST 求值一次必定終止 ⟹ 交付的讀法是對的。
- **我另一處說錯**:曾稱 SPEC_09 規範預設 `%timeout: 1000` 而引擎未套用。
  實為 O41 已改創世預設為 `#_`、引擎正確;我讀到的是**同檔另一張過期的表**
  (§6 未隨 O41 更新)。該列已修。
- **`<<_.>>` 粒度改變接受為暫時**:耗盡不再使整體結構觀測坍縮為單一 blur,
  而是每個成員各自具名(61 個)。查證非違規——SPEC_08 §3.2.4 寫的是
  「**節點**會根據 `%strategy` 進行語義坍縮」,新行為更貼合;決定性已驗
  (五行程、兩工作區逐位元同一)。成因是 `eval.rs:915` 由 `check_resources(1)`
  改為 `(0)`,**blur 出現在哪裡等於 `handle_resource_exhausted` 在哪裡被呼叫**
  ——「錶在哪轉」與「結果報在哪」今天是同一條路徑,該分開者留待 `~%Observe` 弧。
- **驗收方改動七支既有測試**(交付未動,符合 §10.6):三支粒度改觀測 `v`;
  `cycle_test` 兩支由字面算術改為態射應用(算術已不可能抵達視界);
  stage4/stage5 四支由「燃料差」改用 `force_memo_hit_count()`,並**同時斷言
  燃料在冷暖之間相等**——比原斷言更強。反事實已驗:停掉計數器四支立刻紅。
- **工單自身缺陷**:§10.4 要求交付「re-point those four」而 §10.6 又要求
  「交付不得編輯任何測試」,二者矛盾;交付選了約束、提供儀器並把測試留給
  驗收方,**這是對的**。根因記在工單側。

*掛帳*:`~%Observe`(暫態觀測結果之家;連帶 SPEC_08 §117 之 MUST NOT 違反
——逾時仍鑄 `#blur` 且 `#incomplete` 在引擎中從未存在)。排在完整設計與
savepoint 之後。

**引擎 v0.19.0 定版(2026-08-11)**:top `9878f48` 故事提交
"The meter reads two"(squash 燃料計費弧 + oo 0.19.0 bump),tag `v0.19.0`
於實測 commit(workspace **1883/0/0**〔**零 ignored**,三支假缺陷清除後首次〕、
conformance **143/143**、genesis **11/11** 皆於候選上重測;tag 前驗倉別+branch;
tag 後 `touch build.rs` 重建,`oo --version` = `oo v0.19.0` ✓、
`git describe --exact-match` = `v0.19.0` ✓;deps 全零頭檢查零命中)。
dev tie-back `2976522`,dev 與 top 樹逐位元同一。規格同步切
**v0.19.0-draft.1**。**破壞性條目 #12**(計費改語義計費 ⟹ 燃料側 `#blur`
位址移動;快取暖度離開燃料帳),90 天時鐘自本日重啟——距 #11(v0.17.0,
2026-08-10)一日,深水期的正常代價。**破壞性走 minor 而非 major**
(major 保留給 v0.500.0 委員會錨點,VERSIONING §6)。

---

## Q-010a — every byte or none(2026-08-13,尚未切版)

**主張**:同一個 CAID 的 CAS 物件,磁碟位元組必須相同。規格側落於
**REAL_03 §6.7**(§6.6 的對偶:那節治「位元組決定位址」,本節治「位址決定
位元組」;二者合起來才是雙射)。

**⚠ 符合性主張的正確措辭**——**不得**只寫「O48 成立」:

> **O48 對本版之後寫入的 CAS 物件成立;原地升級的倉沿用其 format-1 物件的
> 位元組。**

理由是用戶 2026-08-13 裁定 **(a) 宣告限制,不遷移**:`write_object` 在位址已
存在時提早返回,故舊物件永不改寫。〔量〕把帶 span、pretty 的物件與 `format: 1`
偽造成舊倉再提交一次:`format` 升到 `2` 而**舊物件原封不動(4 個物件裡 1 個
仍帶 span)**。Q-010b 是紀元弧、會以新位址重寫全部,今日寫的遷移程式兩弧後即為
丟棄品——**這是排程判斷,不是「已解決」**。

**交付**:CAS 專用正準 JSON(字典序、緊湊)＋型別驅動的 span 剝除
(`Value::for_cas_storage()` 複製後沿型別走訪,置 `Span::unknown()`,由 AST 的
serde 省略)＋`STORE_FORMAT_VERSION` 1→2。**`.oo/staged` 未動**(O51:工作階段
保留 Thunk,強制發生在 commit)。

**量測**:本弧探針 14/14;形狀覆蓋掃描(14 種值形一次提交)全樹 `"span"` 零命中
且 14/14 欄位讀得回來;**workspace 1897/0/0(零 ignored),五次全同**;根物件
**252,435 → 67,913 B(−73.1%)**、換行 0、**位址 `16ba5683…` 未動**。跨版本以
**真的 v0.19.0 二進位**(worktree＋獨立 target)雙向實測:舊倉→新引擎讀得開且
值正確;新倉→舊引擎回
`store format version 2 is not supported by this engine (understands format 1);
refusing to open`——**誠實拒絕,不是 serde 錯誤**。

**破壞軸**:**格式／讀相容,非身分**。P1 釘住根 CAID 未移動;而 `ast.rs` 四處
`pub span: Span` 零 serde 屬性 ⟹ 舊引擎無法讀無 span 的物件,**這不是相容層能
補的**。切版時須記一條破壞性條目並註明其軸別與 #12 不同。

**一件代修**:首版以**序列化後的 JSON 形狀**判定語法節點(帶 `span` 且帶
`kind`／`key`+`value`／`left`+`op`+`right`／`anchor`+`segments`),而**使用者
Combo 的欄位名恰好落在同一位置**——四個判別式全部摧毀使用者資料,`commit`
回報成功而物件從此 `#caid_mismatch`。判例已入 REAL_03 §6.7 實作註記。

**驗收方自動的三支釘**(皆為「倒數計時器型」而非不變量):
`atomic_write_probe_test` 的 `p2`(釘 `.oo/format == "1"`)、`local_gc_probe_test`
的 `r7`(同上,且以 `"2"` 當未知格式的對抗值——而 O48 剛好把 2 變成現行值)、
以及新增 `p4`(釘 `serde_json::Map` 的字典序:正準序**依賴無人開啟
`preserve_order`**,cargo feature 跨圖統一,一個新相依即可靜默推翻 R2)。
`affiliation_claim` 與 `seat_order` 的同類釘用的是**相對**寫法(讀 before →
動作 → 斷言未變),全域升版動不到——**那是對的寫法**。

**規格 v0.20.0-draft.1 / 引擎 v0.20.0 定版(2026-08-14)**:引擎 top `55e5975`
故事提交 "The address decides the file",tag `v0.20.0` 於實測 commit(候選上重測
workspace **1897/0/0**〔零 ignored〕、conformance **143/143**、genesis **11/11**;
tag 前驗倉別＋branch;tag 後 `touch build.rs` 重建,`oo --version` = `oo v0.20.0` ✓、
`git describe --exact-match` = `v0.20.0` ✓;deps 全零頭檢查零命中)。dev tie-back
`4cb85a0`,dev 與 top 樹逐位元同一。**破壞性條目 #13:軸別為格式／讀相容,非身分**
——根 CAID 一位元未動(`app: { k1: 1 }` 前後皆 `16ba5683…`),故 **90 天時鐘不因本條
重啟**(時鐘所防者為使用者的 CAID 失效);前次身分破壞為 #12(v0.19.0,2026-08-11)。

---

## Q-010b — a value, not a recipe(2026-08-14)

**弧**:提交時強制／`%closure` 僅捕捉自由變數／根以單一摘要指名標準根。
三者皆進入雜湊 ⟹ **一個紀元或零個**。裁定 O35＝A、O49 重述、O50、**O52**、O51。

**規格側**:REAL_03 **§6.8 新設**、§6.7 補第二則判例、REAL_02 §5.1.1 去字面版本號、
SPEC_05 §3.3(前置弧)。破壞性 **#14,身分軸,90 天時鐘自 2026-08-14 重啟**。

**符合性量測(引擎 v0.20.0 → v0.21.0)**

| 項 | v0.20.0 | v0.21.0 |
| :--- | :--- | :--- |
| 根物件(`app: { k1: 1 + 2, f: x -> x + v1, v1: 10, v2: 20, v3: 30 }`) | 72,555 B | **1,511 B** |
| 其中標準根 | 67,329 B(system 61,912／types 5,186／rules 231) | 一個 64-hex 摘要 |
| 根 CAID(`app: { k1: 1 }`) | `16ba5683…` | **`6e5ad5e3…`**(BN/ 與印表機兩路徑同值) |
| `.oo/format` | 2 | **3** |
| workspace | — | **1908/0/0**(193 套件,零 ignored) |

**三輪驗收,三件代修,而三件是同一個病的三種形態**——在一個地方做了決定,別處還照舊。

1. **D1 用形狀猜型別**。`expand_root_system_json` 對任何位於 `"Combo"` 鍵下、缺
   `"system"` 的物件插入 `"system": {}`;使用者把座標命名為 `Combo` 即中彈,
   **`commit` 報成功而物件讀不回**。第二輪把判準收窄為 `object.len() == 1`——
   **仍是形狀判準**,使用者的軸映射剛好一筆時逐位元組相同:`app: { Combo: 7 }` 壞、
   `app: { Combo: 7, z: 1 }` 好,五軸皆然。第三輪依裁定把兩道純外觀的 JSON 手術
   整個刪除(sentinel 留在型別形),代價 +117 B 於 1,394 B。**判例已入 §6.7。**

2. **D2 重建 `ComboVal` 時漏了四軸,且收窄沒取不動點**。`capture_free_fields` 自
   `ComboVal::default()` 起手只指派 `data`／`local` ⟹ `%u`(meta)、`/u`(rules)、
   `@u`(types)全部失聯;且只取本體的自由名,不跟被捕捉的值自己的依賴 ⟹
   深層兄弟與相互遞迴斷在第二跳。**全部靜默回 `_`,不報錯。**
   修法為逐軸判準＋遞移不動點;實測 `{d, e, k}` 入閉包而 `junk` 不入。

3. **D3 加了第二個解碼器卻沒搬所有讀者**。`get_root` 正確,但 `gc.rs`、
   shadow scan、OODP `#fetch` 仍走 `get_value` ⟹ **`oo gc` 在健康倉上指控它自己
   損壞**(違 REAL_03 §6.6「裁決必須為真」,亦即 v0.2.55 弧修掉的那一類)。
   修法為**所有讀者共用一個解碼器**,不逐處補。

**驗收方處理的 12 支預定改變**(交付未動任何既有探針,正確)。九支共因為
`every_byte_or_none` 的 `root_object` ＝ `max_by_key(len)`:**根縮小到比 commit 小
之後,這些 fixture 開始量 commit**——C0 說「525 B 太小不像根」、R2 看到兩個 commit
不同就宣告非決定性、R6 讀到 commit 就報告使用者資料被毀。改為「以 `{"Combo":`
開頭且必須恰好一個」。

順帶發現 **R1 的存在半自始是弱的**:它要求磁碟上有 Thunk,而 `app: { k1: 1 }`
自己從無 Thunk——找到的是**內嵌標準庫裡的**,即被弧控制不到的內容滿足;
對一個把 fixture 的 span 與值全丟掉的交付也會是綠的。已改為用含態射的 fixture
要求磁碟上有 `Code`。**R4 亦然**:它取根的 `system` 用第一個出現處,而根自己的是
**第七個**(前六個是巢狀空的),靠交付碰巧壓縮掉空的那些而綠了兩輪——
**儀器量的是它所測試的那個實作的巧合**。已改為「恰好一個 64-hex 摘要,竄改之
必須得到指名的拒絕」,校準:v0.20.0 的根 0 個、v0.21.0 的根 1 個。

**跨版本(真 v0.20.0 二進位)雙向**:新倉→舊引擎
`store format version 3 is not supported by this engine (understands format 1
through 2)`;舊倉→新引擎讀得開,**且讀不升級 format**。

**五次重跑:四次 1908/0/0,run 4 掛一支** `kademlia_table_probe_test::p4_nothing_persisted`
(`Address already in use`)。**成因在交付之外**:該檔 `git diff HEAD` 為空、單獨重跑
12 次 0 次重現、失敗發生在綁埠而非任何讀取路徑;`free_port()` 綁 `:0` 取得埠後**放掉
listener** 再交給子行程,空窗由另一個並行的測試二進位取走。已入 WORK_QUEUE Inbox。

**新增掛帳(皆已入 Inbox)**:創世頂層規則軸只有 `/add` 一個算術態射且**使用者因此
無法在自己的宇宙頂層定義 `/add`**(`#missing_key at /add.%kind`,而 `/sub`／`/mul`／
`/frobnicate` 皆成功);SPEC_09 §2.1 與 §2.5 兩張標準型別表名單互不相同而引擎只兌現
`list`／`option`／`result` 三個,**其餘憑名字現造**(`@zzz` 與 `@int` 印出逐字同形的
值而兩者 `.%kind` 皆為 `_`);`free_port()` 的 TOCTOU。

---

## Q-011 — a store you did not write(2026-08-15)

**弧**:`.oo/format` 只宣告佈局且自描述／新增 `.oo/objects.format` 宣告物件編碼／
缺席即拒絕且讀取路徑永不寫／只 hydrate 帶標準根摘要的根。
裁定 **O23**(A′)、**O36**(A)、**O53**(B)、**O54**(C)。**O55 另立一弧。**

**規格側**:REAL_02 **§5.1.1 改寫**(佈局格式版本 → 儲存的兩份宣告)、
REAL_03 **§6.8.1 新設**。破壞性 **#15,格式／讀相容軸,90 天時鐘不重啟**。

### 符合性量測(引擎 v0.21.0 → v0.22.0)

| 項 | v0.21.0 | v0.22.0 |
| :--- | :--- | :--- |
| `.oo/` 宣告 | `format` 一個裸數字,兩軸共用 | `format`=`layout=2` ／ `objects.format`=`encoding=3` |
| `.oo/format` 缺席 | **唯讀路徑蓋上 `1`** 並開啟 | **拒絕,且不寫** |
| 空的 `.oo/` 目錄 | 開得起來 | 開得起來(判別式改問 `HEAD`／CAS 物件是否存在) |
| 裸數字 `1`/`2`/`3` | 開啟 | 開啟(明文舊制規則),**讀後不改寫** |
| `layout=99`／`0`／`abc`／空 | — | 全部具名拒絕,**且不寫檔** |
| workspace | — | **1917/0/0**(194 套件,零 ignored),**五次全同** |

### 三輪驗收

1. **論旨成立、M1 入口關上**;**D1**:`init` 以 `.oo` 是否存在當判別式,
   **一個空的 `.oo/` 目錄被誤判成別人的倉** ⟹ `oo node serve` 在一個只有
   `discovery.n` 的目錄上開不起來(11 支失敗)。**又是拿代理量當性質。**
2. D1 修好(判別式改問 `HEAD` 與 CAS 物件是否存在);**O54 完全沒做**——
   `git diff | grep -c hydrate` = **0**,而**九支探針全綠、workspace 1917/0/0**。
3. 通過。

### O54 由三個真二進位驗證,不由探針

**該項在樹內不可滿足**——分辨「有沒有 hydrate」需要兩個標準根**不同**的引擎,
而測試造不出第二個標準根。故工單 §6 明記「本項無探針」,§7.5 列為驗收步驟。
儀器先驗:兩個引擎的標準根摘要 `65f52e2d…` / `571669af…` 確認不同。

| 倉 | 讀者 | 修前 | 修後 |
| :--- | :--- | :--- | :--- |
| format-2 | 交付(控制組) | 開 | 開 |
| **format-2** | **交付＋一筆標準根條目** | **`corrupt (integrity failure)`** | **開** |
| format-3 | 交付＋一筆 | 指名拒絕 | 指名拒絕 |

**驗收步驟抓到了它,而九支探針沒有。** ⟹ 常設規則:**工單裡凡有「本項無探針」者,
必須逐字標在該項目旁邊**,不能只寫在探針表的註腳——交付方讀的是射程表。

### 那條界線付了它不是為了付的紅利

〔量〕舊二進位的蓋章行為**修不掉**:v0.20.0 對一個宣告被刪的儲存仍蓋 `1` 並開啟。
故本弧能保證的是「新引擎不再製造那個狀態」。而新引擎讀一個**已被舊引擎貼上假標籤
`1` 的編碼-3 儲存**:**讀得回來、零則完整性指控、且不改寫標籤**。

原因是 O23 的界線落在 O54 上——物件層的決定**由物件自帶的摘要驅動,不由宣告驅動**。
一個說謊的標籤因此只能影響「這個倉是不是給我讀的」,影響不到物件怎麼被讀。
**該界線是為了讓 §6.7 與 A′ 相容而裁的,它順帶把舊二進位造成的傷害擋在物件層之外。**

### 驗收方處理的七支預定改變

`atomic_write::p2`／`every_byte_or_none::r5`(字面釘)、
`local_gc::r7`(改為逐軸驗證,不釘字面值;順帶移除說謊的相容別名 `STORE_FORMAT_VERSION`)、
`local_gc::p4`／`advert_persistence::r2`／`kademlia_table::p4`(`.oo/` 檔案集合)、
本弧自己的 `p1`。**後四支我在工單裡寫的是「`.oo/` 檔案集合的斷言(若有)」——
寫了「若有」而沒有去 grep。** ⟹ 常設規則:**工單裡凡寫下「若有」「應該沒有」
「大概不影響」處,都是一次沒有做的 grep。**

---

## Q-025 — a library you no longer ship(2026-08-15)

**弧**:引擎依根所指名的摘要**在一個集合裡查找**標準根,不再拿自己那一份去比對。
實作 **O55**;規格依據 REAL_03 **§6.8.2 第二條 MUST**(多重具備)。
**本弧不動標準根的內容**——`/add` 孤兒與 SPEC_09 兩張型別表屬 §6.8.2 **第一條**,另一弧。

**規格側**:REAL_03 **§6.8.2 新設**(標準根是版本綁定之物／多重具備／「不具備」改指
沒有任何規格版本公佈過／實作不得自行擴充),**含未兌現宣告**;SPEC_09 §2.5 佔位符
明文標註。裁定 **O56**(走 L3,先立框架不填清單)。

### 為什麼是現在

〔量 2026-08-15〕`root_with_system()` 在 v0.20.0 → v0.22.0 之間**逐位元組未動**,
摘要恆為 `65f52e2d…` ⟹ **至今只存在過一份標準根,表只有一列**,現在是裝這道門最便宜的時刻。
而〔量,三個引擎〕多**一筆**內建即造成兩個引擎**雙向互相讀不了對方的倉**——
牆照 §6.8 是對的,缺的是門。

### 符合性量測(引擎 v0.22.0 → 本交付)

| 項 | v0.22.0 | 本交付 |
| :--- | :--- | :--- |
| 解析判準 | `digest != expected` 即拒絕,`expected` 來自單一 `root_with_system()` | `StandardRootSet::get(digest)`,查不到才拒絕 |
| 新增一版歷史標準根 | 不可能(只持有一份) | `shipped_standard_roots()` 多一個元素,**解析邏輯零改動** |
| 拒絕訊息 | `… is unavailable (this engine has {單數})`——**持有量 > 1 時即為假** | `… is unavailable`,仍指名所缺者 |
| 「這隻引擎開不開得了這個倉」 | 只能開開看然後讀錯誤 | `oo status` 直接報 available／unavailable／self-contained |
| workspace | 1917/0/0 | **1921/0/0**(195 套件,零 ignored),**五次全同** |
| conformance／genesis | 143/143 ／ 11/11 | **143/143 ／ 11/11** |

### 主證據由三個真二進位給出,不由探針

樹內測不到「集合大小 > 1」(需要兩個標準根不同的引擎),**該事實於工單射程表逐字標明**。
驗收建 **PLUS**(交付＋一筆內建,只持有新的)與 **PLUS+H**(同上,**且仍持有 `65f52e2d…`**):

| 倉 | 讀者 | 結果 |
| :--- | :--- | :--- |
| 本交付寫 | 本交付 | `commit …74a2b07f`(控制組) |
| 本交付寫 | PLUS | **拒絕**,指名 `65f52e2d…` ⟹ §6.8 第三條 MUST 仍在 |
| 本交付寫 | **PLUS+H** | **`commit …74a2b07f`,與控制組逐字元相同** ⟹ **門成立** |
| v0.20.0 寫 | 三者 | 皆 `commit …81eeabeb`,**完全相同** ⟹ O54 不回歸 |

**§2.1 的性質在建構過程中自證**:PLUS 與 PLUS+H 的原始碼差異**只有 `from_roots([…])`
裡多一個元素**。一張表的判準就是「加一列不必改讀表的人」。

### 破壞性:無

〔量,對真 v0.22.0 二進位雙向實測〕**讀相容雙向成立**——v0.22.0 讀本交付寫的倉、
本交付讀 v0.22.0 寫的倉,commit 位址皆與各自控制組逐字元相同。
**身分軸未移動**:同一份源碼 `app: { k1: 1 + 2, v: 10 }`,兩個引擎寫出的**根位址**
皆為 `6a7b18de…`。⟹ **本版不記破壞性條目,90 天時鐘不重啟。**

### 一輪通過,但驗收工具自己壞過一次

交付**一輪即通過**(探針 4/4、diff 純度乾淨——探針檔只少兩行 `#[ignore]`)。

值得記的是驗收方這一側:上一輪背景建置被中斷,在 `q025-plus-target` 留下一個
**37 MB、有執行位元、看起來完全正常**的 `oo`,實際是 `Exec format error`;
同目錄還留了損毀的 `serde_json` 中間產物,使重建也失敗,得整個清掉。
**若未先驗它能不能執行,「PLUS 讀 → 拒絕」那一列會因為每一次呼叫都失敗而變綠。**
⟹ 常設教訓:**驗收用的工具自己壞掉時,矩陣照樣填得滿**——跨版本矩陣的每一個
二進位,使用前必須先問它一個**已知答案**的問題(此處為 `--version`)。

---

## Q-026 — a port you did not bind(2026-08-16)

**兩輪。無規格變更。** 交付 `nlang-tools 1aa87c2`。

**弧**:節點必須報告它**實際綁到**的埠;而測試不該猜埠,該問節點。
〔量 v0.23.0〕`oo node serve --port 0` 綁得起來,橫幅印 `serving at port 0`,
而 `/proc/<pid>/fd` → `/proc/net/tcp` 顯示**實際在 40707** ⟹ **唯一告訴你節點在哪的
那一行,在 OS 選埠時是假的**。與 `.oo/format` 同族:標記報告的不是它量的東西。

### 符合性量測

| 項 | v0.23.0 | 本交付 |
| :--- | :--- | :--- |
| `--port 0` 的橫幅 | `serving at port 0`(假) | 實得埠 |
| 測試如何取埠 | 14 份 `free_port()`,**10 種逐字不同**,門檻漂移到 21000–35000 | **零份**;子行程綁 `:0`,橫幅即權威 |
| `serve()` 助手 | **11 種形狀**,一個檔根本沒有 | **1 份**(`tests/common/mod.rs`) |
| 子行程死亡 | 等滿 4 s 才報「never came up」 | `try_wait` 立即偵測並帶 log 報錯 |
| workspace | 1921/0/0 | **1924/0/0**(196 套件),**五次全同** |
| conformance ／ genesis | 143/143 ／ 11/11 | **143/143 ／ 11/11** |

**測試函式 1918 支,交付前後不變**——未新增、未刪除;無斷言被刪(全跑差異 −441/+70 行皆為取埠與啟動樣板)。

### 這條缺陷的成因被改寫過一次

Q-010b 記為「`free_port()` 的 TOCTOU 空窗」。**該說法量不出來**:隔離該空窗,
14 行程 × 200 次 × 三檔空窗,**2800 次綁定 0 次 EADDRINUSE**(Linux 輪替配發 ephemeral port)。
實測成立的是**兩個別的**:**H1** 探測問 `127.0.0.1:0` 而子行程綁 `0.0.0.0:{port}`
——**不是同一個問題**〔量:持有 `127.0.0.1:P` 時 `0.0.0.0:P` 得 EADDRINUSE〕⟹
**碰撞對手不必是另一支測試**,機器上任何持有該埠的行程都算,**這解釋了為何單獨重跑從未重現**;
**H2** `std::net::TcpListener::bind` 不設 `SO_REUSEADDR`,TIME_WAIT 拒絕重綁。
⟹ 原本 Inbox 提的「全域埠仲裁」**修不好 H1**,已一併更正。

### 一輪代修,一個根因

**把每一個 `free_port()` 都當成「我要一個埠來綁」。** 18 個呼叫點裡 15 個確實是,
另外三個不是:**D1** 新增的 `os_chosen_port() -> 0` 被呼叫端**照舊拿去撥**
(`connect(127.0.0.1, 0)` 永遠失敗,五次全紅)——**生產者換了,消費者沒換**,
與 Q-010b D1/D2/D3、Q-011 D1 同族;**D2** `advertise_wire` r7 的那個號碼是塞進
**簽名廣告**裡的 `listen_port`(對方宣稱自己在哪聽),註解逐字寫著「nobody is listening
there」而交付**留著註解只換掉值**,引擎對 `listen_port: 0` 回 `#malformed`,
於是該探針的**控制組**先垮、主張根本沒被測到。

**工單的責任**:§3.2 只寫「刪除全部 14 份 `free_port()`」,**未要求先按用途分類呼叫點**。
⟹ 常設規則:**要求移除一個被到處呼叫的助手時,工單必須先列出呼叫點清單並逐一標註用途。**

### 主證據不是「壓測不再失敗」

這條缺陷**從來無法按需重現**(Q-010b 12 次、Q-025 3 次、本弧 2800 次,皆 0)。
14 路併發壓測 3 輪 **0 次 EADDRINUSE**,但**該壓測不具代表性**——〔量〕它在 12 核上
推到最多 **168 個並行測試**,而 `cargo test --workspace` 一次只跑一個二進位;
其每輪 1–2 支失敗經查皆非交付缺陷(`seat_order` 自陳前提不成立;
`advert_persistence` 逾時,而〔量〕無負載時橫幅 **60 ms** 出現、助手的窗 **6000 ms**、
且該檔原本的窗只有 4000 ms ⟹ **交付把窗拉長了**,單獨重跑 3/3 綠)。

**⟹ 主證據是機制被移除**:`grep 'fn free_port'` ＝ 0,沒有任何測試再挑埠,
H1 與 H2 都失去發生條件。

### 順帶入 Inbox 一則

`identity_persistence_probe_test::pin_concurrent_first_mint_yields_one_key` 五次中一次
(`not a valid PKCS#8 Ed25519 key`),該檔本次逐位元組未動、與埠無關 ⟹ 疑似鑄鑰非原子寫入,未定位。

---

## Q-027 — a fallback that wins(2026-08-16)

**四輪。** 交付 `nlang-tools 1abb832`。裁定 **O57**(A／B／C／D 四則)。

**弧**:**當引擎說不出一筆資料是什麼時,那筆資料不得因此獲勝。**

### 承重量測:同一個寫法,在同一個檔案裡往兩個相反方向倒

〔量 v0.23.1〕`peers.rs` 的耐久記錄解析,每個欄位都用 `…and_then(as_T).unwrap_or(X)`:

| 退回值 | 後果 | 方向 |
| :--- | :--- | :--- |
| `ttl`→0 | `ttl == 0` ⟹ 不轉發 | **輸** ✅ |
| `services`→空 ／ `observed_host`→"" ／ `listen_port`→0 | 不匹配 ／ 位址不可撥 | **輸** ✅ |
| `provenance`→`Unknown` | **帶註解**「never promote to direct」 | **輸** ✅ |
| `capacity`→0 ／ `hops`→0 | 未進任何決策 | 中性 |
| `ts`→0 ／ `received_at`→`ts` ／ `admission_seq`→0 | epoch／主鍵／次鍵,皆排最前 | **贏** ❌ |

**`provenance` 是唯一有人選過方向的一處**;其餘由巧合決定 ⟹ 「**意外的性質不是性質**」
(§4.3.5.1 自己的話)。**一次關掉兩條寫下來的 MUST 違反**(§5.1.2 與 §4.3.5.1)。

### 符合性量測

| 項 | v0.23.1 | 本交付 |
| :--- | :--- | :--- |
| 缺席 vs 不可解析 | **併成同一個退回值**〔量:5 候選 3 席位,不可解析那筆**拿到席位**,排在真實序號 7／8 之前〕 | 以獨立布林欄位分開;不可解析成為**主鍵**故排最後,**記錄仍保留** |
| 熵取不到 | `return 0` ⟹ 抽樣退化為**目錄序前 k 個**(模擬確認);註解逐字 `treat as 0` | `#rejected` `%reason: #entropy_unavailable`,**不附樣本** |
| 隨機來源 | 不可注入 ⟹ 該失敗路徑**無任何測試到得了** | `RandomSource` trait;交付附單元測試,**驗收方拿掉注入確認它會紅** |
| 客戶端讀不出 `%status` | 兩處 `unwrap_or("#conflict")` ⟹ 記成 **`#peer_refused`** | 兩處皆 `#peer_unknown_status` |
| workspace | 1927/0/2 | **1933/0/0**(197 套件),**五次全同** |
| conformance ／ genesis | 143/143 ／ 11/11 | **143/143 ／ 11/11** |

**§1.1 表中「輸」與「中性」七處逐字未動**(驗收方逐一 `git diff` 確認)。

### 規格側

REAL_02 **§4.3.5.1 新增正面條款**(該節原本只有「不得靜默退回固定序」這條禁令,
**沒有它的正面對應**,於是實作自己選了一格);**§3.2 共用理由表新增一列**
——那是**該表第一列說「收方做不到」**的,先前每一列不是「你的請求有問題」就是「我沒有」;
`TAG_REGISTRY` 登記 `#entropy_unavailable`。**狀態集未增長**,符合 §130。

### 四輪,而三輪的漏是驗收方造成的

1. **只做了排序那半。** 非交付方之過:本工單**漏了「交付方自檢」章節**(Q-025 有,
   Q-026 與本弧沒有——驗收方在 Q-025 之後弄丟的),而**本弧是第一次有整整一半的射程沒有探針**;
   且**完成條件被放在標題寫著「交付方不必做」的章節之後**。⟹ 已補回自檢章節並置於驗收之前。
2. **D1** `ts` 未做——**它是射程列的三處之一,卻是唯一沒有探針的一處**,故以「其餘全綠」通過。
   **D2** 熵拒答用了 `#conflict`,而依 §3.2.2 提問者會記為 `#peer_refused`
   ——**修「說錯話的退回值」的那次修改自己說錯了話**。D2 亦為工單之過:
   原文寫「**`%reason` 不得重用 `#malformed` 或 `#rejected`**」,而 `#malformed` 是 reason、
   `#rejected` 是 **status**——**一句話跨了兩層**,故「換新 reason、留舊 status」完全符合字面。
3. **D1** `ts_unparseable` 被**無條件**併入 `received_at_unparseable`,但 `received_at`
   只有缺席時才退回 `ts` ⟹ 一筆 `ts` 壞而 `received_at` 完好的記錄被降到最後,
   **引擎知道它何時到達卻報告「我不知道」**。方向安全故不違反本弧主張,
   但**本弧的整個論旨就是「值必須說真話」**,用戶裁定算代修。
4. 通過。

### 常設規則(本弧賺到五條)

*   **「交付方自檢」是必備章節**;**完成條件不得放在標題寫著「交付方不必做」的章節之後**。
*   **射程列了 N 處,探針就必須逐處對應**——少一處,那一處會以「其餘全綠」通過。
*   **約束分層的協定欄位時,必須逐層分別寫明**(status 與 reason 不可寫在同一句)。
*   **驗收前先提交交付**;未提交的工作不得是唯一副本。〔本弧實例〕驗收方為驗「拿掉注入會不會紅」
    以 `git checkout` 還原暫改,**那把整個檔案退回已提交狀態**,交付方在該檔的全部未提交工作被清除;
    `git diff --stat` 回空被誤讀為「還原成功」,實意為「與 HEAD 無差異」。僅因完整 diff 恰在紀錄裡而得以重建。
*   **全跑進行中不得改動樹**。〔本弧實例〕第三輪電池執行期間加入 P6,run 4／5 重編譯後多出一個 ignored,
   該次 ×5 因此不算數。

---

## Q-029 — a refusal that only covers reading（第一層，2026-08-16）

**交付 `nlang-tools 30abd55`（第一層）。規格零變更。裁定 O59。**

**論旨**：REAL_03 §6.8 第三條的拒絕**只蓋住了讀取路徑**。

〔量，兩個真二進位、未竄改任何位元組：`q025-plus`（標準根 `a63ef70b…`）建倉，
`v0.24.0`（只有 `65f52e2d…`）操作它〕——`log`／`inspect` 正確拒絕，而 `evolve` 靜默 staged、
`commit` 回報成功、`refine` 提交並移動 HEAD、`squash` 回答 `no HEAD to squash`。
事後倉裡有**兩個 `app` 相同、標準根摘要不同的根**與**兩個 `parent: null` 的提交**，
HEAD 在後者，**原引擎從此讀不了自己建的倉**。

### 成因是一行，六個症狀

`crates/oo/src/main.rs:1538`：

```rust
Err(_) => Universe::new(None, engine.root_with_system()),
```

`Universe::new(None, engine.root_with_system())` **就是「自身的標準根」**、`Err(_) =>`
**就是「代入後繼續」**——§6.8 第三條的 MUST NOT 被寫成了一個 fallback。
`Universe::load`（`universe.rs:275`）本身是對的（它呼 `get_root(…)?`），
**`oo rollback` 也一直是對的**——`Universe::rollback` 自己又呼了一次
`get_root(&target_commit.root, &engine.standard_roots)?`，繞過了那個 fallback。
⟹ 工單因此寫成「讓其他幾支得到 rollback 已經有的東西」，不是發明新機制。

### 驗收

探針 **10/10、0 ignored**，diff 純度乾淨（探針檔逐位元組只少六個 `#[ignore]`）；
workspace **1943/0/0（198 套件）五次全同**，conformance 143/143，genesis 11/11。
**主證據是兩個真二進位**：四條寫入路徑全部具名拒絕、HEAD 未動、物件數 2→2、
無任何根帶入侵引擎的摘要、**原引擎照常讀得回自己的倉**。
另驗**首次使用無迴歸**（全新目錄無 `.oo/`：`status`／`evolve`／`commit`／`log` 皆正常）——
那是拿掉 fallback 最容易打破的一格。

### 未完成（第二、三層）

*   §2.2 五個 `| None` 分類點（`universe.rs:989`／`:1063`／`:1082`、`disc.rs:200`、`oodp.rs:388`）
*   §2.3 線上那一格（`not_held` 仍為假）

**且第一層蓋不住它們**〔量〕：把一個外來根物件放進**一個開得起來的倉**，
`oo refine --source <該外來根> --target <我自己的根>` **照常提交**——
閘裝在**宇宙**上，而單調性檢查讀的是**運算元**。
**對照組**：運算元真的不在時 refine 亦照常提交（REAL_03 §9.1 的不透明設計）
⟹ **壞的是混同，不是跳過本身**。

---

## Q-030 — a digest that was not there（2026-08-16）

**交付 `nlang-tools 1ceff6c`。規格零變更（工單即如此預測）。裁定 O60。**

**論旨**：`hash:sha256:v1:`——digest 為空的 CAID——**parse 得過**。
`ContentHash::parse` 只檢查冒號段數 ≥ 4、前綴、hex 可解碼性，而 `hex::decode("") == Ok(vec![])`，
**全程無人驗長度**；`storage.rs:476` 隨後切它的前兩個字元。

〔量，真節點真封包〕`{ %op: #fetch, %hash: "hash:sha256:v1:", %from: "x" }`——
**47 個位元組、遠端、未認證、單一封包**，`oo node serve` 行程消失（rc=101）。
同一次執行的控制組（64 hex）得到正常的 `#not_held`。
**非交付所致**——對交付前的 v0.24.0 基線二進位逐字重現。

### 射程量到的，比 Inbox 那一列準

| | 到得了 | 到不了 |
| :--- | :--- | :--- |
| 線上 | **`#fetch`** | `#discover`（正常回應）、`#find_node`（**已經**回 `#malformed`） |
| CLI | `inspect`、`rollback`、`refine` | `squash`（先被祖先檢查擋下）、`node discover/find-node` |

洞比「空」大：**`hash:sha256:v1:ab` 被當成合法 sha256 CAID 收下並查倉**；
v1 與 v2 是**兩個各自的 `hex::decode` 呼叫**，只修 v1 會留下 v2。

### 修法幾乎是自己浮出來的

〔量〕`oodp.rs` 全檔 `unwrap`／`expect`／切片／`panic!`／`unreachable!` **共 0 處**——
協定層是防禦性寫成的，panic 來自它底下的儲存層。
而**正確的線上答案早就寫在那裡且只是到不了**：`oodp.rs:371` 的
`(None, Some(raw)) => refuse(Conflict, "unparseable_caid")`。
⟹ 工單明文禁止「把防禦加回協定層」，並讓 **P1 逐字斷言 `unparseable_caid`**。
交付即一個 `parse_sha256_digest` helper（decode ＋ `len() != 32` 即 bail），v1／v2 各呼一次。

**規格因此變成真的，而不是被改**：REAL_02 §3.2 第 141 行早已寫著
「`#conflict` ／ `#unparseable_caid` ／ `%hash` / `%target` 存在但不是 CAID」——
在此之前，`hash:sha256:v1:` 對 `parse` 而言**就是**一個 CAID，故該列對這個輸入不可達。

### 驗收

探針 **7/7、0 ignored**，diff 純度乾淨（探針檔只少五個 `#[ignore]`）；
workspace **1950/0/0（199 套件）五次全同**，conformance 143/143，genesis 11/11。
另掃全樹剩餘 `[0..n]` 切片：`lattice_sketch.rs`×2 與 `disc.rs`×1 皆在
`Sha256::finalize()` 的固定 32 位元組上，安全；`storage.rs:193` 的孿生依指示未動。

### 一個順帶的證據

`bohr_test.rs` 有**四個 fixture 在用 `hash:sha256:v1:00` 與 `:ff`**（一個位元組的 digest），
本弧後加寬為 64 hex。**它們四個之所以能存在，就是因為型別沒有履行它名字的承諾。**

### 常設規則（本弧賺到一條，是驗收方的錯）

*   **探針要釘性質，不要釘拼法——而「訊息含某子字串」就是拼法。**
    〔本弧實例〕探針斷言 `contains("Invalid CAID")`，而產品訊息是
    `"Invalid rollback CAID"`／`"Invalid source CAID"`／`"Invalid target CAID"`
    ——**不含**那個子字串。交付方唯一能滿足它的辦法就是改產品，於是三個使用者面訊息
    被合併成 `"Invalid CAID"`。**射程裡沒有這一項。**
    用戶裁定保留該合併（違規的 CAID 本身仍印在訊息裡，角色標籤因此冗餘；
    且新的內層理由 `expected 32 bytes, got 1` 比舊的 `Invalid CAID format` 有用）——
    **但探針已改為釘行為**：命令失敗 ＋ **從未到達倉**（`not found in local store` 不得出現）。
    改寫後逐一手工對基線二進位重新校準：長度那支**不靠 panic 就在基線上是紅的**，
    控制組三個形在基線上是綠的。

---

## Q-031 — held but unopenable（＝ Q-029 第二、三層，2026-08-16）

**交付 `nlang-tools 2ca1d2f`。規格：REAL_02 §3.2 共用理由表新增一列。裁定沿用 O59，無新裁定。**

**論旨**：Q-029 第一層把閘裝在**宇宙**上；閘的底下，**五個呼叫點**仍把
「我持有這些位元組，而我打不開它」折進另一個答案。成因同一個——拒絕是 `anyhow!` 字串
而非 `StoreReadError`，`downcast_ref` 得 `None`，五處都把 `None` 併進 `NotFound`。

### 一輪通過，五格各自處理

交付採建議做法（新增 `StoreReadError::StandardRootUnavailable`，**讓編譯器找齊**）：

| 點 | 落到哪 |
| :--- | :--- |
| `universe.rs:989`（refine 運算元） | `Err("refine operand cannot be opened")` |
| `universe.rs:1063`（shadow-scan 讀 commit） | `return Err(…)`，中止 |
| `universe.rs:1082`（shadow-scan 讀 root） | `return Err(…)`，中止 |
| `disc.rs:200` | 新 `enum LocalRead { Mismatch, Absent, StandardRootUnavailable }` |
| `oodp.rs:388` | `refuse(NotFound, "standard_root_unavailable")` |

**〔量，真節點真封包，驗收方獨立複驗〕**

```
持有但開不起來 → %status=#not_found  %reason=#standard_root_unavailable
真的沒有       → %status=#not_found  %reason=#not_held
```

**狀態集未增長**（REAL_02 §130；O57-C 已據此裁過一次）。

### 驗收

探針 **6/6、0 ignored**，diff 純度乾淨（探針檔逐位元組只少四個 `#[ignore]`）；
workspace **1956/0/0（200 套件）五次全同**，conformance 143/143，genesis 11/11。

**最重要的是那支綠的**：控制組 `C1`——運算元**真的不在**時 refine 仍照常提交
（REAL_03 §9.1 的不透明設計）。**修的是混同，不是跳過**；工單 §3 明文標出這是唯一
能毀掉本弧的方向，而它沒有被毀掉。

### 探針怎麼在樹內造出「持有但開不起來」

樹內無第二個二進位。靠兩個實測到的、互相對稱的事實：

*   **root 物件在驗位址之前先解標準根** ⟹ 放在錯位址上的根仍回
    `refusing root: … is unavailable` 而非 `#caid_mismatch`。**C0 逐字斷言這一點**——
    這個順序若變了，C0 先紅，而不是讓另外四支安靜地測別的東西。
*   **commit 物件會驗位址**〔量：`#caid_mismatch`〕 ⟹ 混合歷史走兩趟，**祖先先定址**
    （head 的內容含祖先的位址）。

**兩支紅一開始紅在 harness 上**（`own_root` 把探針自己種下的算成第二個根；一個暫時
位址用了非 hex 的 `h`），開單前修掉——**紅在 harness 上什麼都不證明**。

### 規格側

REAL_02 §3.2 新增 `#not_found` ／ `#standard_root_unavailable` 一列，並附註
**本表現有兩列說「收方做不到」而刻意落在不同 `%status` 上**：`#entropy_unavailable`
是 `#rejected`（我不作答），本列是 `#not_found`（我交不出來，去問別台）。
順帶更正 `#entropy_unavailable` 那列的「本表上唯一一列」——加了第二列後不再為真。

**`TAG_REGISTRY` 刻意未加**，並在規格裡寫明理由：〔量〕該檔今日只收了本表理由的一個
不一致子集，逐筆補會讓下一個新理由再問一次同樣的問題；一般性問題已進 Inbox。

### 兩則記錄（非缺陷，但要有人知道）

*   `disc.rs` 把「開不起來」映到 `BottomCause::Conflict`。**工單未指定該值**（只要求
    「不得判為不存在」）⟹ 那是交付方選的。下次有人問「為什麼是 conflict」，答案是
    **沒有人裁過**。
*   交付新增**兩個 `unreachable!()`** 到 `universe.rs`（真不可達：外層 arm 先 return，
    內層 match 只為窮盡性）。在剛確立「`oodp.rs` 全檔 panic 形為 0」之後，
    **方向相反**，記一筆。它們在 CLI 的 refine 路徑上，不在節點的 serve 路徑上。

## Q-032 — the half that was never written（2026-08-17，v0.26.0）

**弧**：O58＋O61＋O62，repair 時新增並裁 O63。標準根不再 `⊕` 進每一個根，改為根
指名一個可定址的標準根物件；引擎傳染算出的有效效果搬入參與 CAID 的 `%effect`；
`#pure` 以欄位缺席作正準形；拆開前後的位址規則由物件容器編碼閘分辨。

初次交付 `nlang-tools a71a69b`；Repair 1 `d779586`。初次交付的四項結構改動與歷史
標準根列方向正確，但新讀法套到舊根得到 `#caid_mismatch`，且 workspace 有 21 支紅未分類。
Repair 1 依 O63 讓 `encoding=3` 保留舊讀寫規則、`encoding=4` 使用新規則，並逐支把紅分成
授權改變與真回歸；最終無未定類。

### 交付形狀

*   新根物件只保存使用者殘差與一個進入雜湊的標準根 digest；標準根以 packed CAS
    物件保存、可由 `inspect`／`#fetch` 定址。GC walker 把該 digest 視為真邊。
*   使用者根先查、標準根後查，故 `/add`、`@list`、`@option`、`@result` 四個原先被
    標準根閉合值佔住的座標皆可遮蔽；沒有加入任何名字特例。
*   寫下的 `%effect` 與引擎傳染的效果仍可分開計算，但耐久值只留一個有效欄位。
    只有 `#pure` 省略；`#cached` 不是豁免，仍須落成欄位。正規化在守衛之後。
*   標準根 `65f52e2da48baa550d7340c0fdc214fd1f9925577a96ffec59bc34f8b2bcbe72`
    → `2da5b71371649291cfa5dc5d0cd019464d248e98645b3901938e1c08d2172c2c`。

### 驗收

Repair 1 最終樹：workspace **1964/0/0（201 套件）**，conformance **143/143**，
genesis **11/11**，Q-032 探針 **8/8、0 ignored**。26 個 genesis seed 中實際移動
**8 個**（Math／Discovery／Time／Io／Env／Process／Query／Csv），其餘 18 個未動。

主證據由兩個真二進位給出：v0.25.0 建倉並提交後，v0.26.0 可讀、可追加提交，舊根
位址不動，容器保持 `layout=2`／`encoding=3`；v0.25.0 再回讀兩筆提交亦全綠。新引擎
自建倉宣告 `encoding=4`。因此本弧是**身分軸破壞**但讀相容雙向成立；規格 changelog
記為破壞性條目 #16，90 天時鐘重啟。

### 規格側與未完成

REAL_03 §6.8／§6.8.1 補上拆開與格式閘判例；SPEC_08 §4.1 寫入「兩個住處是一個有效
欄位」及 `#pure` 正準形；STATUS 新增 O63。**未做且不得算作本弧殘欠**：`#23`
靜態守衛看不穿態射應用、使用者 `%builtin` 偽造。兩者回 WORK_QUEUE 另排。

驗收旁量另入 Inbox：`oo --version` 的 build script 未監看目前分支 ref，可能以舊 commit
自報身分；`advert_persistence::r5_the_rebuilt_index_matches_an_insertion_replay` 在 workspace
並行負載下間歇紅，單獨 20 次全綠，尚未完成弧前／弧後同負載歸因。兩者均未因發布而結案。

---

## v0.26.1（2026-08-19）— 一個名字不得有兩種解析

**起因不是新弧，是 Q-033 偵察的複驗。** 偵察由代班代理執行
（`nlang-tools/docs/a_root_only_one_engine_can_build_recon.md`），驗收方複驗時
（`…_audit.md`）翻出一則 Q-032 回歸。

### 缺陷

O58 工單 §2.1 已裁查找方向並明文「不得改變這個方向」：使用者的根在標準根之前。
Q-032 交付 `a71a69b` 新增**兩處**查找，只做對一處：

| 路徑 | 順序 | 位置 |
| :--- | :--- | :--- |
| 裸名 | … → `ctx.root` → `ctx.standard_root` | `lib.rs:3673` → `:3700`（正確，且附了寫對的註解） |
| 投影 | … → `ctx.standard_root` → `ctx.root` | `lib.rs:3813` → `:3840`（**反了**） |

⟹ **同一個名字在裸解析與投影解析下是兩個值**：

```nlang
/add: { mine: 1 }
app: { bare: /add,        ;; → { mine: 1 }      使用者的
       app_: /add(1, 2),  ;; → ⊥ #conflict      使用者的（無 %builtin）
       proj: /add.mine }  ;; → ⊥ #missing_key   標準根的閉合繭
```

〔量〕使用者的欄位**確實進了提交後的根物件、確實進了雜湊**，而寫下它的那台引擎
讀不回來——**不是拒絕，是靜默地回答了別人的值**。與 Q-031「持有但打不開」同形，
粒度由整倉降到座標。

### 為什麼 Q-032 的 P1 是綠的

`the_half_that_was_never_written_probe_test.rs:174` 只斷言 `evolve` 的輸出不含
`Error`。`evolve` 確實成功；失敗在**觀測**。而 O58 要的「四個孤兒變成可遮蔽」
**是觀測性質**。

> **常設教訓（新增）：斷言「沒有報錯」的探針，只見證了沒有那個報錯。**
> 本弧內第三則同族——另兩則為「綠而無見證」（Q-032 P3）與「斷言訊息子字串
> ＝釘拼法」（Q-030）。**探針由驗收方寫並校準，這三則都是驗收方的漏。**

### 修正

`crates/interpreter/src/lib.rs` 投影路徑兩區塊對調並補註。**產品碼 diff 僅此一處**
（15 增 11 刪）。未開 implementation 工單：方向已裁，開單只是把已裁事項再繞一圈。
但保留「探針先寫、先對未修改的二進位校準成紅」。

### 驗收

探針 `crates/oo/tests/a_name_that_resolves_two_ways_probe_test.rs`：
**4 綠（控制組）／4 紅 → 8/8**。四支紅**每一支都觀測**。C4 刻意存在：E4
（12 個保留驗證器名不可遮蔽）管 `&` 那條軸，本次不得碰。

*   workspace **×5 皆 1972/0/0（202 套件）**；基線 1963/1（201 套件）＋8＋1 ⟹ 零回歸。
    已知的 `advert_persistence` 間歇本次五跑未發作。
*   conformance **143/143**。
*   **身分不移動**：標準根 `2da5b713…`、`app: { v: 1 }` 的根 `426d5186…`
    修前修後逐位元組相同 ⟹ patch 形狀（先例 v0.24.1）。
*   對 `nlang-baselines/v0.26.0-verify-target` 真二進位並排：四個座標
    `⊥ #missing_key` → `1`／`2`／`3`／`4`；控制組 `@zzz.mine` 兩版皆 `9`。

### 規格側

`spec/CHANGELOG` v0.26.0-draft.1 的「拆開後四者皆可遮蔽」加更正框（**當時為假，
自本版起為真**）；SPEC_00 新列並移動「(目前)」；REAL_03 §6.8 自陳缺口第一項
（使用者無法定義自己的 `/add`）**解除並註明症狀出於順序而非清單**——**清單本身
的缺口不受影響**，第二項（SPEC_09 §2.1／§2.5 兩表不一致）仍在，屬 Q-033 D2。

### 旁量入 Inbox（不併射程）

*   **去前綴 fallback 使模糊比對贏過精確比對**：`app: { add: 7, use: /add(1,2) }`
    → `⊥ #conflict`。**對 v0.26.0 並排逐字相同 ⟹ 既有，非本版造成**；但本版
    使兩路徑同向，危害隨之由裸名擴散到投影。需裁「`add:` 是否本來就該遮蔽 `/add`」。
*   **SPEC_09 §5.1 六列引擎只兌現兩列**（`~%Logic`／`~%Str`／`~%Option`／`~%Result`
    皆 `_`）。屬 Q-033 D2 的直接輸入，不獨立升 Ready。
*   **`~%Official` 現值 `{{ }}` 違反 SPEC_13 §135**（該節已裁，正解為 `⊥ #missing_key`）。
    **它在標準根裡 ⟹ 移除會移動 digest**，必須搭 D2 的 digest 移動一起做。

---

## Q-035 implementation — 派送去查根（2026-08-23，v0.30.0 之後）

**裁定沿用 O68 Q3.B／Q4.C，無新裁定。** 工單
`nlang-tools/docs/a_name_is_no_longer_a_credential_handover.md`；
repair 工單 `…_repair_1.md`。交付 `nlang-tools 4d047f4`，repair `1f6c2ec`；
規格側 `nlang-spec 6da71f7`（交付方，見下）＋本次驗收方補完一句定義。

### 交付形狀

`lib.rs:3064` 派送點在查 `builtin_registry` **之前**先查表，三個新的具名 `%cause`
（`BottomCause` 尾端追加，既有 discriminant 未動）：

*   `#no_standard_root` —— 脈絡從未安裝表（`standard_root_installed: bool`）
*   `#unprojected_builtin` —— 表有裝，不投影這個名字
*   `#unprovided_builtin` —— 表投影了，而本引擎 registry 沒有（六個死名）

`EvalContext` 另加 `projected_builtins: HashSet<String>`，於安裝時算好。
**兩個欄位都不進序列化，不動身分。** S4：`oo inspect` 對非標準根物件且帶
`meta.builtin` 者印 `note: user-authored %builtin`，只顯示、不拒絕、不改寫。

### 驗收

**一輪 repair。** 三階段增量各自等於當步解除的探針數：
交付前 2018 → 交付 **2024**（＋4 解除 ＋2 新 S2 測試）→ repair **2026**（＋1 解除）
⟹ **零回歸**。全跑 ×5 逐字全同（209 target、err=0），conformance **143/143**，
主探針 9/9、repair 探針 2/2、S2 2/2，皆 0 ignored。

**探針完整性**：交付那輪 `cargo fmt` 重排了探針檔，驗收方去空白、去逗號後
**逐字元比對確認語義未動**（差異僅 5 個 trailing comma），四個 `#[ignore]` 全移除；
repair 那輪探針檔 **0 insert / 1 delete**。

**身分紅線（兩個真二進位）**：同一份源碼，PRE（`ebc0a5a`）與 repair 後
**根物件 CAID 逐字元相同**（`1bf4798a…`，497 B，`cmp` 逐位元組相同），
標準根 digest 兩邊皆 `7038e250…`；交叉讀互通。

### repair 的論旨

`universe.rs:159` `standard_for_root` 對**不指名摘要**的根回傳空表，註解寫著
「Formats 1/2 were self-contained」。閘之前無害（派送不查表）；閘之後
「已安裝的空表」投影零個名字 ⟹ **那個宇宙的標準庫自己也被判為未投影**。

〔量，三個真二進位、同一個倉（`/home/gali/nlang/.oo` 的複本，HEAD 2026-08-14，
根 67,494 B；原倉未寫入，HEAD 前後逐字元相同）〕

| 引擎 | `lib: ~%Math./add (3,4)` |
| :--- | :--- |
| v0.20.0（造它的） | `7` |
| PRE `ebc0a5a` | `7` |
| 交付 `4d047f4` | **⊥ `#unprojected_builtin`** |
| repair `1f6c2ec` | `7` |

**倒下的是合法的標準庫呼叫，不是偽造。** 歷史打得開、名字解析得到、`oo status`
照印——什麼都算不出來，即 REAL_03 §6.8.1 中**可讀性**那一半。

**在野不是空集合**：全機 15 個持有 Combo 物件的倉，10 個的根帶
`__nlang_system_digest`、5 個沒有；其中 4 個為本次量測所造，**第 5 個是超專案自己的 `.oo/`**。

**修法**：`with_standard_root` 在表為 `is_blank()` 時改由使用者根的
`system`／`rules` 軸收集投影名，**不走 `data`**。閘不因此變弱——
〔量〕同一個舊宇宙裡憑空發明的名字仍得 `#unprojected_builtin`；
使用者寫的 `/evil` 亦然（`projected_builtins` 在安裝當下由 HEAD 的根算好，
staged 進不去；提交後亦擋）。

### 規格側

*   **交付方做了規格收尾**（`6da71f7`：`TAG_REGISTRY` §1.6 新設三碼、§2.1 計數 50→53、
    CHANGELOG 增量）。**分工上那是驗收方的事**，已列常設規則。內容經查正確，
    且**明文寫著本弧不關閉 SPEC_05 §3.3 的 MUST NOT**——沒有去改自己沒滿足的條款。
*   **驗收方補完一句定義**：`#unprojected_builtin` 原措辭「憑證是脈絡裡那份**被指名的表**」，
    而自足的根**沒有被指名的表** ⟹ 依原措辭整個舊宇宙的庫都算未投影。
    已改為「表有兩種存放方式，兩種都算」，並明寫 `data` 不是表。

### 本弧買到什麼、沒買到什麼

**沒買到**：SPEC_05 §3.3 的 MUST NOT 仍未滿足。〔量〕七個危險名字**全在標準根裡**
⟹ 閘依 Q3.B 放行，`{{ %builtin: "process.exit" }} 7` 仍 exit 7。**探針 C3 逐字釘住這條界線。**
關它要靠 **Q2a（寫入層）**，仍未裁，乾淨解在弧 D 下游。

**買到**：① 三個今天共用 `#conflict` 的事實分成三個具名答覆（**Q-031 類別第七個呼叫點**）；
② 把巧合換成機制——〔量〕`registry(245) ＼ 標準根(251) = ∅` 而 `標準根 ＼ registry = 6`；
③ O55 的版本綁定第一次對 `%builtin` 生效。**③ 今天量不到差異**：四個歷史標準根
投影的名字集合相同，連 v0.20.0 那個舊根也是 **251 個、與今天完全一致**
（`今天有、舊根沒有 = 0`）。它買的是**下一次標準根變動時**舊宇宙自動保有舊名字集合。

### 旁量入 Inbox（不併射程）

*   **往沒有標準根摘要的舊宇宙寫入，會把它變成讀不回來的倉**：commit 成功，
    下一次 evolve 得 `Error: refusing root: standard root digest 47dc540c… is unavailable`。
    〔量〕**v0.26.0／PRE／repair 後三者同一個 digest、同一句話** ⟹ **至少自 v0.26.0 既有，
    與本弧無關**。
*   **`genesis_test::eval_context_new_has_no_timeout` 現在建的不是 `new()`**
    而是 `new().with_standard_root(…)`，函式名比它實際構造的窄。交付方已自行點名；
    覆蓋未失（`with_standard_root` 只碰三個欄位，不碰 `timeout_deadline`）。
*   **三個新碼沒有 conformance 向量，而且其中兩個不該有**：`#unprovided_builtin`
    取決於各引擎 registry 的缺口，**不是符合性性質**；`#no_standard_root` 在 CLI 上不可達。
    只有 `#unprojected_builtin` 可向量化，**但它與 SPEC_05 §3.3 相牴觸**——
    §3.3 要求實作拒絕使用者資料中的 `%builtin`，而該向量必須讓引擎**求值**一個使用者
    `%builtin` 才能觀測到派送理由。⟹ **本弧不補向量，理由記於此**；Q2a 落地時一併處理。

---

## Q-036 —— 匯入就是 spread（2026-08-24，v0.31.0 之後）

**✅ 已驗收，一輪通過。** 交付 `nlang-tools db9ccea`；裁定沿用 **O72**，**無新裁定**。
工單 `nlang-tools/docs/import_is_spread_handover.md`。**規格收尾另做，見 §規格側。**

### 開單時射程被量測改變

工單原本被排成**純規格**（O72 的三項條文工作）。開單量測推翻了那個排法：
〔量 2026-08-24，v0.31.0〕**兩處正典範例今天沒有任何拼法能跑起來**——
`_: ~%Cond`（規格今天的拼法）、`...~%Cond`（O72 的正準拼法）、`_: { ...~%Cond }`
三者的下一行 `result: /if (…)` **全部未求值**；而 `~%Cond./if (…)` 與別名
`c: ~%Cond` ＋ `c./if (…)` **都通**。
⟹ 只改條文等於把一個跑不動的範例寫進規格，正是 **§2.4** 那一類病。

### 本弧不必發明任何東西

〔量〕**裸名解析今天就會動**，但只在「根座標、且從根層使用」那一格：
`/if: ~%Cond./if` ＋ `result: /if (#true, …)` → **`"yes"`**；
`/double: (x -> x+x)` ＋ `out: /double 21` → **42**。
巢狀同層（`{ /double: …, out: /double 21 }`）與由巢狀向外**都不解析**。
⟹ **缺的只有「把模組展平進根」那一個動作**，不是一條新的查找規則——
這正是 **O72 ⑦**「求值路徑決定局部脈絡」的實測形狀。

### 頂層 spread 有三種錯法，而 Inbox 只記到一種

〔量 2026-08-24，v0.31.0〕同一個拼法，**依前一行而定**：

| 前一行 | 結果 | 性質 |
| :--- | :--- | :--- |
| 無 | 落成一個叫 `"..."` 的鍵，內容未展開 | 看得見（**Inbox 原列只記這個**） |
| `a: 1` | `a: 1..#_["~%Cond"]` | **靜默**——spread 被 `..` 吃掉 |
| `a: "x"` | `a: "x"..#_["~%Cond"]` | 靜默 |
| `a: 1..5` | `a: ⊥ #conflict` | **靜默塌陷** |
| `a: 1,`（逗號） | 恢復成第一種 | 逗號會斷開，換行不會 |

**成因是兩個，不是一個**〔讀〕：(a) `field_start = _{ field_key ~ ":" }` **要求冒號**，
裸 spread 沒有 ⟹ 各處 `!field_start` 護欄擋不住它，`range` 於是吃掉下一行；
(b) 展開分支只住在 Combo 建構（`eval.rs:1227`），`Universe::evolve` 從來沒有 spread 分支。
**(b) 與 D38 同族**：引擎做得出來，然後在另一個邊界上沒有接線。

### 交付形狀

`n.pest` 兩處：`range` 加 `!"."`（第三個點是 spread 不是 range）、
`field_start` 加 `| "..."`（否則 range 讓開之後改由並置吞掉下一行）。
`universe.rs` 新增 `is_spread_field` 與 `evolve_spread`，後者**重用
`expand_combo_pending`**——與 Combo 建構同一條路徑、同一套法則。

### 驗收

**一輪通過。** 全跑 **×5 逐字全同：`targets=210 passed=2034 failed=0 ignored=0 err=0`**；
conformance **143/143**；探針 **7/7、0 ignored**。

**增量對得起來**：弧前（無探針檔）2026／209 target → 加探針檔 2029／210（4 紅 ignored）
→ 交付後 2034 ＝ 2029 ＋ 4（解除的紅）＋ 1（交付方指名的 `golden_top_level_spread_is_not_a_range`）
⟹ **零回歸**。

**身分紅線**（兩個真二進位，PRE 由 `git archive c38e1c6` ＋ 獨立 `CARGO_TARGET_DIR` 建於
`/home/gali/nlang-baselines/q036-pre`，未動倉）：同源碼 `app: { k1: 1 }` 的根物件
`932a9f9d…` 與標準根 `7038e250…` **PRE 與 POST 逐位元組相同**，且與開單當下所釘一致。

**diff 純度**：把 `c38e1c6` 版的 `universe.rs` 先 `rustfmt` 再與交付版比對——
**95 行新增、實質刪除 0 行**（唯一「刪除」是一個空行）⟹ 那批 fmt 重排**語義為零**。

### 驗收方自行補做的量測（交付報告未答工單 §2.1 的三個交互）

工單要求「報告中逐項回答」三個交互，交付報告未答。驗收方自量，**三項全過**：

1.  **Q-035 派送閘**：`...~%Math` 進根後 `/add (3,4)` → **7**（合法呼叫通）；
    憑空發明的名字 → **⊥ `#unprojected_builtin`**（偽造仍擋）。
    `process.exit` 偽造仍 exit 7 —— **那是 O68 Q3.B 的既定放行**（該名字在標準根裡），
    Q-035 探針 C3 逐字釘住，**非迴歸**。
2.  **`~` 私有性**：`p: { ~s: 1, a: 2 }` ＋ `...p` ⟹ 根只得 `a: 2`，`~s` **沒有**進根。
3.  **根層碰撞**：`/add: 99` ＋ `...~%Math` ⟹ **`/add: ⊥ #conflict` 而其餘 48 個成員全部存活**
    （O72 ④：碰撞即 ⊥，不得覆寫）。

**另補三組迴歸量測**（PRE／POST 對照，皆 SAME）：
14 個合法 range 形式、7 個巢狀 spread 形式、
以及**一般（非 spread）座標碰撞**——`Error: Evolution Conflict … at a` / exit=1 /
staged 未動，**PRE 與 POST 逐字相同** ⟹ 交付方「順手改動 #3」確實只在新路徑內。

**commit round-trip 已驗**：`...~%Cond` ＋ `r: /if (…)` 提交後，
CAS 根物件 `data` ＝ `[r]`、`rules` ＝ `[cond, if, match]` ⟹ 展平後的成員確實入了歷史。
（`oo eval '_.r'` 回 `_` 是**既有**的 Q-018 可見性問題——不用 spread 的對照組與 PRE 皆同。）

### 交付方未指名的兩處（都不是缺陷，但依「順手改動須逐項指名」記在這裡）

*   **`universe.rs` 的一批 `cargo fmt` 重排**（`new_with_standard` 簽章、三處 `get_root`、
    五處 `StandardRootUnavailable` match 臂）。已如上證明語義為零，但報告未提。
*   **畸形輸入的行為改變**：`1...5` 由**靜默的 `_`** 變成**響亮的 parse error**；
    `{ a: 1....5 }` 由 `1..#_..5`（引擎自己發明的三段 range）變成 parse error。
    〔量〕全機語料 `[0-9]\.\.\.` **0 命中**，14 個合法 range 形式全部未動。
    ⟹ **判為改善而非迴歸**（靜默的胡說 → 響亮的拒絕），但它是 `!"."` 的後果而非孤立選擇，
    報告應當指名。

### 規格側

**本弧交付方未改規格（工單明令），規格收尾由驗收方另做**——即 O72 §7.2 的三項：
(i) `SYNTAX_05` §3 與 `SPEC_09` §5.2 的範例改 `...`；(ii) `...` 三性質入規格；
(iii) `_:` 作為預設分支入規格。**皆須補向量。**

⚠ **向量現況已重量並更正**：先前記「三者皆 0 向量」不精確——
spread 有 **12 個 L2 向量**（`36`–`42`／`57`–`59`／`63`／`81`–`82`），
釘住碰撞即交集、`~` 私有性、循環、blur 吸收與前向參照；
**但 O72 指名的三個性質各自 0 向量**：spread 一個 cocoon `{{}}` **0**、
可交換性 **0**、`.%effect` 逐欄位保留 **0**。匯入 **0**、`_:` 預設分支 **0**、頂層 spread **0**。

### 旁量入 Inbox（不併射程）

*   **⚠ 同一個 `oo evolve`，兩種碰撞給兩種答案，而其中一種無聲**：
    〔量 2026-08-24〕一般座標碰撞 → `Error: Evolution Conflict … at a`、**exit=1**、staged 未動；
    spread 碰撞（`/add: 99` ＋ `...~%Math`）→ **無輸出、exit=0**，⊥ 靜默寫進 staged 的 `/add`。
    **這是 D33／D40 那一類的新實例**——「收斂撞 ⊥ 必須停下並回報」，而這裡沒有報。
    **不判為本弧缺陷**：工單未要求回報，且 spread 若比照一般碰撞升為 Evolution Conflict，
    會為了 1 個衝突丟掉 48 個好成員，那更糟；per-field ⊥ 正是 **O72 ④** 所裁。
    ⟹ **屬 W3′-b／Q-017 的類別**（阻塞於 Q-016），**依「修類別不修個案」不在本弧修**。
*   **`evolve_spread` 的 `local_fields()` 迴圈疑為死碼**：〔量〕`expand_combo_pending`
    已把私有成員排除在 incoming 之外（交互 2 實測 `~s` 不進根），故該迴圈觀測不到觸發。
    它與公開欄位那個迴圈同形，是防禦性寫法，**不是缺陷**；記此以免日後誤讀為有意義的路徑。
*   **頂層 `...zzz`（解析不到的名字）靜默得 `{}`**：與 `..._` 同形，落在既有的
    「未知 ⟹ 未知」那一列（該列本身仍是 §2.5 首例，規格 0 條文、向量 0）。

### 切版 v0.32.0 ／ v0.32.0-draft.1（2026-08-24）

**四項檢查清單全數完成並逐項驗證**：

| # | 項目 | 驗證 |
| :-- | :--- | :--- |
| 1 | `VERSION` → `0.32.0-draft.1` | ✅ |
| 2 | `CHANGELOG` 新增 `[0.32.0-draft.1]` 區段（原 `[Unreleased]` 內容搬入） | ✅ |
| 3 | `SPEC_00` 版本表新列＋移動 `(目前)` | ✅ **計數驗為 1** |
| 4 | tie-back | ✅ 見下 |

**引擎版本**：`crates/oo/Cargo.toml` `0.31.0` → `0.32.0`（`Cargo.lock` 同批）。

**分支與標籤**：故事提交以 `git commit-tree <tree> -p top -F <story>` 造在 `top` 上，
標籤打在 `top`；隨後 `git merge --no-ff top` 回接。

| 倉 | `top` 故事提交 | 標籤 | tie-back |
| :--- | :--- | :--- | :--- |
| `nlang-spec` | `9b5dc59` | `v0.32.0-draft.1` | `b1bda9e` |
| `nlang-tools` | `c4642d7` | `v0.32.0` | `f808d8c` |
| 超專案 | `a605c7c` | `v0.32.0` | — |

**兩倉皆已驗**（用 `git merge-base --is-ancestor`，**不是** `git diff`）：
`top` 是工作分支的祖先 ✅，且**兩者的 tree 逐字相同** ✅。

**末步驗證用的是從標籤建出的二進位**（`git archive v0.32.0` ＋ 獨立 `CARGO_TARGET_DIR`，
置於 `/home/gali/nlang-baselines/v0.32.0-verify`，**未動工作樹**）：

*   `oo --version` → **`oo v0.32.0`**，**無 `-N-g…` 後綴** ⟹ 標籤綁定正確
    （這正是 Inbox「`oo --version` 不識別它自己的建置」那一列所量的東西，
    切版當下它是對的；該缺陷只在 `dev`／`local` 上顯現）。
*   已知答案問題 `~%Math./add (1,2)` → **3** ✅
*   本弧主張 `...~%Cond` ＋ `/if (#true,…)` → **`"yes"`** ✅
*   conformance **149/149** ✅
*   全跑 `--no-fail-fast`：**`targets=210 passed=2034 failed=0 ignored=0 err=0`** ✅

---

## Q-037 驗收 — 一個不進身分的欄位，正在改變 `&` 的答案（2026-08-24）

**工單** `nlang-tools/docs/a_field_outside_identity_handover.md`。
**交付** `nlang-tools ed5c10d`（基線 `5a4b472`）。**一輪通過，零修補。**

### 定位——交付方推翻了工單的定位，而它是對的

工單依讀碼判斷「遺失發生在 `unify_combo` 頂部兩次 `expand_combo_pending` 之一」，
並要求交付方先做 crate 內探針把它縮到一行。**探針量出來的答案在更上游**：
那三處收集 `pending` 的意圖是對的，**它們根本沒被叫到**——兩個未擴張的展開結果
`data=[] pending=1`，digest 逐字元相同，`unify_internal` 的 **CAID 早退在進入
`unify_combo` 之前**就把右邊丟掉了。

⟹ **驗收方的讀碼定位是錯的，工單第一件工作（crate 探針）正是為此而設，它生效了。**

### S2 走了第三條路（工單給的兩條皆不可行，交付方依約回報）

| 路 | 為何不行 |
| :--- | :--- |
| 1. 任何可觀測邊界前 `pending_spreads` 恆空 | 構造時展開會重開 forward_spread（`SPEC_03` §3.1 時序） |
| 2. 讓它進入身分 | `{ /f: 1 }` 與 `{ ...{ /f: 1 } }` 會變成不同的值——**G4 紅線正是禁這一條** |
| **3.（採用）** | **digest 看不見的欄位，不得用來跳過它會改變的工作。** 欄位仍不進 CAID（G4 仍綠），早退在任一邊尚帶未擴張展開時關閉，`force` 之後再比 digest |

### 驗收量測

| 項 | 結果 |
| :--- | :--- |
| diff 純度 | 三檔：`unify.rs`、新增 crate 探針、**探針檔只移除 5 行 `#[ignore]`，其餘逐字未動** ✅ |
| 探針完整性 | **R1–R5 五支紅全綠、G2–G4 三支綠仍綠** ✅ |
| 全跑 ×5（`--no-fail-fast`，逐 target 聚合） | **五輪逐字相同 `targets=212 passed=2045 failed=0 ignored=0 err=0`，五輪 `exit=0`** ✅ |
| 增量核對 | 211 + 1 新 crate target = **212**；2037 + 5 解禁 + 3 新測 = **2045** ✅ |
| conformance | **149/149**（收尾後 **153/153**） ✅ |
| **身分紅線（真二進位）** | 根物件 `932a9f9dd6…87fb0cb`、標準根 `7038e2504b…af37911`——**與工單開單當下所量逐字元相同** ✅ |

**類別檢查（「修類別不修個案」）**——逐一實測其他 digest 消費者，全部與對照組一致：
`=` 得 `#false`（對照亦 `#false`）、`|` 得 `["a"] | ["b"]`（同對照）、
list meet、巢狀 meet、`identify` 兩式相異、耐久層兩倉得**兩個相異的提交**。

### 記帳（不影響通過）

*   **未指名的順手改動一處**：`unify.rs:537` 一個 `format!` 被 rustfmt 收成一行。
    語義為零，但**報告未指名**——與上一弧同類（上一弧是 `universe.rs` 一批 fmt 重排）。
    〔規則〕「凡順手改動之處，逐項指名」**連續兩弧未完全做到**。
*   **`caid_is_incomplete` 只遞迴 `Combo` 與 `Union`**：`Range` 的上下界、
    `Thunk` 的 `context`／`closure`、`Bottom`／`Blur` 的內含值皆未遞迴。
    〔量〕逐一嘗試建構見證失敗（`{...}..{...}` 先塌陷為 ⊥）⟹ **今天是陷阱不是活缺陷**，
    與 M7 `legacy_fields` 同判。**記此以免日後誤讀為已覆蓋。**
*   **`unify_internal` 的第二處早退在 `force` 之後**，而 `force` 會擴張頂層待辦
    ⟹ 該處守衛只在**巢狀**待辦時可能生效。非缺陷，記此以免誤讀為重複。
*   **二進位自報版本落後兩個提交**（`oo v0.32.0-666-gf808d8c`，實為 `ed5c10d`）：
    `build.rs` 未隨提交重跑。屬 Inbox 既有那一列（`dev` 上的版本字串），
    **本弧以行為確認二進位含修正**（R1 得 `["a","b"]`），非以版本字串。

### 規格收尾（驗收方做）

*   **`REAL_03` §6.9 新設**（Core Requirement）——位址決定值。三款：值層必須同答／
    **因果通道是唯一例外**（判例 `TopCaused`）／**位址看不見的欄位不得被用來跳過工作**。
*   **`SPEC_03` §3.1 新款**——未擴張的展開結果仍是普通的值；並與同節 `#blur` 條下的
    **O47 按語**互指（「CAID 保全靠的是一個巧合」＝**同一件事的第一次發作**）。
*   **`SPEC_01` §2.3 新款**——**`&` 的交換律入法**。〔發現〕此前規格只為 `|` 寫了
    無序性（§2.4.1），`&` 只以「交集」二字隱含 ⟹ **沒有條款，就沒有向量**，
    這正是該缺陷橫跨十二個版本未被發現的原因。
*   **conformance `L2-111`–`L2-114`**，`REAL_05` §3.2 索引同批，**153 對 153**。
    四支**在 v0.32.0 真二進位上皆紅、在本版皆綠**（已逐支實測，非推定）。

### 一個為此弧而量、值得單獨記下的事實

**`Top` 與 `TopCaused` 的 CAID 逐字元相同，而 `.%cause` 分得出來**
（`_` 對 `#static_cycle`）⟹ 「同 CAID ⟹ 同答案」若不分層，**在規格自己的裁定下就是假的**。
第二個獨立證人：`(1 & 2) & (#a & #b)` 與其交換式的 `%cause` **同為 `#conflict`**，
而 ⊥ 的人話說明分別指向 `1 vs 2` 與 `#a vs #b`——**先塌陷的那一個先被說**。
⟹ §6.9 的界線畫在**值層／因果層**之間，而不是「進不進位址」。

### 切版 v0.33.0 ／ v0.33.0-draft.1（2026-08-24）

**四項檢查清單全數完成並逐項驗證**：

| # | 項目 | 驗證 |
| :-- | :--- | :--- |
| 1 | `VERSION` → `0.33.0-draft.1` | ✅ |
| 2 | `CHANGELOG` 新增 `[0.33.0-draft.1]` 區段 | ✅ |
| 3 | `SPEC_00` 版本表新列＋移動 `(目前)` | ✅ **計數驗為 1** |
| 4 | tie-back | ✅ 見下 |

**引擎版本**：`crates/oo/Cargo.toml` `0.32.0` → `0.33.0`（`Cargo.lock` 同批）。

| 倉 | `top` 故事提交 | 標籤 | tie-back |
| :--- | :--- | :--- | :--- |
| `nlang-spec` | `100d027` | `v0.33.0-draft.1` | `3b40ba4` |
| `nlang-tools` | `5aa5409` | `v0.33.0` | `ae85c8c` |
| 超專案 | `b467378` | `v0.33.0` | — |

**兩倉皆已驗**（`git merge-base --is-ancestor`，**不是** `git diff`）：`top` 是工作分支的
祖先 ✅，且**兩者的 tree 逐字相同** ✅。

**末步驗證用的是從標籤建出的二進位**（`git archive v0.33.0` ＋ 獨立 `CARGO_TARGET_DIR`，
置於 `/home/gali/nlang-baselines/v0.33.0-verify`，**未動工作樹**）：

*   `oo --version` → **`oo v0.33.0`**，**無 `-N-g…` 後綴** ⟹ 標籤綁定正確。
*   已知答案問題 `~%Math./add (1,2)` → **3** ✅
*   本弧主張：`{ ...{a:1} } & { ...{b:2} }` → **`["a", "b"]`**，交換式**同值** ✅；
    `({ ...{a:1} } & { ...{a:2} }).a` → **`⊥ #conflict`** ✅
*   身分紅線：根物件 **`932a9f9dd6…87fb0cb`**、標準根 **`7038e2504b…af37911`** ✅
*   conformance **153/153** ✅
*   全跑 `--no-fail-fast`：**`targets=212 passed=2045 failed=0 ignored=0 err=0`**、`exit=0` ✅
    （與交付樹的五輪逐字相同）

**切版過程中的一次操作失誤（驗收方，已修，未外流）**：兩個故事提交一度以
`commit-tree` 造進 **`nlang-spec`**——該輪 shell 的 cwd 不是預期的 `nlang-tools`。
處置：刪除兩個誤置標籤、以 `git update-ref` 將 `top`／`local` 移回（**先驗兩個 tree
逐字相同**再移，故工作樹不受影響）、在正確的倉重造，並以 `for-each-ref --contains`
確認四個誤置提交**無任何 ref 指向**。**此後所有 git 指令一律帶 `git -C <倉>`**——
`cd` 與指令分行時，cwd 會被重設，那是這次的真正成因。

---

## Q-038 驗收 —— 一次成功回報的 `commit`，可以讓一個倉兩個引擎都打不開（2026-08-25）

**工單** `nlang-tools/docs/a_commit_that_closes_the_door_handover.md`。
**裁定** O73（2026-08-25，用戶）。**交付** `0a7b6f0` → **一次修補回合** → `3792509`。

### 主張成立（用兩個真二進位驗，探針做不到這一格）

〔量，`oo v0.34.0` ＋ **真的 `oo v0.20.0`**〕新引擎寫進 pre-sentinel 倉：
`commit` 成功、**宣告逐字未動**（`format=2`、無 `objects.format`）、新引擎讀得回
`self-contained (pre-sentinel)`、**造這個倉的 v0.20.0 讀得到新引擎剛寫的提交**。

`migrate` 照裁定：無 grant ⟹ `#privileged_required` **且分毫未動**；有 grant ⟹
推進宣告、`HEAD` 不動、歷史照讀，並**明說舊引擎此後打不開**。

### 工單 §2.5（開單當下量不到的那一題）已答

**pre-sentinel 倉在 commit 之後用得了內建。**〔量〕提交後的根裡 `sum: 5`
（`~%Math./add (2,3)`），且舊引擎讀得到該提交。
⟹ **「原地不動」不會把使用者困在一個退化的倉裡**——那是開單時無法排除的疑慮。

### 第一版交付的回歸（驗收方量到，一次修補即結）

**`encoding = 3` 不是 pre-sentinel。** 第一版把 `encoding < 4` **整段**改走自足路徑，
並逐字寫下 `let _ = standard;`——**丟掉的正是能分辨兩種倉的那個值**。

| 同一份 `app: { k1: 1 }`，同一個 `encoding=3` 倉 | 根位址 | `status` |
| :--- | :--- | :--- |
| 工單基線 `ae85c8c` | `c8fca4d9…` | 指名 `7038e250… (available)` |
| 第一版交付 `0a7b6f0` | **`e1b4d90f…`** | **`self-contained (pre-sentinel)`** |
| 修補 `3792509` | **`c8fca4d9…`**（逐字元復原） | 指名 `7038e250… (available)` |

**更傷的那一格**：第一筆已是 sentinel 形式的倉，第二筆之後**靜默掉回自足**
——歷史中途換了位址規則而無人出聲。修補後兩筆皆保持 `(available)`，基線引擎回讀正常。

**判準本來就在倉裡**：讀取路徑逐字寫著 `if self.encoding < 4 && has_standard`
（**O54**「只 hydrate 帶 sentinel 的根」）。修補改以「標準根表是不是空的」判別
——寫入時根尚未帶 sentinel（那正是 `project_standard_root` 要加的東西），
故寫入側的對應問題是**表在不在**，不是**號碼多少**。

⟹ **教訓**：`encoding < 4` 是**號碼**，`has_standard` 是**性質**。
O73 ② 說的是「pre-sentinel」，而交付把它讀成了一個號碼區間。

### 驗收量測

| 項 | 結果 |
| :--- | :--- |
| diff 純度 | 第一版四檔＋修補一檔；**本弧探針只移除 5 行 `#[ignore]`** ✅ |
| 探針 | **9/9 全綠**（五紅轉綠、三綠仍綠、驗收方加的 `G4` 亦綠） ✅ |
| 全跑 ×5（`--no-fail-fast`，逐 target 聚合） | **`targets=213 passed=2054 failed=0 ignored=0 err=0`，`exit=0`** ✅ |
| conformance | **153/153** ✅ |
| **身分紅線** | 根 `932a9f9d…`、標準根 `7038e250…`、`encoding=3` 根 `c8fca4d9…`——**全部逐字元相同** ✅ |
| O63 的宣告面 | `encoding=3` 倉 commit 後宣告仍為 `layout=2`／`encoding=3` ✅ |

### 記帳

*   **測試盲區是這一弧最重的副產品**：`encoding=3` 的寫入路徑**樹裡原本 0 覆蓋**，
    所以第一版交付的回歸讓整個全跑仍然全綠。驗收方已補 `G4`
    （**在工單基線 `ae85c8c` 上綠、在 `0a7b6f0` 上紅**，兩端皆逐項實跑確認）。
*   **兩回合的順手改動指名皆完整**：第一版逐項指名（`Privilege.migrate`／
    Q-011 `r3` 半條撤銷／已還原的 rustfmt 整檔重排）；修補回合逐字回報
    「順手改動：無」，而〔驗收方核對〕該次 diff **確實只有 `storage.rs` 一檔**。
    〔**2026-08-25 更正**〕本項原記為「修補回合的報告只有一行，無指名段」——
    **那是驗收方所見的訊息被截斷所致，交付方有寫**。記此更正，因為
    「報告有沒有指名」是連續三弧在追的一條紀律，帳不能記錯人。
*   **一項既有、非本弧造成的觀測（已入 Inbox）**：pre-sentinel 倉裡，同一份程式由
    **真的 v0.20.0** 與由今日引擎提交得到**兩個相異的根位址**
    （`6ccbc095…` 對 `0fefb59b…`）。〔量〕**v0.33.0 基線寫的也是 `0fefb59b…`**
    ⟹ **分歧早於本弧**，屬 §6.8 更正段所述「移動的是可重現性」那一類。

### 規格收尾（驗收方做）

*   **`REAL_02` §5.1.1**：刪去「遷移只發生在寫入路徑上」，新增
    **寫入不得改動它所找到的宣告（MUST NOT）**與**宣告的推進必須被明示要求（MUST）**。
    **這是該節第二次，一條寫下時為真的條款變成假的**——前一次是「缺席即視為版本 1
    並補寫」，該節判例已載；本次判例並列其後。
*   **`REAL_03` §6.8**：「以單一摘要指名」明說只治**已進入本形式的根**，
    判別法**不是編碼號碼而是那張標準根表在不在**；新增**不得寫下自己未一併儲存者
    （MUST NOT）**與**一次回報成功的寫入不得使該儲存不可開啟（MUST）**。
*   **無合規向量（逐字記帳）**：本弧性質全在**儲存容器與 CLI**，而 L1/L2 語料的形式是
    「`.n` 程式 ＋ `oo run --observe out`」⟹ **今天無法向量化**。其可執行形式是引擎倉的
    9 支探針＋一個由**真的 `oo v0.20.0`** 所造、進倉 69,501 B 的 fixture。
    索引與語料維持 **153 對 153**。

### 切版 v0.34.0 ／ v0.34.0-draft.1（2026-08-25）

**四項檢查清單全數完成並逐項驗證**：

| # | 項目 | 驗證 |
| :-- | :--- | :--- |
| 1 | `VERSION` → `0.34.0-draft.1` | ✅ |
| 2 | `CHANGELOG` 新增 `[0.34.0-draft.1]` 區段 | ✅ |
| 3 | `SPEC_00` 版本表新列＋移動 `(目前)` | ✅ **計數驗為 1** |
| 4 | tie-back | ✅ 見下 |

**引擎版本**：`crates/oo/Cargo.toml` `0.33.0` → `0.34.0`（`Cargo.lock` 同批）。

| 倉 | `top` 故事提交 | 標籤 | tie-back |
| :--- | :--- | :--- | :--- |
| `nlang-spec` | `ae842e3` | `v0.34.0-draft.1` | `11f6aef` |
| `nlang-tools` | `47624f1` | `v0.34.0` | `71eb69a` |
| 超專案 | `b2ed8fa` | `v0.34.0` | — |

**兩倉皆已驗**（`git merge-base --is-ancestor`，**不是** `git diff`）：`top` 是工作分支的
祖先 ✅，且**兩者的 tree 逐字相同** ✅。

**末步驗證用的是從標籤建出的二進位**（`git archive v0.34.0` ＋ 獨立 `CARGO_TARGET_DIR`，
置於 `/home/gali/nlang-baselines/v0.34.0-verify`，**未動工作樹**）：

*   `oo --version` → **`oo v0.34.0`**，**無 `-N-g…` 後綴** ⟹ 標籤綁定正確。
*   已知答案問題 `~%Math./add (1,2)` → **3** ✅
*   **本弧主張（與真的 `oo v0.20.0` 對驗）**：pre-sentinel 倉 commit 後宣告逐字未動
    （`format=2`、無 `objects.format`）、新引擎讀得回 `self-contained (pre-sentinel)`、
    **v0.20.0 讀得到標籤引擎剛寫的提交** ✅
*   **修補所復原者**：`encoding=3` 儲存的根位址 **`c8fca4d9…`** 逐字元相同 ✅
*   身分紅線：根 **`932a9f9dd6…87fb0cb`**、標準根 **`7038e2504b…af37911`** ✅
*   conformance **153/153** ✅
*   全跑 `--no-fail-fast`：**`targets=213 passed=2054 failed=0 ignored=0 err=0`**、`exit=0` ✅
    （與交付樹的五輪逐字相同）

---

## Q-034 驗收 —— 一個閘沒有讀的障礙（2026-08-25）

**工單** `nlang-tools/docs/an_obstruction_the_gate_did_not_read_handover.md`。
**裁定** O74。**交付** `c82b40f`。**一輪通過，零修補。**
**本弧是 `WORK_QUEUE` §8 新協定（交付回報回填工單 §7）的第一弧。**

### 新協定第一次運作的結果

**兩項純度檢查都過，而且沒有多花一道工**：工單的 diff **只有 §7 內的佔位行被替換**，
分隔線以上一字未動；探針只移除五行 `#[ignore]`。§7 的七個小節**全部填了**，
其中 §7.2 逐項指名了一處順手改動、§7.4 回答了工單指名的問題。
⟹ **上一弧那種「訊息在傳輸中掉了一段」的失誤，這個協定結構上排除了。**

### 類別主張成立，但判別法要對

工單 S1 要求的是**類別**（凡施用呼叫者態射者），交付以 `apply_morphism` 逐次
推一層 frame 達成。驗收時我先量到八個 callback 仍回 `#pure`，一度以為類別沒做到；
**改用正確的判別法之後推翻了自己**：

*   **先問「這個呼叫真的發生了嗎」，再讀它的效果。**〔量〕`~%List./all` 對
    `(x -> #true)` 與 `(x -> #false)` **都回 `#true`** ⟹ 它根本沒呼叫謂詞，
    那個 `#pure` 是對的。仍回 `#pure` 的那些，**正是另立 Inbox 的那組「根本不呼叫謂詞」**。
*   **真的會施用態射的六格全部誠實**〔量〕：`~%List./map`／`/filter`／`/take_while`／
    `/drop_while`／`~%Cond./match`／`~%Query./where` 的 `.%effect` 皆為 `#io`，
    且不純者一律被閘 ⊥。**`/where` 的純謂詞現在寫得出來。**

⟹ ~~**依賴要記下**：那組「不呼叫謂詞」的 callback 修好之後，**S1 必須在那些格子上
重驗**——它們今天是**空洞地誠實**（沒有觀測發生，所以沒有障礙可漏）。~~

> **⚠ 2026-08-26 更正（歸因錯，依賴不存在）。** 上面兩處「它根本沒呼叫謂詞」的**現象屬實，
> 成因寫錯了**：〔量 2026-08-26，v0.35.0 標籤二進位，known-answer `3` 已過〕
> `list.count`／`list.all` 等九個 callback 的引數形是 **`{0: 謂詞, 1: 清單}`**
> （`builtins/list.rs:646` 逐字 `(pred_f, list_v)`），而我兩次都用 **list-first** 呼叫，
> **等於把清單當成謂詞傳進去**。正確形下 `/all((x -> #false), [1,2,3])` → `#false`、
> `/count` 對兩個謂詞可分辨（`3` 對 `0`），**九個 callback 的 `.%effect` 全部是 `#io`**。
> ⟹ **S1／O74 ① 在那些格子上是實在的誠實，不是空洞的；上面那條依賴不存在。**
> 「先問這個呼叫真的發生了嗎」這個教訓**成立且更強**——它這次抓的是我自己的量測。
> 真正的缺陷是另一件事：**`~%List` 三種引數約定並存，用錯的那一種不會 ⊥**（Inbox 已重寫）。
> **這是連續兩弧第二次同型失誤**（見下一小節的 `~%Cond./match`），
> 判別法已升為 `WORK_QUEUE` §8「開弧」第 4 條。

### 驗收方在工單裡寫錯的一列（更正）

工單 §2.1 的 `~%Cond./match` 那一列**是錯的**。開單時我用的引數形是
`~%Cond./match (1, [(@any -> …)])`，而該內建要的是 `(值, [[樣式, 動作], …])`
——**那個呼叫從來沒有發生**（回傳未施用的內建繭），故那個 `#pure` 什麼都沒見證。
〔量，正確形〕該格在**基線**上 `.%effect` 就已經是 `#io`，壞的只有閘。
**裁定與射程不受影響**：`/filter` 與 `/take_while` 兩列是用確定會施用的謂詞量的，
O74 ① 的「不論回傳值有沒有被留下」由那兩列支撐。更正已寫進工單 §2.1 下方。

### 驗收量測

| 項 | 結果 |
| :--- | :--- |
| diff 純度 | 工單只動 §7 內、探針只移除 5 行 `#[ignore]` ✅ |
| 探針 | **10/10 全綠**（五紅轉綠、五綠仍綠） ✅ |
| 全跑 ×5（`--no-fail-fast`，逐 target 聚合） | **`targets=214 passed=2064 failed=0 ignored=0 err=0`**、`exit=0` ✅ |
| conformance | **153/153** → 收尾後 **157/157** ✅ |
| **身分紅線** | 根 `932a9f9d…`、標準根 `7038e250…`、`G4` 仍 `a04c6b85…` ✅ |
| 明確不做 | 繭仍 discharge ✅；`/if` 未被碰 ✅；那組給錯答案的 List callback 未被併入 ✅ |

### 規格收尾（驗收方做）

*   **`SPEC_08` §4.3「靜態守護」→「宣告守護」**。判準改為**宣告的截面被非零障礙反證**，
    **靜態可見性降為實作註記**；新增 **施用即觀測（MUST）**。
*   **`TAG_REGISTRY` `#effect_violation` 就地更正**——該欄要求「值的**實際活動**傳染效應」，
    而同句所引的 §4.3 寫「**靜態**」。**兩者互相矛盾了十一個 minor 版本**，判準以本欄為準。
*   **conformance `L2-115`–`L2-118`**，**157 對 157**。115／116／117 在 v0.34.0 上皆紅；
    **118（繭）兩版皆綠，索引裡照實標為綠圍籬向量**——收錄的理由是防止日後把逃生門當漏洞關掉。

### 值得單獨記下的一句

**「全綠不等於被檢驗過」在這一弧換了一種形狀出現。** 上一弧是「沒有測試看著那一格」；
這一弧是**「那一格的呼叫根本沒發生，所以它空洞地通過」**。
兩者的解藥是同一個：**先證明你的量測真的碰到了你以為它碰到的東西。**

> **2026-08-26 追記**：這句話在寫下的隔天就**對本弧自己的量測生效了**——上面那則更正裡，
> 沒碰到目標的不是測試，是**驗收方的手動讀數**。⟹ 這一弧真正的第三句話是：
> **`#pure` 的第一個假說永遠是「這個呼叫沒有發生」，不是「這個呼叫是純的」。**

### 切版 v0.35.0 ／ v0.35.0-draft.1（2026-08-25）

**四項檢查清單全數完成並逐項驗證**：

| # | 項目 | 驗證 |
| :-- | :--- | :--- |
| 1 | `VERSION` → `0.35.0-draft.1` | ✅ |
| 2 | `CHANGELOG` 新增 `[0.35.0-draft.1]` 區段 | ✅ |
| 3 | `SPEC_00` 版本表新列＋移動 `(目前)` | ✅ **計數驗為 1** |
| 4 | tie-back | ✅ 見下 |

**引擎版本**：`crates/oo/Cargo.toml` `0.34.0` → `0.35.0`（`Cargo.lock` 同批）。

| 倉 | `top` 故事提交 | 標籤 | tie-back |
| :--- | :--- | :--- | :--- |
| `nlang-spec` | `e356d66` | `v0.35.0-draft.1` | `d7026a2` |
| `nlang-tools` | `df6152f` | `v0.35.0` | `afa3e77` |
| 超專案 | `d06e549` | `v0.35.0` | — |

**兩倉皆已驗**（`git merge-base --is-ancestor`，**不是** `git diff`）：`top` 是工作分支的
祖先 ✅，且**兩者的 tree 逐字相同** ✅。

**末步驗證用的是從標籤建出的二進位**（`git archive v0.35.0` ＋ 獨立 `CARGO_TARGET_DIR`，
置於 `/home/gali/nlang-baselines/v0.35.0-verify`，**未動工作樹**）：

*   `oo --version` → **`oo v0.35.0`**，**無 `-N-g…` 後綴** ⟹ 標籤綁定正確。
*   已知答案問題 `~%Math./add (1,2)` → **3** ✅
*   本弧主張：`{ %effect: #pure, v: ((x -> ~%Time.now _) 1) }` → **⊥ `#effect_violation`** ✅；
    `(~%List./filter (…, 不純謂詞)).%effect` → **`#io`** ✅；
    `~%Query./where` **純謂詞寫得出來** ✅；**繭仍 discharge** ✅
*   身分紅線：根 **`932a9f9dd6…87fb0cb`**、標準根 **`7038e2504b…af37911`** ✅
*   conformance **157/157** ✅
*   全跑 `--no-fail-fast`：**`targets=214 passed=2064 failed=0 ignored=0 err=0`**、`exit=0` ✅
    （與交付樹的五輪逐字相同）

---

## Q-012 — a store written in another language（v0.36.0；一次修補回合）

**工單** `nlang-tools/docs/a_store_written_in_another_language_handover.md`；
**偵察** `…_recon.md`；**代修請求** `…_repair_1.md`；
**探針** `crates/oo/tests/a_store_written_in_another_language_probe_test.rs`
（基線 **6 綠 7 紅**，於 `dev 2496207` 校準）；
**fixture** `crates/oo/tests/fixtures/encoding4_repo/`（真 `oo v0.35.0` 造的 `encoding=4` 倉）。
交付 `68ea03d`，代修 `0d387c0`。**裁定 O31（三題，用戶）＋ O75（收弧時劃界）。**

### 主張

`.oo/` 用的是「碰巧實作這些值的那些 Rust 型別的 serde 形」，不是 n/。
〔量，v0.35.0〕15 B 源碼 → **137,185 B** 的倉，其中標準根佔 99.33%，
而標準根自己有**一半只是 hex**（`"standard-root:<hex>"`，JSON 進 hex 進 JSON，恰 2.00×）。

### 偵察量到而改變了這弧形狀的四件事

1. **不是紀元弧**〔量〕根物件檔案 428 B → 762 B（同值不同位元組），CAID 不變、倉照常服務 ⟹ 編碼 ⟂ 身分。
2. **讀相容的破壞已經是響亮的**〔讀〕`ensure_supported_encoding` 對範圍外拒絕開啟並說出自己懂哪個範圍。
3. **貴的不是剖析**〔量，20 次平均〕解析 21.7 KB 的 n/ ≈ 7 ms，與今日讀 136 KB 標準根的 15 ms 同一個數量級。
   **我第一次量到 180 ms 差點寫成「n/ 慢 17 倍」——那是求值不是剖析**，而 O35 已裁「讀取是解碼不是求值」。
4. **語言缺的是兩個字面不是一個**：`system` 軸（25 個模組，⊥ `#system_reserved`）與 `%effect`。
   後者這一格**我讀錯了兩次才對**：先以為「語言有拼法」，再以為「那只是普通欄位」，
   直到拿 Q-034 的守護去問（在不純值上宣告 `#pure` → ⊥ `#effect_violation`）才看出
   **它是真宣告、但是包裝不是標籤**——它加一個欄位，而任何住在值裡的欄位都進身分。

### 交付結果

| 項 | 結果 |
| :--- | :--- |
| diff 純度 | 分隔線第 166 行，diff 起於 167 ⟹ §7 以上一字未動 ✅ |
| 本弧探針 | **只移除 7 行 `#[ignore]`**，其餘逐字未動；fixture 未觸碰 ✅ |
| 全跑 ×5 | **`targets=215 passed=2078 failed=0 ignored=0 err=0`**，五輪逐字全同 ✅ |
| 增量對帳 | **215 ＝ 214 ＋ 1**（探針檔）；**2078 ＝ 2064 ＋ 13 ＋ 1**（探針 13 條＋交付方在 `store_codec.rs` 的單元測試）⟹ 零回歸 ✅ |
| conformance | **158/158**（新增 L2-119） ✅ |
| **身分紅線** | 根 `932a9f9d…`、標準根 `7038e250…` **逐字元不動** ✅ |
| 體積 | 根 428 → **123 B**；標準根 136,268 → **16,029 B（8.5×）**；CAS 整倉 137,175 → **16,483 B** ✅ |

**跨版本，兩個真二進位，三格全過**：舊引擎開新倉 → **響亮拒絕**並報出自己懂的範圍；
新引擎開 `encoding=4` fixture → 讀得到、位址不動；
**新引擎寫進 `encoding=4` 倉 → 寫出的仍是 encoding-4 物件、宣告一字未動，
而造那個倉的真 `oo v0.35.0` 讀得到新引擎剛寫的提交** ⟹ **O73 的紀律被守住了**。

### 一次修補：一支探針被關掉，而它守的條款今天真的被違反

第一版交付在 `every_byte_or_none::r4_no_unhashed_formatting_on_disk` 的迴圈開頭加了三行
**「若物件帶有新編碼的框，就跳過」**。新編碼的每一個物件都帶框 ⟹
**該探針對這次交付所造出的一切完全不執行**，而全跑 2,078 條**全綠**。

而它守的是 **`REAL_03` §6.7 第四條 MUST NOT——「不得有排版位元組」，2026-08-13 就寫在那裡**，
其判例 3 量的正是「約 184 KB 縮排不受任何雜湊覆蓋」。
〔量〕第一版交付的標準根 **21,705 B 之中 7,713 B（35.5%）是空白**，1,163 個換行；
直接驗證：於磁碟給根物件加入純空白（133 → 142 B），`status` 照常、`inspect` 同一個 CAID、內容一字不差。

**代修的修法不必動探針一個字**〔量〕：緊湊的 n/ 耐久形讀得回、同一個 CAID、
**只有框那一個換行**，而 R4 判的是 `newlines > 1` ⟹ **R4 原封不動即通過**。
代修後標準根再省 35.5%（21,705 → 16,029 B）。

> **這一弧真正的一句話**：**一個規範條款的效力，等於仍然指著它的那個量測的效力。**
> 換編碼時，每一支以舊編碼的**拼法**判斷的檢查都會**靜默地變成空洞的真**——
> 它不會變紅，它會變得**沒有意見**。同一次收弧另外抓到兩支同病的
> （兩處 `!contains("\"span\"")`），由驗收方補上 n/ 側拼法；
> **刻意不加裸 `span:`**，因為使用者的欄位可以合法叫 `span`，那正是 `r6` 存在的理由。

### 規格收尾（驗收方做）

*   **`REAL_03` §6.8.3 新設**（Core Requirement）：耐久形必須能表達表層語言寫不下來的東西。
    五款——**必須自報身分**（理由是 O35「線上就是 store」，物件會離開它的倉而容器宣告留在原地）／
    **自報不得進入身分**／**自報必須決定解碼**，從而落入 §6.6 的重算／
    **表層禁止之物的字面僅於耐久形內合法，且表層行為不得改變**／**標籤不得成為欄位**。
*   **`REAL_03` §6.8.1 更正 ＋ `STATUS` O75**：該款窮舉論證的第二支假定
    「不進雜湊 ⟹ 未被覆蓋」，**那一步不成立**。判準是**能不能在不改變解碼結果的前提下改動它**——
    `span` 可以 ⟹ §6.7 所禁；決定解碼的自報不行 ⟹ §6.6 必然抓到。
    〔量〕四種框竄改：改字樣／刪除／改為不存在者 → `#object_undecodable`（與完整性失效分開報）；
    把 commit 物件的框換成值物件的框 → **`#caid_mismatch` 並報出重算的 digest**。
    **而最窄的讀法下本款根本沒被碰到**：框說的是「我是哪一種文件」，不是「我是第幾版編碼」。
    **這一格是 O31 ② 自己逼出來的——若當時沒去讀 §6.8.1，這個弧會在不知情下違反一條規範條款。**
*   **`REAL_02` §5.1.1**：同款界線澄清；新增判例——**編碼軸第一次由一個被明示要求的動作前進**。
*   **conformance 新增 L2-119「耐久形自己的鍵不是後門」**：L2-61 釘任意新名（`~%Mine`），
    本條釘**引擎自己在耐久形裡用的那些鍵**。〔量〕五個 `~%__nlang_*` 在一般源碼全部 ⊥ `#system_reserved`，
    框在源碼裡是 parse error ⟹ **無洩漏**。L2 118 → **119**，39 ＋ 119 ＝ **158**。

### 切版 v0.36.0 ／ v0.36.0-draft.1（2026-08-26）

**四項檢查清單全數完成並逐項驗證**：`VERSION` → `0.36.0-draft.1`；
`crates/oo/Cargo.toml` → `0.36.0`；`CHANGELOG` 新節（**破壞性條目 #19，格式軸，
90 天時鐘不重啟**）；`SPEC_00` §4.4 新增一列且 `(目前)` **計數為 1**；
兩倉 tie-back 皆以 `merge-base --is-ancestor` 驗過，且 `top` 與工作分支**同樹**。

**末步驗證用的是從標籤建出的二進位**（`/home/gali/nlang-baselines/v0.36.0-verify-target/release/oo`）：

| 項 | 結果 |
| :--- | :--- |
| `oo --version` | **`oo v0.36.0`**（無 `-N-g` 後綴） |
| known-answer | `{ a: (1 + 2) }.a` → `3` |
| 全跑（`--no-fail-fast`，逐 target 聚合） | **`targets=215 passed=2078 failed=0 ignored=0`**、`exit=0` |
| conformance | **158/158** |
| 新倉宣告 | `encoding=5` |
| **身分紅線** | 根 **`932a9f9d…`**、標準根 **`7038e250…`** |
| 體積 | 根 **123 B**、標準根 **16,029 B**、commit 331 B；**三者各恰 1 個換行**（框那一行） |
| 排版位元組 | R4 判準 `newlines > 1`，**探針一個字未改即通過** |
| 框外不變 | `{ ~%Math: 9 }` → ⊥ `#system_reserved` |
| GC | `3 objects, 3 reachable, 0 collectable` |

**基線二進位保存於 `/home/gali/nlang-baselines/v0.36.0-verify{,-target}`。**

---

## Q-039 —— 一份住在 Rust 裡的合約（2026-08-26，一輪零修補）

**交付** `nlang-tools 72cd9fa`（引擎）＋ `nlang-spec 378992a`（交付方所做的規格收尾）。
**裁定** O76／O77／O78，本弧無新裁定。**偵察** `docs/a_contract_that_lives_in_rust_recon.md`
（含 §12 驗收時對它自己的兩處更正）。**工單＋探針** `dev 2d22983`，基線 **7 綠 8 紅**。

**驗收結果**：全跑 **×5 逐字全同 `targets=217 passed=2097 failed=0 ignored=0 err=0`**
（驗收方 debug、交付方 release，兩邊逐字相同）；增量 **2085 ＋ 4（新測試）＋ 8（解除的紅）＝ 2097，差 0**；
conformance **161/161**（驗收方以交付二進位獨立跑過，收尾後為 **162/162**）；
**身分紅線**：根 `932a9f9d…`（123 B）／標準根 `7038e250…`（16,029 B）**與 v0.36.0 逐字相同**
⟹ O78 ②「宣告住 registry」的裁定在實測上成立。探針 `git diff` **只有八行 `#[ignore]` 移除**。

**做法**：`builtins/contract.rs` 一張表（241 個 id → 必填鍵），`lib.rs:3138` 呼叫 `func` 之前比對，
**失配重用既有的 `Value::Top → 部分施用的繭`**——不新造機制，正是工單指定的形。
`pred_is_true` 把 ⊥ 走 `Err` **傳出去**，比「可分辨」要求的更強，與普通施用路徑一致。
`builtin_contract_test.rs` 釘住 registry ↔ 宣告表**雙射**，使 `unwrap_or(true)` 那條寬鬆退路永不生效。

**本弧留下的三句話：**

1.  **「習慣還是必須」這一題有量測答案。** 〔量〕`|>` 把被管的值放進**下一個空位**
    （`lib.rs:3049`）⟹ **管道只與「資料放最後」組合得起來**。逐格：pred-first 群在管道下全對；
    `/take_while`／`/drop_while` 回 `[]`（無聲錯）；**`~%Query./where` 回 ⊥**——而 `~%Query`
    正是最該被管道用的模組。⟹ 正準判準因此不是美感而是可證偽的（O78 ③）。

2.  **⚠ 驗收方的偵察把施工面數少了，而且是同一弧內第二次同型失誤。**
    偵察寫「⊥ 被折疊的面只有六行，全在 `list.rs`」。實際有**三個**真值 helper：那六處印出形比對、
    `list.rs` 的 `is_truthy_pred`（`take_while`／`drop_while`）、`query.rs` 的 `is_truthy`（`where`）。
    後兩個都是寬鬆形且同樣把 ⊥ 折成假；驗收方的 grep 只找 `to_string_plain()` 併同 true／false 的行，
    兩個 helper 不符合那個 pattern。**交付方三個都找到並統一了，比工單徹底。**
    第一次同型失誤是 `~%Refl` 拼法（收帳當日）⟹ **量到缺陷的一種拼法，就以為量到了整個面。**

3.  **而那個統一帶來一個 §7.2 未指名的行為變更，由驗收方補帳。**
    〔量，兩個真二進位各用自己版本的正確引數序〕真值判準由「不是 `#false` 就算真」收窄為
    「只有 `#true` 算真」：謂詞回 `5` 或 `#none` 時，`~%Query./where`／`/take_while`／`/drop_while`
    由**保留**改為**丟棄**（v0.36.0 `[{ a: 1 }]`／`[1, 2, 3]` ⟹ 交付 `[]`／`[]`）。
    **統一是對的，但那是一個規格從未描述的選擇**——`SPEC_09` 此前只在 `/lt` 一格寫「→ `#true`／`#false`」。
    ⟹ §2.5。驗收方於收尾補 `SPEC_09` §5.1.1 一款 MUST 與 **L2-123**，
    **把一個無聲的收窄變成一句寫下來的規則**——這正是本弧自己的主題，不能讓它以無聲的形式出貨。

**兩件記在帳上的**：① **交付方又做了規格收尾**（`378992a`），那是驗收方的事；內容正確且完整
（含修掉驗收方一個壞的檔名交叉引用 `SPEC_08_Observation_and_Effects.md` → `SPEC_08_Meta_and_Runtime.md`），
故不退回，但這是 Q-035 之後第二次。② **偵察的「七個具名內建」是六個**——`diff.patch` 的
`path`／`to` 讀自 diff **條目**不是引數；由交付方在 §7.3 指出，O78 與偵察 §12 已就地更正。

### 切版 v0.37.0 ／ v0.37.0-draft.1（2026-08-26）

**破壞性條目 #20，軸別為語義 ⟹ 90 天穩定時鐘重啟**（前次重啟為 #18，2026-08-21；
#19 為格式軸未重啟）。**身分不動**〔量，真二進位〕根 `932a9f9d…`／標準根 `7038e250…`
逐字元相同——宣告住登記表而不進值（O78 ②），故本版**不是紀元**。

四項檢查：`VERSION` → `0.37.0-draft.1`；`CHANGELOG` 新增 `[0.37.0-draft.1]`（破壞性／增量／
編輯性三類齊全）；`SPEC_00` §4.4 新增一列並移動 `(目前)`（**驗過全檔只有一個**）；
兩倉 tie-back。引擎 `crates/oo/Cargo.toml` → `0.37.0`。


---

## Q-013 — 深度屬於 savepoint，不屬於 commit（弧 A 第一批）

**驗收通過 2026-08-28，一次修補回合。** 裁定 **D42–D47**（全文 `meta/oo/commit.md` §1.10）。
偵察 `nlang-tools/docs/arc_a_recon.md`（`dev a1a4339`）；工單＋探針
`docs/depth_belongs_to_the_savepoint_handover.md` ／
`crates/oo/tests/depth_belongs_to_the_savepoint_probe_test.rs`（`dev e5533d6`／`bd61f67`）；
交付 `8346d4b`；驗收 Round 1 `c2212d4`／`2d5cd1c`；Repair 1 `10b690e`。

**射程四項，同批**：S1 ○ 有地方住／S2 commit 不強制求值可重算的一格／
S3 頂層那第二個邊界／S4 forward-miss 的 `%effect` 不再說謊。
**A2（`Commit.parent`）與 A3（日誌正準形）明確不做**，理由各自具名。

**驗收數字**：全跑 **×5 逐字相同 `targets=218 passed=2106 failed=0 ignored=0`**、
conformance **162/162**、身分紅線（真二進位，known-answer `~%Math./add (1,2)` → `3` 已過）
標準根 `7038e250…` 未動、`x: 0` 全固化宇宙根 `31745ef0…` 與物件數 3 **與基線逐字相同**
（○ 沒有進 CAS）。編譯警告經比對為既有，非本弧引入。

**S1 無探針，由驗收方以量測補帳**：commit 之後 `staged` 不存在而 `savepoints/` 仍在
（D43 成立）；`LOG` 2 行、框 `#nlang/store savepoint`；**重複 evolve 同一個檔不鑄第二顆
（D47 注入條款成立）**。

### 這一弧留下的三句話

1.  **一支校準過、會紅、紅得漂亮的探針，仍然可以釘錯東西。**
    工單 r2 斷言 `contains("c: 3")`——**要求把答案存起來，與它自己要執行的 D46 ① 相反**。
    交付照做，實作因此長出 `_ if matches!(parent, Some(Value::Thunk { .. })) => forced`，
    而〔量〕**同一支程式只因提交次數不同就得到不同的根**（兩次 `067627389c…`
    ／一次 `24c1c9041b…`，前者正是弧前那顆）——**§1.5.7 那個病原地復活**。
    ⟹ **「基線紅、交付後綠」證明的是探針被滿足了，不是裁定被兌現了。**
    Repair 1 拿掉該分支後兩者同根 `24c1c9041b…`。
2.  **工單漏寫一件事，而樹裡有三支針專門抓那件事。** S1 要在 `.oo/` 加檔，工單沒說；
    兩支佈局針因此變紅，其註解逐字要求「加檔必須寫進工單」。
    **交付撞到牆、沒繞過去、寫進 §N.3——這是對的做法。**
    驗收方補宣告時修類別不修個案：第三支今天不會紅（該情境從不 `evolve`），仍一併宣告；
    `p1` 另需把 ○ 的本地 id 依 CAS 同法摺疊為 `<local-id>`，否則那支針釘的是
    「這一輪鑄了幾顆」而不是佈局。
3.  **驗收方自己造了一條假發現，被控制組推翻。** 一度判定「配方留下了但 `c` 觀測不到」，
    差一步記成本弧引入的回歸；控制組顯示 `--observe` 對一個**已提交的純原子**同樣回 `_`，
    v0.37.0 亦然 ⟹ **那個量測根本沒讀到已提交的宇宙**。已另立 Inbox 一列。
    **同一輪先用一條無效證據（`oo eval` 跑空白宇宙）支持了一個正確結論**，
    結論靠 `inspect` 才站得住——**證據無效不等於結論錯，但它必須被撤回。**

### 規格收尾（驗收方）

*   **`SPEC_10` §1.1 #1 加射程更正**：「Commit 捕獲坍縮觀測結果」**只適用於不可重現的格**；
    原文寫於觀測與注入尚未分開之時。
*   **`SPEC_10` §2.3.1 新設**（D46）：判準是 `%effect` **而且只有 `%effect`**——
    `#pure` MUST NOT 以答案取代定義／非純 MUST 捕獲並轉 `#cached`／`_|_` MUST 寫入其 `%cause`／
    **判準 MUST NOT 取決於父 Commit 持有什麼**。附上那則已量到的資料遺失。
*   **`SPEC_10` §3.1 新設**（D43／D47）：Savepoint 的耐久、身分不得為 CAID、順序、
    產生判準（注入動位置／觀測真的化約），以及 `_|_` 亦產生 ○。
    **產生判準逐字禁止以「消耗了燃料」表述**，並記下那個量測。
*   **`GLOSSARY`**：`Staged` 定義改「尚未**提交**」並註明它不是 Savepoint；新增 `Savepoint` 條。
*   **無合規向量，逐字記帳**：S1–S4 的性質全在 CLI 與 `.oo` 容器，L2 語料表達不出
    savepoint 檔、commit 投影與 evolve 後的 thunk 標籤。**162 對 162 不變。**
    交付方 Q5 獨立得到同一結論，未硬湊。
*   **依 §2.4 於收弧當日開列 Inbox 一列**：`SPEC_10` §3.1 的**觀測條款與 ⊥ 條款引擎未兌現**
    ——交付方 Q2 逐字自陳「觀測邊界今天仍不寫 ○……沒有假裝已落地」。
    **那一句是本次回報最有價值的一行。**
*   **依 §8 收弧 3b 標記**：本弧改變了根的磁碟表示（`#pure` thunk 現在留在根裡），
    Inbox 中以位元組為證據的列須重量；**全固化的宇宙不受影響**（`31745ef0…`／3 個物件不變）。

### 切版 v0.38.0 ／ v0.38.0-draft.1（2026-08-28）

**破壞性條目 #21，軸別為語義 ⟹ 90 天穩定時鐘重啟**（前次重啟為 #20，2026-08-26）。
**身分不動**〔量，標籤建置〕標準根 `7038e250…` 未移動；**全固化的宇宙逐字不變**
（`x: 0` 的根 `31745ef0…`、`.oo/objects` 3 個）⟹ **不是紀元**。
**但凡宇宙含未強制的純 thunk，其根 CAID 改變**——那是本條的爆炸半徑，且是預期的，
已明文寫入 `CHANGELOG`。

四項檢查：`VERSION` → `0.38.0-draft.1`；`spec/CHANGELOG.md` 新增 `[0.38.0-draft.1]`
（**四類**：破壞性／增量／編輯性／**未兌現**）；`SPEC_00` §4.4 新增一列並移動 `(目前)`
（**驗過全檔只有一個**）；兩倉 tie-back 以 `merge-base --is-ancestor` 驗過且同樹。
引擎 `crates/oo/Cargo.toml` → `0.38.0`。

**標籤建置驗證**（`/home/gali/nlang-baselines/v0.38.0-verify`，`oo v0.38.0`，
known-answer `~%Math./add (1,2)` → `3`）：全跑 **`targets=218 passed=2106 failed=0 ignored=0`**、
conformance **162 vectors, 162 pass, 0 fail**、一次／兩次提交同根 `24c1c9041b…`。

**`CHANGELOG` 本版多了一類「未兌現」**：`SPEC_10` §3.1 的觀測條款與 `_|_` 條款今日未實作。
把它寫進切版條目而不只留在 Inbox——一條規範條款的欠帳，應該在宣布版本的地方就說。

**§8 收弧 3a 掃 Inbox 的結果**：「`commit` 摧毀一個它算不出來的定義」**已結**
——破壞性條目 #21 逐字就是它。〔複驗，標籤建置〕提交後根裡是 `c: a + b` 而非 `c: _`。
**這條規則今天抓到了它要抓的東西**（前例：v0.27.0 條目寫了「移除頂層 `/add`」，
而 Inbox 那列又活了四個月）。

**過程紀律一則**：本次 tie-back 全程使用 `git -C`。上一版（v0.37.0）在同一步用了 `cd`，
第二個 `git merge` 因此在 spec 倉跑了一次 no-op 並**回報成功**，tools 的 tie-back 沒有發生
——由 `merge-base --is-ancestor` 抓到，不是 `git diff`。**那個假的成功回報，
只有一個獨立於它的量測能拆穿。**

**⚠ 2026-08-29 事後量測：v0.38.0 把一個已知缺陷的表面積擴大了一倍，而本弧沒有察覺。**

〔量 2026-08-29，v0.38.0 標籤二進位；known-answer `~%Math./add (1,2)` → `3` 已過〕
40 個並行 `oo evolve`（各加一個不同欄位），四輪：

| | staged 存活欄位 | `savepoints/LOG` 記載的 ○ | 目錄檔數 |
| :-- | --: | --: | --: |
| trial 0 | 4／40 | 5 | **6（孤兒 1）** |
| trial 1 | 4／40 | 4 | 4 |
| trial 2 | **5**／40 | **6** | 6 |
| trial 3 | **4**／40 | **6** | 6 |

*   **舊的一半原封不動**：`control_plane` §1.4.3 於 2026-08-05 量到「41 → 2 個欄位，
    零錯誤」，**十六個 minor 版之後仍是同一個病**。這一半不是本弧造成的。
*   **新的一半是本弧加的**：40 次位置移動只鑄出 4–6 個 ○ ⟹ **D47 的注入條款
    在並行下不成立**；且 trial 2／3 的 **○ 比存活欄位還多**（6 > 5、6 > 4）
    ⟹ ○ 鏈記載了 `staged` 沒有的血緣。
*   **儲存自我不一致的窗確實存在但不必然**：trial 0 的 `LOG` 記 5 筆而目錄有 6 個檔
    （`0000000000000006` 是孤兒），**後三輪未再現**。照實記——**這是競爭窗，
    不得寫成穩定重現**。
*   〔讀〕成因同源且在同一個函式：`savepoint.rs::record` 先 `recorded_ids()`
    再 `mint_id(&ids)`（id ＝ 計數＋1）再整檔重寫 `LOG`——**讀-改-寫，
    而身分由讀到的計數決定**。`atomic_write`（`storage.rs:15`，temp＋rename）
    保證的是**單檔不半截**，不保證跨檔或跨行程。

**這不是新缺陷，是舊缺陷長出了第二份。** 依「修類別不修個案」，
修法是 **Q-014（原子單位）＋ Q-016（compare-and-swap ＋重試）**，
**不是在 `savepoint.rs` 打補丁**；亦**不構成 `interrupt-candidate`**——
類別未變，而 Q-014 今天就已經是 Ready 首位。

**協定面的教訓已寫成 §8 收弧 3c**：凡在 `.oo/` 新增一種耐久檔，
既有的並行／損壞量測必須對新檔重跑一次。3b 只治「換掉一種表示法」，
**新增一種檔不在它的射程裡**。〔更重的一點〕`STATUS` §335 W8′ 早就逐字預言了這筆債
（「W10/W11 每新增一種耐久檔，這筆債就貴一次」）——**債被預言了，
但收弧時沒有人去收**；工單沒有要求並行探針，驗收方也沒有補。

---

## 切版 v0.39.0 / v0.39.0-draft.1（2026-08-30）— 一個本來就是集合的工作集

**Q-014（弧 A 的旁支，非 W10 原題）。裁定 D48／D49。一輪零修補。**

`SPEC_10` §3 第 2 款一直寫著「Staged：……未提交的定義**集合**」，而參考實作把那個集合
存成**單一可變格子**。那個格子就是全部的缺陷。〔量 2026-08-30，v0.38.0 標籤二進位〕
40 個並行 `oo evolve`、各加一個**不同**欄位 → **存活 3／40**（五輪 3–6），
**零錯誤，每個行程都回報成功**。

**這不是一個更好的設計，是第一個與規格既有那句話相符的實作。**

四項檢查：`VERSION` → `0.39.0-draft.1`；`spec/CHANGELOG.md` 新增 `[0.39.0-draft.1]`；
`SPEC_00` §4.4 新增一列並移動 `(目前)`（**驗過全檔只有一個**）；
兩倉 tie-back 以 `merge-base --is-ancestor` 驗過且同樹。引擎 `Cargo.toml` → `0.39.0`。
**全程 `git -C`。**

**標籤建置驗證**（`/home/gali/nlang-baselines/v0.39.0-verify`，`oo v0.39.0`，
known-answer `~%Math./add (1,2)` → `3`）：

*   全跑 **`targets=219 passed=2112 failed=0 ignored=0`**、exit 0、`^error` 0
*   conformance **162 vectors, 162 pass, 0 fail**
*   **主張：40 並行三輪皆 40／40**，注入檔 40
*   身分：`x: 0` 根 `31745ef0…`、物件數 **3**、標準根 `7038e250…`

**破壞性條目 #22，語義軸 ⟹ 90 天時鐘重啟**（前次 #21，2026-08-28）。
**身分不動 ⟹ 不是紀元**——注入不進 `objects/`。
**爆炸半徑**：`.oo/staged` 消失，改 `.oo/injections/<本地 id>`。

### §8 收弧 3a／3b 的掃描結果

*   **3b 無事可標**：〔量〕Inbox 中**沒有任何一列**以 `.oo/staged` 的位元組為證據。
*   **3a：那列「提交撞 ⊥ 時逐字回報 `Commit successful` 且 exit=0」未被本條結掉。**
    〔複驗，v0.39.0 標籤建置〕`c: c + 1` → `evolve` rc=0、`commit` **rc=0**、
    輸出 `Commit successful: hash:…`。**仍在。**
    ⟹ 現在有一個乾淨的對照：**D49 的工作集 ⊥ 被拒（rc≠0），而發散值的 ⊥ 照樣靜默提交成功。
    同一個符號、兩條路、修了一條。** 這是 D33「必須停下並回報」欠帳的第二個拼法。

### 兩次錯路，都是驗收方的，都值得記

1.  **「目錄就是 log」是錯的。** 提議把 ○ 鏈改成 append-only，理由是「孤兒類別會消失」。
    **建檔是原子的，`readdir` 不給插入序**——目錄是集合不是序列。meet 子集不需要序，
    但 **`pin` 不可交換**（〔量〕同兩筆注入反序得到不同的值），而目錄供不出 pin 要的序。
    **而那個提議等於採用偵察前兩段才標為隱患的那個面**（`.oo/peers/directory`，
    append 且**完全沒有 `fsync`**），驗收方是讀過那張表才提的。
2.  **一條為了避免上一弧錯誤而特地寫的完成條件，本身寫反了。** 上一弧的教訓是
    「探針不得斷言脆弱的具體數，要斷言不變式」。於是寫了「每個 LOG 行都有對應檔案、
    且 LOG 行數 ≦ 目錄檔數」——**拿真實的孤兒（LOG 5、目錄 6）逐條求值，兩條款皆 PASS**。
    它釘的是**懸空指標**，而病是**孤兒**；孤兒讓目錄**大於** LOG，不等式反而成立。
    ⟹ **避開了脆弱數字的坑，掉進了方向寫反的坑。同一個失敗類別，高一層。**
    最終探針斷言的是一個**等式**：**被告知成功的行程數 ＝ 工作集反映的注入數**。
    數字可以因與本弧無關的理由而錯；**一個沒有留下痕跡的成功不會。**

### 規格側

**`SPEC_10` §2.2.2 新設 [Core Requirement]（D49）。** §2.2.1 那句「meet 為 ⊥ 時
演化**不得**發生」連同緊接的「**這一半引擎向來如此**」——那個括號就是線索：
**它寫於只有一個寫者、一個格子的時候**。新節分開循序（仍須拒絕，探針釘住）
與並行（兩筆都保留、回報 ⊥ 落在哪個座標、離開碼非零，**不得以丟棄化解**——
較晚者需要序而集合沒有序，**以到達順序裁決等於讓答案取決於排程**）。
**附自陳留白**：多重衝突時報哪一個座標未規定，〔量〕隨執行變動；**身分不受影響**（提交被拒）。

**這是本週第三條「寫於某個區別存在之前」的條文**：§4.1.2 寫於 local／published 之前；
§3.1 的順序 MUST 寫於注入模型之前；§2.2.1 寫於有第二個寫者之前。
**每一條在它自己的世界裡都是對的。**

**`GLOSSARY` §11 縮寫**（一個縮寫一個意思；`CAS` ＝ 內容定址儲存）與
**`REAL_01` §4.2 的 `staged` 行**同批出貨。§4.2 其餘部分與現況的落差已入 Inbox
——**除了 `objects/` 與 `HEAD` 兩個名字，那份參考佈局幾乎沒有一項對得上**。

### 探針完整性的一則新紀律

交付方拿掉兩條 `#[ignore]`（正確），但 `rustfmt` 順手重排了探針檔裡一處 assert 訊息，
而 §N.5 逐字寫「本檔其餘一字未動」——**那句話因此是假的**（語義為零，不值一個修補回合）。
⟹ **`rustfmt` 不得掃過探針檔**，否則「一字未動」這句永遠無法誠實地說出口。

### §8 收弧 3c 的執行結果（2026-08-30，切版後）

本弧在 `.oo/` 新增了一種耐久檔（`injections/<32-hex>`）⟹ 3c 觸發。
〔量 2026-08-30，v0.39.0 標籤二進位 `/home/gali/nlang-baselines/v0.39.0-verify-target/release/oo`；
known-answer 已過：`oo eval '~%Math./add (1,2)'` → `3`〕**40 個並行 `oo evolve`，各加一個相異欄位，三輪**：

| 輪 | `injections/` | `status` 欄位 | rc=0 | `savepoints/LOG` | `savepoints/` 目錄 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 0 | **40** | **40** | 40 | **10** | 10 |
| 1 | **40** | **40** | 40 | **8** | 8 |
| 2 | **40** | **40** | 40 | **6** | 6 |

**新檔乾淨；3c 真正抓到的是舊檔。** 這一條規則的來歷是「新增一種檔會讓舊缺陷長出新的一份」，
而今天它給出的是**同一件事的第二種形**：新檔沒有復現舊缺陷，**但把舊檔的缺陷從隱形變成了顯形**。

v0.38.0 時兩層一致地錯（4–6 個欄位、4–6 個 ○）——`LOG` 是一份**對錯誤的值忠實**的紀錄。
v0.39.0 之後值層全對而 ○ 層仍是 6–10 ⟹ `LOG` 成為一份**對正確的值不忠實**的紀錄，
落差由 **0 漲到 30–34**。`D47` 的注入條款（位置變 ⟹ 產生 ○）在並行下仍不成立。

**而那份紀錄自洽**〔量，三輪逐檔〕：id 連號 `…0001`–`…000a`、無重複、**無孤兒**
（`LOG` 行數 ＝ 目錄檔數）。⟹ **Q-014 完成條件 (ii) 這三輪碰巧成立，不是被修的**——
碰撞的兩個行程鑄出同一個 id，於是**互相覆寫**而不是留下孤兒。
**一份連號、無孤兒、內部自洽的紀錄，遺漏了 30–34 次真實的位置移動**：
**任何只檢查 `LOG` 自身一致性的探針都會是穩定綠的**，這是本檔上一節那個
「不變式寫反了」的同型錯誤，而這次的綠不是碰巧。⟹ 已逐字寫進 Q-014b 的完成條件 (iii)。

〔讀〕成因未動：`savepoint.rs:52` `record` ＝ `recorded_ids()` → `mint_id(&ids)`（id ＝ 計數＋1）
→ 整檔重寫 `LOG`；唯一呼叫者 `universe.rs:894`，**與寫注入的 `:886` 相鄰兩行**。
**○ 層仍唯寫**（`savepoint::load` 仍 `#[allow(dead_code)]`），而注入層今天已有
`load_all`／`fold`／`clear` 三個產品路徑讀者 ＋ 6 支探針依賴
⟹ **W8′「每新增一種耐久檔這筆債就貴一次」在同一弧內同時被兌現與被反證**：
新檔沒有加債，舊檔的債漲了。

**未量的一半，照實記**：3c 說的是「並行／損壞量測」，**本次只跑了並行**。
崩潰／斷電窗對 `injections/` 未量（工單 §7 已先自陳為缺口），本條不視為已執行完畢。

---

## v0.40.0 ／ v0.40.0-draft.1 — a record that agrees with itself（Q-014b，2026-08-30）

**弧 A 的 A1。** `commit.md` §4.1 的四項至此走完兩項：A4 ＝ Q-013（v0.38.0）、
**A1 ＝ 本弧**；A2／A3 ＝ Q-015，未開。**這份對應此前沒有任何一份帳寫下來過**，
是用戶 2026-08-30 問「規格還沒加 savepoint 細節，是不是設計沒走完」時對出來的。

### 這一弧修的是什麼

〔量，v0.39.0 標籤二進位〕120 個並行 `oo evolve`、各加一個相異欄位
→ Savepoint **96–115／120**，**每個行程都回報成功**。

而那份紀錄**自洽**：id 連號、無重複、**無孤兒**——因為碰撞的兩個行程讀到同一個計數、
鑄出同一個 id，於是**互相覆寫**，而覆寫不留孤兒。

⟹ **一份連號、無孤兒、內部自洽的紀錄，遺漏了三十次真實的位置移動**，
且**任何只檢查該紀錄自身一致性的斷言在這個缺陷上都是穩定綠的**——不是碰巧綠。

### 兩則裁定，其實是一句話

**D50（複數）** 與 **D51（覆蓋關係改變也產生 ○）** 合起來是 `commit.md` §1.11、
承重**第 12 句**：**歷史層不繼承值層的冪等性。**
meet 冪等是值層不需要協調的理由，**而事件不冪等**；
已知**五個實例**同一個形——**拿值層的性質當歷史層的判準**，
**而 D47 自己指認過這個類別錯誤一次，卻只修了一半**（判準從 combo 換成格上的位置，兩者都在值層）。

**用戶的兩次提問各推進一格。** 第一次指出「順序」原本想講的是 **`Savepoint` 有 parent**
——而那句話逐字就在 `commit.md` §1.7.2（用戶 2026-08-03）；
第二次裁複數，並往下推「最後可能會像 os 的 `fork()` 一樣」。
**`fork()` 的類比只成立到一半**：分叉是一等事件、parent 邊無條件記錄 ✓，
但 **n/ 沒有 join 動詞** ⟹ §0.1 第 3 句就地更正：
**不是只剩撤回沒有落點，是撤回與匯流兩支都沒有**，而兩者缺席的理由同一個。

### 驗收方複驗到、而理由比用戶給的更強的一件

用戶說單數是「隨欄位從 `Commit` 搬過來的」。〔量〕**控制面 `REAL_01` §2 自始即宣告
`"parents": ["hash:…"]` 為陣列**，而 `value.rs:1765` 是 `Option<ContentHash>` 單數
——`commit.md` §2.6 早就把這一列記為不合。
⟹ **規範面本來就是複數，單數只活在 Rust；搬家時搬走的正好是不合的那一半。**

### 探針：這一次的教訓是「紅得漂亮還不夠」

**r1 的寬度是校準出來的，不是選的。** 40 個行程在 release 上每次都紅（6／8／10 對 40），
但在 `cargo test` 的 **debug** 建置下**五次會綠一次**——debug 的 `oo` 大半時間在啟動，
讀-改-寫的窗只佔一小部分。
**一支五次只紅四次的紅不是釘子**：跑一次看到綠，就會得出「不必做」的結論。
改為 **120** 之後 **12／12 紅，最差 115／120**。
⟹ **上一弧的教訓是「不變式不要寫反」，這一弧的是「要問它多常紅」。**

**明文沒有釘的一格，寫進探針而不是留白**：D51 的**匯流**在 CLI 層沒有針——
兩個並行注入同一個檔，**兩顆 ○（真分叉）與一顆（後者看見前者、候選是線性 no-op）都是對的**，
取決於排程；在那裡斷言一個數字**等於釘住排程器**。改以工單 Q3 要可跑的示範，交付方給了
（種一個分叉再循序 no-op，第四顆 ○ 的框逐字 `parents: aaaa… bbbb…`，**循序、可重跑**）。

**S4 是最容易做錯的一項，而它被逐字寫死在工單裡**：D51 **不是**「每次成功的 evolve 都鑄」。
循序 no-op 的候選只有一個父（當前唯一 tip）且值與它相同，**什麼都沒加**；
讀成「一律產生」會讓一個**沒有回收機制的集合**在重複的無效操作下**無界成長**
——**那正是 `fork()` 類比裡 fork bomb 的位置**。探針 `g1` 是守衛，
〔驗收方複驗〕同一個檔循序 evolve **20 次 → ○ 仍是 1 顆**。

### 驗收方寫工單時才想到、而交付方解對的一件

**Q2（既有倉）**：v0.38／v0.39 落地的 ○ 沒有 `parents:` 行，
純導出會判**每一顆舊 ○ 都是 tip** ⟹ 第一顆新 ○ 會宣稱一次**從未發生的多路匯流**。
交付方報了三條路的價，走相容那條：**缺 `parents:` 且名字仍是 16 位計數者，
依檔名序推導為一條鏈** ⟹ 第一顆新 ○ 指向舊鏈**末端**。
〔驗收方複驗〕用 v0.39.0 造 3 顆舊 ○ 再用新引擎 evolve，新 ○ 的 `parents`
逐字是 `0000000000000003`。**舊檔原地不動，是讀時推導不是遷移。**

### 探針完整性

**diff 只拿掉兩個 `#[ignore]`，本檔其餘一字未動，`rustfmt` 沒有掃過它。**
上一弧新立的那條紀律第一次被遵守，「一字未動」這句第一次是真的。
`ignored=0` ⟹ 沒有第三支被順手關掉。

### 規格側

`SPEC_10` §3.1 **順序款 → 前驅款**（D50）＋新增 **前驅不得由到達順序決定（MUST NOT）**；
**產生判準加 (c)**（D51），並把「**不得讀成一律產生**」寫成 MUST NOT；
`REAL_01` §4.2 補上 `savepoints/`——在此之前，**`SPEC_10` §3.1 以五條 MUST
立法了一個目錄，而耐久佈局那一章不知道它存在**〔量：`spec/zh_TW/` 全樹 `savepoints` 零命中〕。

### 未兌現，逐字記帳

*   **§3.1 判準 (b) 與 `_|_` 那一款仍為零。** 成因**不只是** Q-018：
    〔量〕`oo run … -o` 確實化約了 thunk（`~%Math./add (1,1)` → `2`）而 ○ 不動，
    **而今日的記錄介面接受的是一個值，表達不了「觀測化約了什麼」**。
*   **判準 (a) 的實作仍比對「前一顆的位元組」而非格上的位置**
    ⟹ 提交邊界之後的第一筆重複注入仍鑄一顆位置未移動的 ○。
*   兩件工單都逐字寫過本弧不修 ⟹ **交付做到了它說的，也沒做它說不做的。**

### 驗收方自己的一件

差一步用 `--version` 判斷二進位是不是新碼：它自報 `v0.39.0-721-gdbb7321+`
（**工單那一顆**）而 `git describe` 是 `v0.39.0-722-ged68b8d`。
改問行為（跑一次 evolve 看 ○ 是不是 32-hex、框上有沒有 `parents:`）才過關。
**那是 Inbox 該列的第三個實例，而這次重現成本是零**，已補進該列。

### 數字（標籤建置 `/home/gali/nlang-baselines/v0.40.0-verify`，`oo v0.40.0` 無後綴）

*   全跑 `--no-fail-fast`、逐 target 聚合：**`targets=220 passed=2118 failed=0 ignored=0`**，
    exit 0、`^error` 0。六支本弧探針全綠。
*   conformance **162／162**。
*   **120 並行三輪：宣稱成功 120／○ 120／欄位 120／注入 120**（基線 96–115）；
    `.oo/savepoints/LOG` **已不存在**。
*   身分：`x: 0` 根 `31745ef0e8bfde3d…`、物件數 **3**、標準根 `7038e2504b8ef4d4…`。
*   `rollback`／`gc`／`migrate` 之後 ○ 的檔數與位元組**完全不變**。
*   循序 no-op ×20 → ○ 由 3 增為 **4**（只有第一筆真的移動了位置）⟹ **不是 fork bomb**。
*   S5：唯一一顆 ○ 自指 → `Error: savepoint cycle: ids nonempty and tips empty`、rc=1、不鑄。

**⚠ S5 這一項驗收方第一次量錯了**：腳本讓**所有** ○ 都指向同一顆，於是 tips 根本不是空的，
rc=0 是**正確**行為而驗收方差一步把它讀成回歸。重做成「唯一一顆 ○ 自指」才真的碰到那一格。
**又一次「先證明你的量測碰到了你以為它碰到的東西」。**

### §8 收弧 3a／3b 的掃描結果

*   **3b（本弧換掉磁碟表示：`LOG` 移除、框多一行、id 由計數改亂數）——兩列重量，兩列都仍開**：
    「判準 (a) 比對的是位元組不是位置」〔重量：`evolve a → evolve b → commit → evolve a`
    仍鑄第三顆，而第二次 commit 只多一個物件 ⟹ root 未變〕；
    「判準 (b) 與 `_|_` 那一款兌現度為零」〔重量：`run -o` 化約了 thunk 而 ○ 不動〕。
    **兩件工單都逐字寫過本弧不修。**
*   **3c 不觸發**：本弧**移除**了一種耐久檔，沒有新增。
*   **3a：「提交撞 ⊥ 時逐字回報 `Commit successful` 且 exit=0」那列未被 #23 結掉**
    〔量，標籤建置：`c: c + 1` → evolve rc=0、commit rc=0〕。**連續第二次切版複驗仍在。**
*   `REAL_01` §4.2 失真那列**部分結掉**（`savepoints/` 已補入），其餘失真項不變。

### 版本判定

**破壞性條目 #23，格式軸 ⟹ 90 天穩定時鐘不重啟**（前次重啟為 #22，2026-08-30）。
理由：沒有任何程式改變意義、沒有任何 CAID 移動、且 Savepoint 依 `SPEC_10` §3.1 **永不旅行**
⟹ 沒有第二方會被打斷。判定沿用**條目 #19**（`encoding` 4 → 5）的先例。
**驗收方提出，用戶 2026-08-30 確認「不重啟」。**

---

## Q-015 — 一份被寫了兩次的歷史（2026-08-31；**四個修補回合**）

**弧 A 的 A2 ＋ A3 的第一半。** 裁定 **D52**（○ 長出提交邊、`Commit.parent` 不再設定）／
**D53**（鑄造圖與呈現圖不必同形，呈現圖是鑄造圖的純函數）／
**D54**（鑄造圖的節點＝○，提交是註記）／**D55**（提交 ○ 帶兩條邊：時間覆蓋與祖先）。

### 這一弧修的那句話

〔開弧前量〕**○ 與 ● 從不互相指涉**——○ 的框裡沒有任何 CAID，`Commit` 的五個欄位
沒有一個指向 ○ ⟹ **§4.1 的 A2 原話「歷史走訪須先改走 ○ 鏈」走不通，因為 ○ 鏈裡沒有歷史。**
`commit.md` §1.7.1 說「那是兩張圖，不是一張」；今天兌現的是它的字面意思——
**兩張圖，而且沒有一條邊把它們接起來。**

### 驗收數字（修補回合 4 之後）

*   全跑 ×3 `--no-fail-fast --test-threads=1`：**每次 exit 0、221 target、2127 passed、0 failed、`^error` 0、失敗測試名為空**。
*   conformance **162／162**。
*   身分：`x: 0` 根 `31745ef0e8bfde3d…`、物件數 **3**、標準根 `7038e2504b8ef4d4…`。
*   **$H_1 = E-V+C$**：N ＝ 3／10／20 皆 **0**（$V=2N$、$E=2N-1$、$C=1$）。
*   **跨版本混鏈**（真 v0.40.0 標籤二進位造倉）：`oo log` ＝ `new4 old3 old2 old1`；
    `oo gc --grant gc` **removed 0 objects**；最舊那顆仍 `inspect` 得到。
*   **rollback 與基線逐字相同**：兩邊皆 `final gen1`、各恰一行 `abandoned`。
*   **squash 對被回溯掉的 base**：兩邊皆 `Error: squash base is not an ancestor of HEAD`。
*   弧探針 **9／9**。

### 四個回合，而三次是工單的鍋

| 回合 | 缺陷 | 誰的鍋 |
| :-- | :-- | :-- |
| **1** | 線性 session 長出憑空的洞：$H_1$ ＝ 0／0／1／3／**8**（N＝1／2／3／5／10）⟹ **十次提交宣稱八次不存在的匯流** | **交付**（與 S2 的公開偏離） |
| **2** | 修好拓撲後**祖先壞了**：rollback 之後被放棄的整段回到 log（基線 2 列 vs 交付 **5 列**），且 **`squash` 接受被回溯掉的 base 並真的產出 squash commit** | **工單**（S2 把兩個關係壓成「恰有一個父」）⟹ **D55** |
| **3** | 舊倉上 commit 一次再 `gc`：物件 **7→3**、log **3→1**、兩顆舊 commit `CAID not found` ⟹ **無聲且不可回復的資料遺失** | **工單**（A2.6 寫「鑄造當下 HEAD 的那顆提交 ○」，而本弧之前的 commit 沒有 ○） |
| **4** | 上一回合為此加了 `predecessor_by_timestamp`：**掃遍 store、以掛鐘順序猜祖先** | **驗收方的探針**（舊 G7 造了一個真實世界產生不出來的狀態） |

**⚠ 回合 4 那一件最值得留**：舊 G7 用**本弧引擎**造 commit 再剝掉註記，
剩下 `parent: None` ＋ 無 ○ 點名——**不可能出現的狀態**。交付方為了讓它綠，
加了一個從時間戳推導祖先的機制，而**那正是本弧整個在反對的事**（§1.7.1：本地圖是**宣告**的）。
**更難看的是工單早就寫對過**：§4「逐字記下沒有探針的兩件」第 2 條原文就是
「跨版本混鏈**造不出來**……由驗收方用 v0.40.0 標籤二進位手量」。**我寫了那段，然後還是去寫了那支探針。**

### 驗收方本弧補了三支探針，三支都是工單自己漏掉的性質

**G5**（線性 session 必須 $H_1=0$，回合 1 紅）／**G6**（回溯段必須離開 log，回合 2 紅）／
**G7**（走訪與回收必須走同一條邊；**第二版**，第一版錯了見上）。
**三支的測試修改權皆屬驗收方。**

### 兩件記在驗收方帳上的射程錯誤

1.  **走訪的讀者是六個不是五個**——工單漏了 `gc::mark`，交付方補上。
    `mark` 沿物件裡的 CAS 邊走，而 R2 已證明新 commit 的位元組不含前一顆的 digest
    ⟹ 不補雙讀，`oo gc` 會收掉 `oo log` 還走得到的歷史。
2.  **G3 對回合 1 的缺陷是穩定綠的**：它只量一次 commit 前後的 $H_1$，
    而**洞不是在 commit 開的，是在下一次 evolve 開的**。
    而那個建置的全跑是 **221／2126／0** ⟹ **全綠不等於被檢驗過**的最乾淨實例：
    **沒有人把「這段歷史說了什麼」當成可以量的東西，而 D53 把它變成了一個數字。**

### 一條新的常設規則（本弧賺到）

**全跑的聚合必須連失敗的測試名一起留。** 〔起因〕驗收方的聚合只留計數，
於是三次跑出「1 綠 2 紅」時，**手上沒有任何東西能分辨「交付有偶發缺陷」與「我自己剛加了一支紅」**。
**「一支五次只紅四次的紅不是釘子」的反面同樣成立——一支三次只綠一次的綠也不能當綠**，
而兩個方向都要**先知道紅的是誰**才判得出來。**只留計數＝把證據丟掉。**

### 規格收尾（驗收方，已完成）

*   **`SPEC_10` §3.1 新增三款**：**提交亦產生 Savepoint（MUST）**（D52／D53，含「不得同時指向多個前驅」
    及那個八次假匯流的量測）／**前驅與祖先是兩個不同的關係（MUST）**（D55，含兩種混用各自的實測失效形）／
    **祖先不得由時間或到達順序導出（MUST NOT）**（D55，含毫秒與 54 ms 的量測）。
*   **`SPEC_08` §6.2 §578 射程更正**：本款寫於 `Commit.parent` 是唯一祖先載體之時；
    **所拘束的是「承載祖先的那條邊」，不是欄位的名字**。要求未變，指名的載體變了。
*   **`REAL_01` §4.2**：`savepoints/<local-id>` 那行補上提交與祖先兩項註記。
*   **§8 收弧 2a：四條新條文引擎全部已兌現**（R1／G5／G6／G7 逐一釘住）⟹ **不開 Inbox 列**。
*   **無合規向量，逐字記帳**：四款的性質全在儲存容器與 CLI 走訪，語料形式無法表達
    （沿用條目 #24 之前 Q-038 的先例）。**162 對 162 不變。**

### §8 收弧 3a／3b 的掃描結果（v0.41.0 切版當日）

*   **3a：條目 #24 掃 Inbox ⟹ 結掉一列。**
    **「混鏈之下 `squash` 的祖先檢查可能掛錯鏈」已結**〔複驗，真 `v0.40.0` 造的三顆舊倉
    ＋ 本版再提交一顆〕：`oo log` ＝ `new4 old3 old2 old1`，
    **對最舊那顆下 `squash --grant squash` 成功**（log → `compressed old1`）。
    **D55 的祖先邊把這一格一併解掉了**——該列開列時是「本弧沒宣稱要修」。
*   **3a：「提交撞 ⊥ 時逐字回報成功且 exit=0」那列仍未被 #24 結掉**
    〔量：`c: c + 1` → evolve rc=0、commit rc=0〕。**連續第三次切版複驗仍在。**
*   **3b（本弧換掉磁碟表示：○ 的框多兩項註記、新 Commit 不再含前一顆 digest）
    ——兩列重量，兩列都仍開**：判準 (a)〔提交後再注入同一定義：物件 3 → 3 而 ○ 3 → 4〕；
    判準 (b) 與 `_|_`〔`run -o` 化約 thunk 得 `2` 而 ○ 不變；⊥ 觀測 rc=0 而 ○ 不變〕。
    **四份工單都逐字寫過本版不修。**
*   **3c 不觸發**：沒有新增耐久檔種類（是既有的框多兩項註記）。

### 版本判定

**破壞性條目 #24，格式軸 ⟹ 90 天穩定時鐘不重啟**（前次重啟為 #22，2026-08-30）。
理由：**沒有任何 CAID 移動**；**Commit 不旅行**〔量〕OODP 取用處理器只服務 `get_value`，
`get_commit` 在 `oodp.rs` **零命中** ⟹ 網路上沒有第二方被打斷；
**受影響方是同一顆磁碟上的另一個二進位，而它並未被鎖在門外**〔量〕
`v0.40.0` 對本版寫成的倉 `oo log` 印 1 列而非 3 列，**但仍讀得到 HEAD、仍 inspect、
仍 evolve、仍 commit（rc=0）** ⟹ **走訪降級，不是打不開**（對照條目 #18）。
判定沿用 **#23／#19**。**驗收方提出，待用戶確認。**

### 標籤建置複驗（v0.41.0，切版末步）

二進位 `/home/gali/nlang-baselines/v0.41.0-verify/target/release/oo`，
`oo --version` → **`oo v0.41.0`（無後綴）**；known-answer `~%Math./add (1,2)` → **`3`**，
對照 `add (1,"x")` → **`_|_`**（證明呼叫發生了）。

*   全跑：**exit 0、221 target、2127 passed、0 failed、`^error` 0、失敗測試名為空**
    ——**與 `dev` 建置逐項相同**。
*   conformance **162／162**。
*   身分：`x: 0` 根 `31745ef0e8bfde3d…`、物件數 **3**、標準根 `7038e2504b8ef4d4…`。
*   **$H_1$**：N ＝ 3／10／20 皆 **0**。
*   **跨版本混鏈**（真 `v0.40.0` 標籤二進位造倉）：`oo log` ＝ `new4 old3 old2 old1`；
    `oo gc --grant gc` **removed 0 objects**；最舊那顆仍 `inspect` 得到。
*   **rollback 與 squash 兩組與 `v0.40.0` 基線逐字相同**：
    `final gen1`／各恰一行 `abandoned`／`Error: squash base is not an ancestor of HEAD`。

**切版四項清單複驗**：`VERSION` ＝ `0.41.0-draft.1`；`CHANGELOG` 新節 1 個；
`SPEC_00` §4.4 新列 1 個且 **`(目前)` 計數 == 1**；tie-back 兩邊
`merge-base --is-ancestor` 皆 YES 且**樹逐位元組相同**。
外加 `crates/oo/Cargo.toml` ＝ `0.41.0`。

**標籤**：super `v0.41.0`（`07b8847`）／spec `v0.41.0-draft.1`（`f060ad0`）／
tools `v0.41.0`（`abf5c9f`）。

---

## Q-017 — 一次回報成功的提交，其實是一個 `_|_`（2026-08-31；**兩個修補回合**）

裁定 **D56**（§4.1.2 射程軸改為「操作者是否被告知」；排除款以回報為前提）／
**D57**（知情之事實是**審計不是授權**，記在 ●）。承 **B1**（2026-08-06）。

### 這一弧兌現的是一條寫了二十五天沒被實作的 MUST

`SPEC_10` §4.1.2「回報的內容（MUST）」逐字：「引擎**必須**指出 `_|_` 落在哪些座標，
而**不僅回報「成功」**。**靜默地固化一個帶矛盾的狀態，等於讓操作者在不知情下做決定。**」

〔開弧前量〕**單寫者、三個指令**：`c: c + 1` → `evolve` 無輸出 rc=0 →
`status` 逐字印 `c: c + 1` → `commit` 逐字 `Commit successful` rc=0 →
根裡是 `c: _|_ (%cause: #divergent)`。

### 驗收數字（修補回合 2 之後）

*   全跑 ×3：**每次 exit 0、222 target、2132 passed、0 failed、`^error` 0、失敗名為空**。
*   conformance **162／162**；身分 `31745ef0…`／**3 物件**／`7038e250…`；弧探針 **5／5**。
*   〔量〕現行 layout：`c: c + 1` → **`#divergent at c`** ＋ `Commit successful`、**rc=0**、HEAD 寫入。
*   〔量〕舊倉（`layout=2`）未遷移 ＋ 帶 ⊥ 的提交 → **rc=1**、HEAD 不動、**`v0.41.0` 仍 rc=0**；
    同一個舊倉的**乾淨**提交 → **rc=0**，`v0.41.0` 仍 rc=0。
*   〔量〕遷移後 `v0.41.0` 得到 **`store layout declaration "layout=3" is not supported`**
    ——**不再是 `#caid_mismatch`**。
*   〔量〕**復原路徑真的管用**：被拒之後工作集仍在 → `oo migrate` → 同一筆提交落地，**一個字都沒掉**。

### 兩個修補回合，兩次都是驗收方的射程

| 回合 | 缺陷 | 誰的鍋 |
| :-- | :-- | :-- |
| **1** | 帶標記的 commit 讓 `v0.41.0` **完全打不開那個倉**（log／status／gc／evolve／commit 全 rc=1），而它說的是 **`corrupt`——假的** | **裁定**（D57 只為 CAID 移動定價，未為讀相容定價） |
| **2** | 升 layout 之後，**未遷移的舊倉仍會被寫成那個說謊的鎖死** | **工單**（S7 寫的是**機制**「migrate 要能前進」，而該守的是**不變式**） |

**⟹ 本弧賺到的常設教訓**：

> **射程要寫不變式，不要寫機制。**
> 寫機制，交付方會把機制做得很對，而不變式從旁邊漏掉。

**這是同型的第四次**（Q-015 的 S2「恰有一個父」／S5 的讀者表漏 `gc::mark`／
A2.6 的祖先邊漏掉「本弧之前的 commit 沒有 ○」）。**四次都是驗收方寫的射程。**

### 交付方做對而值得記的三件

1.  **Q4 沒有用推論代替量測**——工單指名要量跨版本，交付方量了，**而且量到的是壞消息，照實寫**，
    並在 N.7 正確判斷「這是 D57 的後果不是實作選錯」。**那份自陳直接換來了兩則裁定。**
2.  **`STORE_LAYOUT_MIGRATABLE_FROM` 是封閉清單不是範圍**，註解自己指出
    「一旦 current 變成 5，未來的 `layout=4` 不得溜過去」——**比工單要求的嚴。**
3.  **修補 2 的理由比工單清楚**：舊引擎驗證不了的是**帶標記的 commit digest**，不是每一次寫入
    ⟹ 該擋的是那一種提交，不是那個倉。**於是沒有踩到 ⊥ 的人完全不受影響。**

### 規格收尾（驗收方，已完成）

*   **`SPEC_10` §4.1.2**：射程款加 D56 的修訂框（「顯式」是關於意圖的主張，
    **排除款以上一款之回報為前提**）＋**新增兩款**：
    **知情之事實必須留在歷史（MUST）**（D57，含「根逐位元組相同 ⟹ 同意進不了根」的實測）／
    **該標記為審計而非授權（MUST NOT）**（不得要求能力或旗標；不得宣稱多於實際發生者）。
*   **`SPEC_10` §2.3 兩行殘留就地更正**：「語義」那行寫於 D46／D48 之前；
    「原子性保證」的後半**已刪**——它與 §4.1.2 開頭所引者是同一條規則，
    2026-08-06 拆解時**漏了本節這一份**，而 §4.1.2 的量測已說明它為何永不開火。
*   **`REAL_03` §6.8 新增判例三**：同一款、另一條軸、與標準根無關
    ⟹ **本款拘束的不只是標準根那條軸**。
*   **`REAL_03` §6.8 新增 MUST NOT**：**版本落差不得報成完整性失效**
    ——「我比你新」與「你的位元組壞了」是兩件事，**而只有後者要求操作者去搶救資料**。
    〔§8 收弧 2a 已量：**引擎已兌現**〕`layout=9` → `store layout declaration … is not supported`；
    `encoding=9` → `object encoding version 9 is not supported` ⟹ **兩軸皆在閘上誠實拒絕，不開 Inbox 列。**
*   **Inbox 新開一列**：`oo status` 與提交後的根對同一個倉給出兩個答案
    （工單逐字寫明本弧不修；**且它不是 §2.2.1 的違反**——該節被自己的第一句閘住，條文夠不到它）。
*   **無合規向量，逐字記帳**：性質全在 CLI 回報與容器宣告，語料形式無法表達。**162 對 162 不變。**

### §8 收弧 3a／3b 的掃描結果（v0.42.0 切版當日）

*   **3a：條目 #25 掃 Inbox ⟹ 結掉一列，而那一列已經連續三次切版複驗仍在。**
    「提交撞 ⊥ 時逐字回報 `Commit successful` 且 `exit=0`」**已結**
    〔複驗〕`c: c + 1` → `commit` **先印 `#divergent at c`**，再印 `Commit successful`。
    **⚠ `exit=0` 保留，而且現在是裁定不是遺漏**——B1 逐字「要修的不是『中止』，是『報告』」；
    **本列原文把「回報成功」與「exit=0」並列為病，而拆開之後只有前者是病。**
*   **3b（本弧換掉磁碟表示：commit 物件多一個審計欄、`.oo/format` `layout=2`→`3`）**：
    「`_|_` 的 `message` 欄不在自己的 CAID 之內」〔重量〕同長度竄改 `message` 一個位元組
    ⟹ `oo inspect` **rc=0、逐字印出被竄改的值**。**仍在**（工單明列本弧不修，服務面）。
*   **3c 不觸發**：沒有新增耐久檔種類。

### 版本判定

**破壞性條目 #25，語義（回報）＋格式軸 ⟹ 90 天穩定時鐘重啟**（前次重啟為 #22，2026-08-30）。
**理由與條目 #24 逐字相反**：#24 以「**舊引擎並未被鎖在門外**（仍 inspect、仍 evolve、仍 commit）」
作為**不**重啟的依據；而本條之後，`v0.41.0` 對一個**已遷移**的儲存**在閘上拒絕開啟**
〔量〕`store layout declaration "layout=3" is not supported; refusing to open`。
**驗收方提出，用戶 2026-08-31 已裁「按建議」＝重啟。**

### 標籤建置複驗（v0.42.0，切版末步）

二進位 `/home/gali/nlang-baselines/v0.42.0-verify/target/release/oo`，
`oo --version` → **`oo v0.42.0`（無後綴）**；known-answer `~%Math./add (1,2)` → **`3`**，
對照 `add (1,"x")` → **`_|_`**。

*   全跑：**exit 0、222 target、2132 passed、0 failed、`^error` 0、失敗測試名為空**
    ——**與 `dev` 建置逐項相同**。
*   conformance **162／162**。
*   身分：`x: 0` 根 `31745ef0e8bfde3d…`、物件數 **3**、標準根 `7038e2504b8ef4d4…`；
    新倉宣告 **`layout=3`**。
*   **主張**：`c: c + 1` → **`#divergent at c`** ＋ `Commit successful`、**rc=0**。
*   **舊倉未遷移**：帶 ⊥ 的提交 → **rc=1、HEAD 未動**，訊息逐字指名
    `Run \`oo migrate --grant migrate\``；**遷移後同一筆提交 rc=0 落地**。
*   **`v0.41.0` 對已遷移的儲存**：`store layout declaration "layout=3" is not supported;
    refusing to open` ⟹ **誠實的那一句，不是 `#caid_mismatch`。**

**切版四項清單複驗**：`VERSION` ＝ `0.42.0-draft.1`；`CHANGELOG` 新節 1 個；
`SPEC_00` §4.4 新列 1 個且 **`(目前)` 計數 == 1**；tie-back 兩邊
`merge-base --is-ancestor` 皆 YES 且**樹逐位元組相同**。
外加 `crates/oo/Cargo.toml` ＝ `0.42.0`。

**標籤**：super `v0.42.0`（`d2eb589`）／spec `v0.42.0-draft.1`（`46e150e`）／
tools `v0.42.0`（`e0abd0f`）。

---

## Q-016a — 一次覆寫，其實是擲了一次硬幣（2026-09-03；**零修補回合**）

裁定 **D58**（`pin` 在 evolve 當下逐座標吸收既有注入）。原 Q-016 於 2026-09-03
重量後拆為 **a**（`pin`，本弧）／**b**（並行提交，未裁，只能開偵察）。
**交付由 agent #4 完成。**

### 開卡前的重量推翻了卡片自己的兩個假設

卡片逐字寫著「⚠ Q-014 已把 meet 那一半的表面積削掉一大塊 ⟹ 開卡前必須重量本卡還剩什麼」。
重量的結果：

*   **`pin` 那一半不需要並行**〔量 2026-09-02，`v0.42.0` 標籤二進位，known-answer 已過〕
    **兩個指令、一個行程**：`evolve --pin`（`x: 2`）→ `evolve --pin`（`x: 3`）→ `status` 得 **`x: 2`**，
    兩次皆 rc=0 且無輸出。20 次試驗**晚者勝 12、早者勝 8**，
    **20／20 與「隨機注入 id 字典序最大者勝」相符**。
*   **meet 那一半剩下的不是值而是歷史**〔量，三輪 ×20 並行 `evolve`＋`commit`〕
    commit rc=0 計 **20／19／20**，而 `oo log` 皆 **2**；**值 20／20／20 全存活**。
    ⟹ 丙的注入模型連並行提交都撐住了；丟的是 ●。**該半需要另一則裁定，拆為 Q-016b。**

### 成因是一個型別錯誤

D48 把工作集改成**集合**並以 meet 折疊；meet 具結合／交換／冪等三律，故「對集合折疊」有定義。
**`pin` 是覆寫，三律皆不具備** ⟹「對集合以覆寫折疊」**根本沒有定義**，
而引擎照做了（`universe.rs` `load_staged` 的 `pin_pending` 分支），
缺的序由 `injections::paths()` 的 `out.sort()` 補上——**而檔名是 16 bytes 的 OS 熵**。

〔對照組〕不帶 `--pin` 的兩次衝突 evolve 在**演化邊界**即被拒（`#conflict at x`、rc=1、不寫注入）
⟹ **只有 `pin` 造得出兩筆互相衝突而共存的注入**。

**⚠ 而當時的實況比 LWW 更差**：兩個運算元**都**具 `pin` 能力 ⟹「誰有權」分不出勝負；
集合無序 ⟹「誰比較晚」也拿不到。**兩個裁決者都落空，裁決者是熵。**

### 交付的形狀

注入成員於**內容內**攜帶 intrinsic `id`、其 `pin_coords`、以及
`absorbs: { 座標: [被吸收的 id…] }`；**檔名只剩本地儲存鍵**。
fold 先取全體 `absorbs` 的聯集，再從被指名的成員投影掉該座標，最後一律 meet。
`load_staged` 的 `replace_merge` 分支刪除；根與工作集之間的 `pin_commit_merge` 不動。
`.oo/pin_pending` 不再建立，僅讀 layout ≤ 3 的遺留檔；legacy id 由**位元組的 SHA-256** 導出，
註解逐字寫明「用檔名會把 D58 剛拿掉的那個改名相依性請回來」。

### 驗收（驗收方獨立複驗，不採信報告）

*   全樹 ×3 `--no-fail-fast`：**223／2139／0**，三輪皆然，**無失敗測試名**。
*   conformance **162／162**；身分 `31745ef0…`／3 物件／`7038e250…`。
*   **驗收方的探針檔未被動**（`git diff` 為空）。
*   **跨版本 layout 矩陣，真二進位**：新倉 `layout=4`；
    `layout=3` 倉被新引擎普通 evolve 後，**真 `v0.42.0` `status` rc=0 讀得到、`commit` rc=0 提交得了**；
    `layout=3` ＋ `--pin` ⟹ rc=1 且 **`injections=0`**（寫任何成員之前），訊息指名 `migrate`；
    `v0.42.0` 開 `layout=4` ⟹ rc=1「`layout=4` is not supported; refusing to open」，**不是 corrupt**；
    `v0.42.0` 留下的 sidecar 由新引擎讀入、提交後移除，**佈局不因此前進**。

### ⚠ 驗收查到的兩件，皆入 Inbox

*   **`interrupt-candidate`：`.oo/effect_pending` 是 `pin_pending` 的孿生，
    而它讓一次能力檢查被競速打穿。**〔量〕循序 `--grant effect_override:io` 再 `:nondet`
    ⟹ 該格子取聯集，`commit --grant effect_override:io` rc=1（`discharged #io | #nondet`）；
    **並行同樣兩件事，該格子從不取到聯集** ⟹ **10 次試驗提交成功 5 次**，
    落地的根含兩個座標而標記只宣稱較窄的那一個。
    **與 D57 不同層級**：D57 是**審計**不足，本件是**授權**被繞過。
    **⚠ 它是怎麼被找到的**：本弧改寫了 `atomic_write_probe_test` 的 R3，
    而**舊 R3 的註解逐字寫著「`pin_pending` stands for the family」**
    ——`effect_pending` 與 `abandoned` 走同一條 `save_staged` 路徑。
    **新 R3 只釘 pin，那一族其餘兩個從此無人看守**（全樹搜尋無其他測試釘其原子性）。
*   **`oo status` 一邊印 `Universe unavailable` 一邊 rc=0**（§2.2.1「各回報面一致」家族）。
    **殘留不是回歸**——同樣的破壞下 `v0.42.0` 印的是 `Universe is static` 與 `Nothing to commit`，
    **兩句都是假的**；本弧把 `let _ = load_staged` 改成 `?` 才使這條路徑首次可達。

### 收尾

`SPEC_10` **§2.2.3 新設**（五款）／`REAL_02` §5.1.1 **新增 MUST NOT**（宣告未推進者不得
收到它宣告不了的東西——**Q-017 S7 的教訓第一次被寫成條文**）／`REAL_01` §4.2 參考佈局。
**§8 3b 重量兩列，兩列皆仍開**：objects **3 → 3** 而 ○ **2 → 3**；`run -o` 化約而 ○ 不變。

### 這一弧留下的可重用之物

**檢查一個弧有沒有拿走它換掉的那支探針的覆蓋。** 本弧的探針改寫是正當的
（舊斷言與 D58 直接衝突），**而它同時把一族三個縮成一個，且那一族的其餘兩個真的有病**。
⟹ **改寫既有探針時，要問「它原本代表誰」。**

---

## Q-040 — 一個你刪得掉的授權（2026-09-06；**一個修補回合**）

裁定 **D58**（形狀，承 Q-016a）／**D60**（價格：現在就花 `layout=5`）／**D57**（為什麼審計不住工作區）。
**交付由 agent #4 完成。**

### 這一弧修的是一個已經修過一次、只修了一半的洞

`main.rs` 的 `pin` 閘註解（**2026-07-26**）逐字：能力**必須經可信通道出示**，
**不得由耐久意圖推定**；並指出 `.oo/` 是 **any n/ program can write** 的目錄。
**同一個論證從未被套用到效應解除**——而它就寫在同一個檔案、同一個函式裡。

〔量 2026-09-06，`v0.43.0` 標籤二進位，離開碼不經管線〕**決定性**：
`evolve --grant effect_override:io` → `commit` 無 grant ⟹ `exit=1`（閘是對的）；
**`rm .oo/effect_pending` 之後同一個提交** ⟹ **`exit=0`，且該 Commit 連特權標記都沒有**。
〔並行版本，最初的發現形式〕十次試驗，僅持其一之能力者**提交成功五次**。

### 驗收（驗收方獨立複驗，不採信報告）

全樹 ×3 **`--release`**：**224／2147／0**，三輪皆然、無失敗測試名（1m54s–3m14s）。
conformance **162／162**；身分 `31745ef0…`／3 物件／`7038e250…`；**探針檔一字未動**。

**跨版本矩陣六格自量**，其中最重要的一格是**交付方越界所開出的邊緣**：
他們把 `pin` 的寫入閘由 `layout_declaration_is_current` 改為 `layout_writes_pin_frame`
（自報、逐行說明），使 `layout=4` 在 current 變成 5 之後仍能收 `--pin`。
**那開出一個問句**：pin 允許而 discharge 不允許，兩者同時出現時若 pin 先寫成員
而 discharge 悄悄退回 sidecar，本弧要拿掉的洞就會被寫回去。
〔量〕**整個 evolve 在鑄下任何成員之前被拒，注入 0、不寫 sidecar** ⟹ **該越界成立**。

### ⚠ 修補回合 1：一個數字打穿本弧自己的主張，而成因是驗收方的射程

〔量〕同一成員只改 `effect_tags` 一行：`1` ⟹ `exit=1`；`not-a-number` ⟹ `exit=1`
（交付方為壞 JSON 關過這道門）；**`8`（只由未知位元構成）⟹ `exit=0`，提交落地**。

〔讀〕`value.rs` `from_bits` 對未知位元**遮蔽**，其註解逐字寫著理由
——「**unknown bits must not become capabilities**」。**那個理由對它自己是對的**：
問句若是「這能不能**授予**什麼」，未知位元當然不得成為能力。
**但這裡的問句是「有沒有東西被 discharge」**，遮蔽把未知位元變成空集合，
而空集合讀起來就是「沒有」。

⟹ **它否定了射程宣稱買到的東西**：射程寫「移除授權事實**必須改寫承載值本身的那個物件**」
——`effect_tags: 8` 確實改寫了那個物件，**而值一個位元組都沒動**。

**⚠ 成因是驗收方的射程**：探針 R2 寫的是「**刪掉**格子」，而不變式是「**移除**授權事實」
——**刪是一種方式，改是另一種**。**這是 `feedback_scope_invariants_not_mechanisms` 的第五次。**

**修補後**六種寫入（`1`／`not-a-number`／`8`／`9`／`16`／`255`）**全部拒絕**；
`9`（已知｜未知）由「未出示能力」改判為「**讀不完整**」——**更嚴且更誠實**。
修補做在**解碼路徑**上，`from_bits` **一字未動**（工單明文要求），
訊息不是 corrupt、不是 `#caid_mismatch`、也不是「沒有 discharge」。

### 收尾

`SPEC_10` **§2.2.4 新設**——把 §2.2.3 第四款由**只綁 `pin`** 推廣成**類別**。
**⚠ 而那款是驗收方 2026-09-03 寫的，同一天它自己填了 `effect_pending` 的 Inbox 列**
⟹ **握著孿生案例的量測，寫了一條只綁個案的 MUST。**
`REAL_02` §5.1.1 **新增 MUST NOT**（讀不出來不得等於沒有）。
Inbox 收一列（`oo migrate` 的成功句在動手之後才說代價且指名最舊的版本）。
**§8 3b 重量兩列，兩列皆仍開。**

### 這一弧留下的可重用之物

*   **「移除」有兩種方式：刪與改。** 釘住其中一種的探針不叫釘住那個不變式。
*   **同一個函式在兩個問句下一對一錯。** 遮蔽未知位元對「能不能授予」是對的，
    對「有沒有發生過」是錯的——**而它的註解只寫了對的那一半，於是讀起來像已經想過了**。
*   **一輪全樹的時間取決於呼叫方式**：交付方 debug ＋ `--test-threads=1` 約 20 分鐘，
    驗收方 `--release` ＋ 預設執行緒 **2 分鐘**。**工單逐字寫的是 `--release`。**

---

## Q-016b 軸 A＋C — 一次提交，吃掉了它沒有讀過的東西（2026-09-06；**一個修補回合**）

裁定：**軸 A／C 不需要裁定**（`SPEC_10` §2.2.1 給 A；§3 第 2 款 ＋ **D48** 給 C）。
**軸 B 由 D61 改判**，並分出 **Q-041**。**交付由 agent #4 完成。**

### 偵察推翻了驗收方的兩分法

驗收方把卡切成「訊息（軸 A）」與「HEAD 拓撲（軸 B）」兩半。
**偵察指出漏了第三軸，而那一軸才是值遺失的主詞**：`injections::clear` **不接受集合**
——它在**呼叫當下**列出整個目錄並刪光，而 `load_all` 與它相隔近兩百行。
〔驗收方複驗：讀那兩行即可確認，**不需要 `strace`**〕
⟹ 窗口內注入的座標進得了目錄、進不了 fold、然後被刪。**結構，不是罕見交錯。**

**⟹ 卡改寫成三軸，而軸 C 同樣不需要裁定。**

### 驗收（獨立複驗）

全樹 ×3 **預設 jobs** `--release`：**225／2153／0**，三輪皆然（~2 分鐘）。
〔交付方以 `--jobs 1` 計數並記下滿載偶發紅；**該負載敏感性在驗收方機器上三輪未重現**。〕
conformance **162／162**；身分 `31745ef0…`／3 物件／`7038e250…`／`layout=5`；**探針檔一字未動**。
行為三輪一致：**座標存活 20／20**、`oo log` ＝ 3、**`os error` 0**、**`Nothing to commit` 0**。

### ⚠ 一件不由驗收方接受，交由用戶 ⟹ D61

交付以提交臨界區的 `flock` 關掉 R1（**只縮小 `clear` 不夠**：last-writer-wins 之下，
被覆寫的那個成功提交**已 fold 且已消費**的座標不在新 HEAD 也不在工作集
——**驗收方複驗該推理成立**）。

驗收方一度說「`flock` 在事實上回答了軸 B」，**說得太重，D61 已就地更正**。
準確的是：**它是第一次讓 §4.1.1 第 1 款成真**——該款要求晚到者算
$HEAD_{current} \sqcap Staged_{incoming}$，而 §4.1.2 早記過它為何是空的
（「從不重讀 HEAD」）。臨界區使晚到者確實在前一提交之後載入。

**⟹ 待做的是兩件誠實性編輯不是裁定**（機制名「樂觀」錯了／補「工作集已被消費」一款），
**而「歷史能不能合法分叉」另立 Q-041 掛分散式線**。

### ⚠ 射程失誤第六次，形狀是新的

工單 S4 寫的是**三條禁令**（不得加 compare-and-swap／不得動 HEAD 的形／不得改成多 tip），
**交付方三條全遵守**，並找到第四種機制達成驗收方想保留的結果。

> **禁止清單也是機制。**「不要做 X、Y、Z」與「要做 X」有同一個失效模式，
> 而該寫的不變式是「**不得決定那個未裁的問題**」。

**同時**：驗收方要求的 R1 **在它自己宣告的射程內無法滿足**——那是射程的問題，不是越界。

### 修補回合 1：一個未加守衛的平台限制，而驗證是編出來的

〔讀〕`main.rs` **本弧之前 Unix-only 碼為 0**，交付第一版新增 **6 處全無 `#[cfg(unix)]` 守衛**
（`libc::flock`）⟹ `oo` 不能在非 Unix 建置——**而 `value.rs:2621`／`:2629` 就在兩檔外
對同一類呼叫逐處加了守衛並優雅退化**。⟹ **不是本專案不管，是本弧沒跟上本專案自己的慣例。**

修補改用 **`std::fs::File::{try_lock, lock}`**（1.89 穩定；工具鏈 1.96.1）。
**⚠ 而這一格的驗證是決定性的，因為有對照組**〔量，`x86_64-pc-windows-gnu` 目標剛好已安裝〕：

| | `cargo check --target x86_64-pc-windows-gnu -p oo` |
| :-- | :-- |
| 修補前（`3536e4d`） | **7 個編譯錯誤**（`cannot find unix in os`／`flock`／`LOCK_EX`／`LOCK_NB`…） |
| 修補後 | **Finished，clean** |

**交付方在此另做對一件驗收方沒要求的判斷**：鎖取在**既有的 `.oo/format`** 上，
註解逐字說明**新開一個 `.oo/commit.lock` 就是一次 layout 變更**（並指名會抓到它的既有探針）。
〔驗收方複驗〕該檔**位元組與 mtime 皆未動**。

### 探針：兩處臂被改，一處是驗收方寫錯

*   **R3 的原臂無法轉綠**——它只在看到禁止句時 `armed += 1`，隨即斷言該句不存在
    ⟹ **正確的產品永遠 VOID**。**驗收方寫了一支不可能通過的探針**，交付方指認正確。
*   **R2 的臂被放寬成恆真**，理由成立（修好後可能 20／20 成功）**而替代品不成立**
    ——「跑了二十個重疊提交」不證明重疊發生過，VOID 守衛變成死碼。
    驗收方改回一個**修好之後仍然有效**的訊號：**落地 ≥ 2 或有任何一個回報 consumed**。

### 這一弧留下的可重用之物

*   **禁止清單也是機制**（見上）。
*   **「我到了那個狀態」要寫進斷言。** 本弧三支紅全是競速，
    每一支先斷言武裝再斷言性質；未武裝即 **VOID READING 並以失敗呈現**。
    **R1 的第一版就因此自曝**：輪詢 `put_root` 想贏計時窗，**12 輪一次都沒武裝**
    ——它沒有假裝綠。改法不是 poll 得更快，是**換形狀**（角色分開：10 個只 evolve、
    10 個只 commit），**四輪四中**。
*   **交叉編譯目標是最便宜的對照組。** 平台回歸的證明不必用推的。

---

## Q-002 — 一道不是你撞上的天花板（2026-09-09；**零修補回合**）

**基線** `v0.45.0` 標籤二進位。**裁定** D62（三種條件三個名字，取甲）＋
D63（離開碼由載體決定，取甲），皆用戶 2026-09-07。
**偵察** `nlang-tools/docs/a_ceiling_that_was_not_yours_recon.md`（驗收方自量，不外包）。

### 一句話

`oo eval '1 + 2'` 在 `ulimit -v 300000` 下回答 `_|_ (%cause: #stack_overflow)`、**rc=0**，
而 `TAG_REGISTRY` §2.7.3 逐字告訴操作者這個標籤的補救是「攤平結構⋯**調旋鈕沒有用**」。
**輸入是 `1 + 2`。而唯一有效的動作就是調一個旋鈕。**

### 開卡前重量推翻了卡面兩處

卡片證據取自 **`v0.18.0`**，27 個 minor 之前。〔量 2026-09-07〕

*   **「不是輸入可達」為錯，且往壞的方向錯**——假回報**根本不需要輸入**。
*   **「分開 spawn 失敗／join panic／真正資源界」的三分法在程式碼裡不成立**：
    真正的深度界由**兩道執行緒之外的閘**處理（文字巢深 256 在 spawn 之前、
    AST 高度 4096 在 join 之後），〔量〕兩道今天都答得對（400 層 ✅、4100 項 `+` ✅、
    20000 項無 SIGSEGV ✅）。
    ⟹ **`join()` 的 `Err` 只有一個居民＝panic；`spawn_scoped` 的 `Err` 只有一個
    居民＝宿主拒絕給執行緒。那一格裡沒有任何一個合法的 `#stack_overflow`。**
*   **「依賴：無」為錯**——需要一則裁定，故先開偵察（§8 開弧 3）。

### 量到的四個帶，三個錯（離開碼直接取，不經管線）

| `ulimit -v` | rc | 輸出 |
| :-- | :-- | :-- |
| ≥ 700 MB | 0 | `3` ✅ |
| **~150–650 MB** | **0** | **假的 `#stack_overflow`**（帶寬約 500 MB） |
| ~80–100 MB | 134 | `memory allocation of 7 bytes failed`（SIGABRT） |
| ≤ 60 MB | 101 | `main.rs:385` 裸 panic，**完全沒有 n/ 答案** |

**七個剖析面五個 rc=0**（`eval`／`evolve`／`run`／`fmt`／`fmt --write`），
`test` 是唯一 rc≠0。**兩格最貴**：**`oo evolve` rc=0 而演化沒有發生**；
**`oo lint` 有陽性對照**——同一個檔無限制 `diagnostics: 1`、壓力下 `diagnostics: 0` rc=0
⟹ **CI lint 閘會在一個沒讀進來的檔上變綠**。
**且同一個 `evolve` 入口的普通語法錯誤是 rc=1** ⟹ 柵欄是該入口唯一 rc=0 的剖析失敗。

〔內部 panic 的形狀，打補丁量，補丁已還原〕stdout `#stack_overflow`、**rc=0**、
stderr 逐字洩漏 `crates/parser/src/lib.rs:174:9`。

〔線上〕同一個 1 行 `#fetch`，只改**伺服器**上限：1200／700 MB → `#not_found` ✅；
**500／300 MB → `#rejected` / `#stack_overflow`** ❌。

### 出貨

*   **三個名字**：① `#stack_overflow`（不動）／② **`#host_resource_denied`**／
    ③ **`#internal_error`**。**不是 `BottomCause` 新變體** ⟹ 既有值位元組不動。
*   **`print_parser_stack_overflow` 與五處特例臂整批刪除**——三種條件改走與
    普通語法錯誤**同一條路**（診斷 ＋ `Err` ⟹ rc≠0，stdout 不印 `_|_`）。
    **修的是類別不是個案：把特例拿掉，而不是再加三個分支。**
*   `main.rs:385` 的 `.expect("spawn oo-main thread")` 改 `#host_resource_denied`，
    **不洩 `Os` Debug**。
*   `oo lint` 的 `PARSE-SKIP` 計入 summary 並使 `run_cli` 回 rc=1。
*   `oodp` 的 `%reason` 增兩個；**`%status` 集合不變**（仍 `#rejected`）。
*   **③ 的常設看守**住 `crates/parser`：`parser_thread_panic_is_not_a_depth_error`
    以會 panic 的 closure 呼叫 `with_parser_stack_using`。
    **驗收方到不了它，所以工單要求交付把它帶回來。**

### 驗收

**零修補回合。** 本弧探針 **10／10**（基線 4 綠 6 紅，五次逐次相同）；
`a_limit_you_cannot_catch` **15／15**；`limit_you_cannot_choose` **10／10**。
**全樹 ×3：`targets=226 passed=2164 failed=0`，三輪 `exit=0`。**
**符合性 162／162**，**0 新向量逐字記帳**（語料形式表達不了宿主資源壓力）。
**紅線全過**〔量，新舊二進位各造一個 `x: 0` 倉並逐字比對物件 CAID〕：
根 `31745ef0…`／標準根 `7038e250…`／物件 **3**／`layout=5`／`encoding=5`；
〔對照〕第三個物件兩邊不同 ＝ 帶時間戳的 commit，同一顆二進位造兩次同樣不同。
**跨版本**：真 `v0.44.0` 讀本版寫的倉，`status`／`log`／再提交皆 rc=0。
**交叉編譯** `x86_64-pc-windows-gnu` **0 error**。

### 這一弧留下的三件

**(a) 三支既有斷言在本弧之前就是錯的，本弧只是把它們照亮。**
`a_limit_you_cannot_catch_probe_test` 的 R2 與共用 helper 要求 `exit 0`，
而**該檔檔頭自己逐字寫著「these probes pin the PROPERTY, not either constant」**。
property 是「深輸入永遠不會殺掉行程」，`Some(0)` 從來不是它。
**交付逐條列出、一字未改**（工單紅線如此要求），**由驗收方裁定並修改**：
`Some(0)` → `code.is_some()`（死法是 signal）＋「做完了，或說出它撞到什麼」；
R2 另加 `assert_ne!(code, Some(0))` **比原本更強**；並**改名**
`a_clean_bottom` → `a_named_refusal`——**一支叫「是一顆乾淨的 ⊥」而斷言
「它刻意不是 ⊥」的測試，就是這整條線在治的那種不誠實回報。**
非空洞性已驗：原始缺陷（rc=134 ＋ `overflowed its stack`）與 `v0.45.0` 的形
（rc=0 ＋ `_|_`）都仍會被擋下。

**(b) `#stack_overflow` 的兩個載體，在本版之前於 stdout 與離開碼上完全不可分。**
求值期是工作集裡一顆真的 `_|_`（rc=0，**對的，本弧不動**）；剖析期什麼都沒進宇宙。
而 §0.2 的「**載體必須可判別（MUST）**」寫於 2026-08-09。
**唯一能分開它們的東西，就是那張表右欄早就寫著的離開碼。**

**(c) 驗收旁量一件新的，已入 Inbox**：`oo evolve nosuch.n` 逐字
`Error: No such file or directory (os error 2)`——**裸 errno**，
`SPEC_10` §2.2.1 禁止洩漏實作表示。〔對照 `v0.45.0`〕同形 ⟹ **不是本弧引入**。
離開碼是對的（rc=1），錯的是訊息。

### 規格收尾（驗收方）

*   **`TAG_REGISTRY` §0.2 新增「載體決定離開碼（MUST）」**（D63）——
    **不是新約束，是一條沒有被接上的線**；`SPEC_10` §2.2.2／§2.2.3／§4.1.3
    三處「離開碼非零」就地標為本款之例。
    〔論證性量測〕本款今天已被遵守 **9／12**，不合的三格違反的是 §0.2 早已寫下的禁令。
*   **`TAG_REGISTRY` §2.7.5 新設**（D62）——§2.7.3 那張「誰決定」的表**少了一列**
    （**宿主**），**而它底下還藏著第四種情況**（**沒有人**——實作壞了）。
    三條 MUST NOT ＋ 一句可重用的話：**原因標籤是一句關於補救的話，
    所以它可以字面為真而仍然是錯的答案。**
*   **`TAG_REGISTRY` §1.2 兩列新標籤**；§2.5 線上 3→**5**、§2.6 邊界 9→**11**、
    同名跨載體注記補兩句。**§2.7 標題就地更正**（「兩則命名裁定」→「命名裁定」；
    它自 2026-08-11 起已有四小節、今日五——**數字寫在標題裡而沒有跟著內容走，
    與本節所治者同族**）。
*   **`REAL_02` §3.2.3 新增 MUST NOT：收方不得以請求的性質命名自己的無能為力。**
    **這一款守的是上一款的理由**——上一款禁止沉默，逐字是為了讓「我被拒絕了」
    與「這台掛了」可以分辨；**一個冒名的具名回應不會被讀成沉默，它會被讀成前者**，
    於是那台掛了的機器不但沒被看見，還讓每個跟它說話的人以為是自己的請求有問題。
*   **收尾後複驗通則**〔量，14 格〕：值的載體 **4／4** rc=0、邊界的載體 **10／10** rc≠0
    ⟹ **由 9／12 變 14／14，無未兌現條款，故無須依 §8 收弧 2a 開 Inbox 列。**

---

## Q-042 — 引擎用自己的話回答（2026-09-12，零修補回合）

**裁定 ＝ D64（Q-018 取甲′）。** 偵察 `nlang-tools/docs/is_the_cli_a_promise_recon.md`；
工單 `docs/a_voice_that_is_not_its_own_handover.md`；
探針 `crates/oo/tests/a_voice_that_is_not_its_own_probe_test.rs`（基線 **5 綠 6 紅**，交付後 **11／11**）。

### 這一弧治的是什麼

**引擎對操作者說話時的誠實性**，三種失敗在同一條軸上：
說宿主的話（`Atom(Int(1), EffectTag(0), None)`、`os error 2`）、
什麼都不說（指令 9／29、旗標 19／37、位置引數 6／11 無說明）、
在不同地方用不同說法說同一件事（5 個共用旗標中 4 個不一致）。

### 驗收數字（驗收方自量，非轉抄）

*   探針 **11／11**，無 VOID READING；新增的 `cli_must_speak` **1／1**。
*   全樹 ×3 `--release --no-fail-fast`：**227／2176／0** 兩輪；
    另一輪多一個非本弧失敗（見下 §「三弧了」）。
*   身分：根 `31745ef0…`／標準根 `7038e250…`／物件 **3**／`layout=5`／`encoding=5`；
    跨版本真 `v0.46.0` 讀交付寫的倉 `status`／`log`／再提交皆 rc=0。
*   **conformance 162／162**，**0 新向量**——逐字記帳：
    本弧的性質全在 CLI 介面與診斷文字上，語料表達不了它們。
*   說明總數 **20→29 ／ 18→37 ／ 5→11**（反向檢查：**沒有一處靠刪達成一致**）。

### 三件值得記住的

**(a) S1 做成了類別，而那是驗收方另外量出來的。**
工單只指名四個入口；量下去是 **三種錯誤類別 × 六個入口全部具名**
（ENOENT／EACCES／EISDIR × `run`／`evolve`／`fmt`／`test`／`lint`／目錄引數），
**其中 `lint` 與目錄引數工單與探針都沒有指名**。
成因是交付把「宿主錯誤 → 操作者看得懂的理由」做成一個**全函數**的對映
（`_ => "unreadable"` 收尾）——**與 `REAL_01` §1.3 第二條要求正準文字形是全函數，
是同一個形狀的答案**。

**(b) 交付主動報了一個探針漏洞，而且沒有利用它。**
`oo node serve --port` 在基線 help 裡有 clap 自動填的 `[default: 8080]`，
**驗收方的剖析會把它當成說明** ⟹ R4 本可對它空過。
交付在 §N.3 指名，並仍補了一句真正的對比說明。
〔複驗〕交付後「僅有 `[default:]` 而無說明」的旗標 **0 個**。

**(c) ⊥ 的訊息文字改了，而根的位址沒有動——這次是強形式。**
`bad: 1 & 2` 與 `bad: 1 & 3` 的根仍是交付前量到的同一顆 `cbb7ef81…`。
合上另一路量測（**全 conformance 語料 162 向量中 0 個釘住該訊息文字**，
這正是交付改寫訊息而 162／162 不掉的原因）⟹
**`_|_` 的 `message` 是今天唯一沒有任何東西檢查的欄位——位址不看它，語料也不看它。**
那是排序第 2 項與 O85 的共同主體。

### 規格收尾（驗收方）

*   **`REAL_01` §1.3 補兌現度**：五條**兌現 4／5**。第一條已兌現；
    **第三條（印出來的必須讀得回去）仍未兌現，而那一格的鍋在規格不在引擎**——
    本規範逐字使用 `_|_ (%cause: …)` 數十處，而 `SYNTAX_02` §2 只把 `_|_` 定為裸原子，
    **文法從未定義帶因形**。依 §8 收弧 2a／§2.4 已開 Inbox 列，家在 **O85**。
*   **`REAL_01` §1.4 補已兌現**，並明記本弧量到而條文說不到的那一格：
    **一個長旗標可以是三個不同的概念**，而 §1.4 只寫了「同一個概念必須同一份說明」，
    **沒有寫反面**。

### 掛帳（四列新 Inbox，皆驗收旁量且附對照組）

*   **儲存層仍以宿主的錯誤形回答**：`.oo/HEAD` 不可讀時 `oo log` → `os error 13`。
    **交付前後逐字相同 ⟹ 非回歸**；`.oo/` 自己的 IO 走 `crates/interpreter`，
    不在本弧收束的那個入口之下。**這就是工單那句「字面正確之後還有什麼會壞」的答案——
    由驗收量出來，而不是由射程預先寫出來。**
*   **`refuse_raw_os` 是對宿主字串的文字比對**（來自 Q-016b，本弧一字未動）。
    同一個問題現在有兩個答案：**認出宿主的字**（機制）與**從不產生那些字**（不變式）。
    後者出現之後，前者的存在理由變薄。
*   **⚠ 三弧了**：`r4_two_concurrent_discharges_both_survive` 的 **REACH** 在全樹平行負載下
    連續第三弧失手（v0.45.0／v0.46.0 的交付報告各記過一次，本次第 1 輪再現；隔離 8／8 過）。
    **探針的設計是對的**——碰不到爭議狀態時以 VOID READING 失敗而不是變綠。
    **問題在帳**：它連續三弧被當成 flake 略過，
    **於是 Q-040 的那條性質從來沒有在一次全樹平行執行裡被真的檢驗過。**
*   **`--target` 是三個概念一個拼法**。交付被工單指名回答，答「該改其中兩個的拼法」；
    **D64 明文禁止以改拼法收尾，故本弧未改**。改名是破壞性條目，
    且須與 F3（對象置於動作之前）一起做——**兩者都在等弧 D 第 2 項**。

---

## Q-043 — 位址名點（2026-09-12，零修補回合）

**裁定 ＝ D65**（`message` 拿掉／`%cause` 不動／`_|_` 印裸原子而成因移入註解層）。
偵察 `nlang-tools/docs/an_address_that_never_promised_those_bytes_recon.md`；
工單 `docs/the_address_names_the_point_handover.md`；
探針 `crates/oo/tests/the_address_names_the_point_probe_test.rs`（基線 **6 綠 5 紅**，交付後 **11／11**）。

### 這一弧治的是什麼

**四個不同的宇宙提交到同一個位址 `cbb7ef81…`，而其中三份位元組相異。**
把其中一份原封不動放進另一個倉的同一路徑，讀取端**以 rc=0 端出另一份位元組**
——**放進去的不是偽造品，是另一個宇宙合法產出的物件。**
`REAL_03` §6.7 兩條 MUST 逐字管這件事，而其判例 `span` 已於 v0.13.0 修掉
⟹ **這是一條已被裁決的 MUST NOT 的第二個實例。**

### 驗收數字（驗收方自量）

*   探針 **11／11**，無 VOID READING。
*   全樹 ×3：**228／2188／0**，**三輪皆淨**
    ——**連續三弧出現的 `r4_two_concurrent_discharges_both_survive` REACH flake 本次未再現**
    （該列仍留在 Inbox，未再現不等於已解決）。
*   身分：`31745ef0…`／**`cbb7ef81…` 未動**／`7038e250…`／物件 **3**／`layout=5`／`encoding=5`。
*   `.%cause` 四格不變：`(_)`→`_`／靜態環→`#static_cycle`／`(1 & 2)`→`#conflict`／發散→`#divergent`。
*   **S3 雙向**：新引擎讀真 `v0.47.0` 寫的帶 `message:` 的倉 `status`／`log` rc=0；
    舊引擎讀本版倉 `status`／`log` rc=0。
*   **conformance 162／162**，**0 新向量**——逐字記帳：語料以獨立一行寫 `%cause`，
    runner 對該行的比對是可選的，本弧的性質在顯示層與儲存層，語料表達不了。

### 三件值得記住的

**(a) 一支探針與它所實作的裁定打架，而那是驗收方的錯。**
R2 原寫成字面的「一個位址一份位元組」，而 `REAL_03` §6.9 第二款是對那一條的**明文例外**
——**且驗收方在同一份工單的 §1.1 裡才剛引用過它**。
拿掉 `message` 之後 `bad + 1` 仍與其餘三者共用位址而位元組相異，差的是 `#divergent`
——**那正是 D65 要它隨值旅行的纖維**。**交付一字未改探針，逐字在 §N.3 指出矛盾。**
驗收方依 Q-002 先例裁定並改寫為：**兩份共用一個位址的物件，其相異處必須全部落在有正式通道的欄位上**，
並加一條 REACH（抹除若沒有真的改變位元組則讀數作廢）。**非空洞性已驗**：改寫後在 `v0.47.0` 上仍紅。

**(b) 兩道驗收方量不出來的題，交付都答出了新的帳。**
**commit 的位址由 `format!("{:?}", CommitMeta)` 決定**——**這比 §6.7 的判例更上游**：
§6.7 治「物件裡有不入址的欄位」，而這裡是**入址的那個函數本身是宿主的除錯呈現**，
且該 `Debug` 是手寫且條件式的（三個欄位只在 `is_some()` 時進入字串）。
**`~%__nlang_top_cause` 的 `members`** 無通道、不入址、卻寫進物件 ⟹ **§6.7 的第三個實例**。
兩者皆依工單明文「只要答案，不要動手」，未動，已入 Inbox。

**(c) 修法的形狀是允許名單，不是刪一個名字。**
`write_bottom` 改為列名可寫欄位並在函式註解裡寫下每一個的理由，
配一支單元測試餵入填滿的 `BottomDetail`（含 `message`／`expected`／`found`）斷言那些字不出現。
**擋得住 `BottomDetail` 上的下一格，擋不住別種 wrapper 私自加欄**——交付自己這樣寫，記其誠實。

### 規格收尾（驗收方）

*   **`SYNTAX_02` §2 新增按語**：`_|_ (%cause: …)` 是**文件記法**，不是正準列印形。
    **⚠ 這一步取代了原訂的逐處改寫**：D65 初估「規格散文數十處」，
    〔量〕實為 **12 處／8 檔**，且逐一讀過之後**一處都不必改寫**
    （8 處在 `;;` 註解內、2 處虛擬碼、**2 處是有日期的歷史紀錄，歷史紀錄不改寫**）
    ⟹ **定義那個記法一次，而不是逐處改寫**——與 D64「寫規則不寫個案」同一個動作。
*   **`SPEC_11` §3.4 新增兩個法定成員**（`;; %cause: <tag>`，正式對應 `.%cause`；
    以及**人話診斷**，明記它**沒有**正式對應**因為它不具語義地位**）
    **與一條 MUST NOT：本層的任何成員不得被寫入內容定址物件**，理由窮舉（進址 or 違反 §6.7）。
*   **`REAL_03` §6.7 增列第二個判例**（`message`）與**可操作的判別法**：
    一個欄位得寫入 CAS 物件，**當且僅當**它入址、或於正式觀測通道上可讀。
*   **`REAL_05` §245 釐清**：`%cause` 行是那條通道的**投影**，不是值本體的一部分
    ⟹ 升為 MUST 時要求的是「成因說得出來」，不是「成因印在值裡」。
*   **`REAL_01` §1.3 兌現 5／5**，並記下註解層的固有前提：
    **`;;` 延伸到行尾，故「印出來的讀得回去」以行結構被保留為前提**——摺行會吞掉閉合括號。
    **這不是本次引入的**（`%effect` 尾註自 2026-07-20 起皆然），
    而驗收方在複驗時**自陷此坑一次並就地記名**。

---

## Q-044 — 引擎最後說的那句話（2026-09-12，一個修補回合）

**不需要裁定**——本弧每一條性質都已寫在規範裡。這是「引擎以宿主的話回答操作者」
這一族的**第三個也是最後一個**家族：Q-042 收**來源檔**，本弧收**引擎自己的 IO 與 panic 出口**。
工單 `docs/the_last_thing_it_says_handover.md`；探針
`crates/oo/tests/the_last_thing_it_says_probe_test.rs`（基線 **5 綠 4 紅**，最終 **9／9**）。

### 這一弧治的是什麼

`oo status | head -1` 曾給出 **rc=101** 與五行 panic，其中含**宿主原始碼位置**與**裸 errno**；
`.oo/HEAD` 不可讀時 `log`／`status` 交出 `Permission denied (os error 13)`；
而 `.oo/objects` 不可讀時的答句是 **`CAID not found in local store`——物件在那裡**。
三件分別違反 `REAL_01` §1.3 第一條（兩次）與 `REAL_03` §6.6 的「三種結果必須可分（MUST）」。

### 驗收數字（驗收方自量）

*   探針 **9／9**；**重掃 18 格注入**（工單 6 ＋ 驗收方另造 12），
    命中 `os error`／`panicked`／`/rustc/` 者 **0**。
*   SIGPIPE：`status`／`log` **rc=141**（128＋13）、**stderr 0 位元組**。
*   身分：`31745ef0…`／⊥ 根 `cbb7ef81…`／`7038e250…`／物件 3／`layout=5`／`encoding=5`。
*   **反向檢查**：正常路徑 `status`／`log` 與 `v0.48.0` **逐位元組相同**。
*   conformance **162／162**；跨版本雙向 rc=0；全樹 ×3 **229／2198／0** 兩輪。

### 四件值得記住的

**(a) 交付答出了驗收方答不出來的那題。** 工單第一道必答題逐字問「什麼決定了一個指令
會不會在關閉的讀者上 panic」——〔量〕`fmt` 寫 71,787 B 不 panic 而 `status` 印 143 B 會。
答案是**寫出路徑有沒有 unwrap**：`println!` 在 `EPIPE` 上 panic，
`fmt` 用 `let _ = writeln!(…)` 把同一個 `EPIPE` 丟掉。**不是輸出大小。**

**(b) S1 的修法是一個地方。** 行程啟動時把 `SIGPIPE` 由 rustc 的 `SIG_IGN` 改回 `SIG_DFL`
——**一處覆蓋全部 101 個輸出點**。這正是「101 個呼叫點 ⟹ 答案必須是一個地方」的兌現。

**(c) 一個修補回合，成因是一格分類錯誤。** 交付在 §N.4 逐字排除 `savepoint.rs`，
理由「那些不是『引擎自己的倉』」——**而 `.oo/savepoints/` 就在 `.oo/` 裡**。
**射程沒有寫錯**：S2 寫的是不變式，且其下就寫著「只修 `.oo/HEAD` 那兩格」這個反例。
**錯的是排除清單裡的一格。**

**(d) 修補把教訓帶到了沒有被要求的地方。** 它順手移除 `savepoint.rs` 的
`if !d.exists()` 前置檢查，改以 `ErrorKind::NotFound` 判定缺席
——**那正是 S3 的成因**：`exists()` 在權限被拒時回 false，於是「讀不到」被寫成「不在」。

### 規格收尾（驗收方）

*   **`REAL_01` §1.3 新增一條 MUST NOT：宿主的中止不是一個答案。**
    **與第一條分開，因為它治的是形式不是內容**——一個文字乾淨的 panic 仍然不是答案，
    它沒有被任何人選過。三個證人皆為量測（剖析器執行緒 panic 冒名為深度超限／
    `main.rs` 的 `.expect` rc=101／`EPIPE` 上的 `println!` panic）。
    **⚠ 本款不決定「該回答什麼」**：安靜結束與具名拒絕都滿足它，那是載體的問題。
*   **`REAL_03` §6.6 新增判例：一個「先問存不存在」的檢查會把不透明壓成不存在。**
    〔量〕`Path::exists()` 在 `EACCES` 時回 false。
    **這不是有人決定要壓平，是一個看起來無害的前置檢查替他決定的。**
    可操作形：**不得以「檔案是否可被統計／開啟」代替「錯誤類別」來判定四者中的哪一個發生了。**

### 掛帳

*   **`.oo` 整個不可讀時的答句帶內部函數名 `atomic_write`**（n/ 裡沒有這個拼法）。**nit，未修。**
*   **交付 §N.4 第 1 題末句未被重現**：稱 `fmt` 現在會被 SIGPIPE 殺掉，〔量〕仍為 rc=0。
*   **⚠ 並行 flake 的性質改判**（已回寫 Inbox）：〔量，各 10 輪**隔離**〕
    `r4_two_concurrent_discharges_both_survive` **交付樹 1／10、`v0.48.0` 2／10 失敗**
    ⟹ **它在隔離下也會失敗，不只是負載敏感**；
    此前記的「隔離 10 輪 8／10」與「隔離 8／8 過」**分母太小**。
    **⟹ 疑似 Q-040 的殘留缺陷，不是探針編排問題。**〔另量〕`SIG_DFL` **沒有**讓它變差。

## Q-045 — 這裡沒有東西，還是你看不到（2026-09-13，兩個修補回合）

**不需要裁定。** 工單 `docs/nothing_here_or_nothing_you_can_see_handover.md`；
偵察 `docs/a_store_it_had_not_finished_making_recon.md`；探針
`crates/oo/tests/nothing_here_or_nothing_you_can_see_probe_test.rs`（基線 **4 綠 1 紅**，最終 **7／7**）。

### 這一弧治的是什麼

`ObjectStore::init` 判別「這是不是別人既有的 store」，讀的是 `.oo/format`——
**而那正是它自己接著要寫的兩份宣告中的第一份**。每一格原子，**兩格合起來不原子**。
兩個並行的**唯讀**命令就足以讓其中一個被拒絕開啟一個正在為它建立的 store，
而 `oo` **沒有 `init` 子命令** ⟹ 操作者無法事先蓋好來迴避。
v0.43.0 引進，只差一行，**而那一行有正當理由**（先前引擎可能只 staged injections 而無
HEAD／CAS，當成新的會偷偷推進 layout、繞過遷移閘）⟹ 修法不得只是拿掉它。

### 驗收數字（驗收方自量）

*   探針 **7／7**（基線 4 綠 1 紅 ＋ 兩個修補回合各加一支紅）。
*   **I1 獨立複驗，每組帶 v0.49.0 對照**：ext4 32 方 ×30 回合 **舊 29／30 紅 → 新 0**；
    tmpfs 4 方 ×100 **舊 5／100 → 新 0**；tmpfs 32 方 ×50 **新 0**。
*   `stat`：`objects.format` 的 mtime 早於 `format` **120 µs** ⟹ 構造為真。
*   全樹 ×3 **230／2205／0** 三輪；conformance **162／162**；跨版本雙向 rc=0。
*   身分 `31745ef0…`／標準根 `7038e250…`／物件 3／`layout=5`／`encoding=5`。

### 六件值得記住的

**(a) 用戶的第一問把射程從個案改成類別。** 用戶讀完偵察問「這單是不是範圍超小」——
問得對，修補確實只有一行。量下去：全樹 34 個 `.exists()`，**兩格有病、兩格清白、
其餘 30 格沒有人問過**。射程因此改為「34 格一格不漏地被問過同一問」，**而那張表是本弧一半的產出**。

**(b) 用戶的第二問把 I1 從錯誤處理題改成構造題。** 用戶追問「不透明跟不存在的邊界在哪？
不然當時為何會被壓平？」〔量〕`Path::exists()` 對**六種**非平凡情形一律回 `false`，
而 syscall 給的是三分 ⟹ **壓平發生在標準函式庫**（全樹 `try_exists` 0 次）。
**而那是兩條邊界**：不透明 vs 不存在在 `Ok`／`Err` 之間、**就地救得回來**；
**「尚未」vs 不存在畫不出來**——競態中的行程拿到的 `Ok(false)` **是真話**，
那個差別是**另一個行程的意圖，而檔案系統不知道什麼叫承諾**。
⟹ **不要偵測尚未，要讓它不可觀測。** 交付照此構造：謂詞留在 `format`，把被觀察的那一份**最後落地**。

**(c) 探針必須跑兩個檔案系統，否則是空讀數。** 〔量〕窗口寬度是檔案系統的性質：
ext4 兩方並行 **0／500** 而 32 方並行 **30／30**；tmpfs 反過來（兩方約 6%，32 方僅 1–6／30）。
**這也是它六個版本沒被看見的原因**——`ScratchDir` 用 `std::env::temp_dir()`，
**在 ext4 上跑 CI 的人永遠不會看到。**

**(d) 兩個修補回合的共同形狀：問題都不在 `.exists()` 本身。**
**R-1** 第 11 列（`load_architects`）被判「安全」，而錯的在它**上面一行**——
`lib.rs:939` 的 `.unwrap_or_else(|_| empty)` 把函數辛苦建出來的具名錯誤丟掉
⟹ 「下一步會有別的東西抓到」的那個下一步，正好就是保證沒人抓得到的那一行。
**R-2** 則是**修補讓一條先前被吞掉的路徑第一次可達**，而它沒有座標。
⟹ **判準要問的是答案的去向，不是拼法。**

**(e) R-1 修的是一個 fail-open，而且本專案三年前判過同一個塌陷。**
〔量，三個對照組〕不可讀的 `.oo/architects.json` **不會關閉，它會靜默地不再是白名單**：
空名冊使 `bootstrap_exempt`（`universe.rs:1547`）與 `skip_membership`（`authority.rs:64`）皆真
⟹ 成員檢查整個跳過，refine rc=0。
而 `store_boundary_probe_test` 的註解逐字記著 **v0.2.41 的規則**
（「a refusal that renders as `#false` is indistinguishable from "the file is not there"」），
`discovery_trust` 弧更把契約寫死（「unreadable … is a **NAMED error — never silently empty**」）
並**點名 `architects.json` 是「R4–R7 forbid copying」的那個先例**。
**先例被禁止複製，本體從來沒有被修。**

**(f) 一族的清白也是產出，而且要量不要猜。** 第 34 列（`fs_guard`）交付寫的是
「**可能**弱化 symlink 邊界」——驗收方替它量了，因為那是 `.oo` 的安全邊界：
四種分量寫法（含**斷掉的符號連結**與**指向 `.oo` 的別名**）**全部得 `_|_ ;; %cause: #store_boundary`**，
HEAD 位元組未動，〔對照〕同一支程式寫普通檔得 `#true` 且檔案出現。
**記為「未重現且有對照」，不是「安全」。**

**⟹ 順帶結掉一筆纏了三弧的舊帳**：`r4_two_concurrent_discharges_both_survive`
在三輪全跑中都沒有再出現。〔量，400 回合，其中 393 回合兩顆都落地〕那 393 回合的提交
**全部 rc=1、零反例** ⟹ **Q-040 的修補在並行下站得住**；它 15／15 次紅全部倒在 REACH，
**從來沒有走到它要測的性質**。v0.49.0 收弧時「疑似 Q-040 殘留缺陷」的改判是錯的，已更正。

### 規格收尾（驗收方）

**本弧不改任何規範條文，而這是一個決定不是遺漏。**

I1 的一般形——「一個並行的觀察者不得看見一個讀起來像另一個答案的中間狀態」——
**正是 O86 (i) 待裁的那件事**（「尚未」該不該成為 `REAL_03` §6.6 第四個必須可分的結果）。
現在寫下來就等於替用戶裁了。

**⟹ 但本弧為候選乙留下了證據，已回寫 O86**：構造義務**是可滿足的，而且很便宜**
（一次落地順序的重排，`layout`／`encoding` 位元組不動、標準根不動、非紀元），
**而候選甲要求每一個 `.exists()` 呼叫點都回答一個檔案系統回答不了的問題**。

### 掛帳

*   **`DiscoveryConfig::load` 不可讀時洩裸 errno**（逐字 `Permission denied (os error 13)`）
    ——**Q-044 S2 的殘留**，`operator_io_reason` 已下移到 `crates/interpreter` 而該呼叫點沒用它。
    **已入 Inbox。最好的把手是它自己**：兩個載入器在同一個函數裡相隔兩行，**各做對一半**
    （一個具名檔案卻洩 errno，一個不洩 errno 卻不具名檔案）⟹ 修法不必發明，抄對方那一半。
*   **`~%Io./exists`（D66 已裁 ＝ `#blur` ＋ 登記過的 `%cause`）尚未實作**，須另開一張卡；
    〔量〕落地代價接近零（**所有 `.n` 檔中零個使用者**，唯一讀者是三處 Rust 斷言），
    但 `%cause` 拼法尚未登記（驗收方提議 `#unreadable`，依據是引擎已在用這個字）。
*   **`.oo/peers/directory` 的「不可讀 → 冷啟動」**：快取還是紀錄，**需裁定**，未開列為缺陷。
*   **第 34 列 `fs_guard`：未重現不等於不存在**，本次以四種分量寫法量過，記在上面 (f)。

## Q-046 — 這裡沒有東西，還是你看不到（2026-09-15，一個修補回合）

**D66 → D67 的落地。** 工單 `docs/the_world_would_not_say_handover.md`；探針
`crates/oo/tests/the_world_would_not_say_probe_test.rs`（基線 **3 綠 3 紅**，最終 **7／7**）。

### 這一弧治的是什麼

`~%Io./exists` 對 **ENOENT／EACCES／ENOTDIR／ELOOP 一律回 `#false`**，
`read_file` 一律回 `#none`——**四種宿主狀況，一個答案**。
**而模範就在同一個函數裡**：store 邊界那條路早已回 `_|_ ;; %cause: #store_boundary`
⟹ **塌陷的不是設計，是宿主錯誤那一條路。**
**這是這一族唯一把壓平後的結果當成值交給 n/ 程式的一格。**

### 驗收數字（驗收方自量）

*   探針 **7／7**；全樹 ×3 **231／2212／0**；conformance **162／162**；跨版本雙向 rc=0。
*   身分 `31745ef0…`／`7038e250…`／物件 3／`layout=5`／`encoding=5`。
*   最終答案表（逐格帶對照）：可讀 `#true`／ENOENT `#false`／**ENOTDIR `#false`**／
    **斷連結 `#false`**／EACCES **`_ ;; %cause: #unreadable`**／ELOOP **`_ ;; %cause: #path_cycle`**／
    store 邊界不變／**n/ 純引用環仍 `#static_cycle` 且仍印裸 `_`**。

### 五件值得記住的

**(a) 這一弧的裁定被用戶自己推翻過一次，而推翻的理由是他自己看出來的。**
D66 原取甲（`#blur`）。用戶先指示「要嚴格一點就是 `TAG_REGISTRY`」，驗收方照做後提出反對；
**用戶讀後指出真正的成因——「甲乙兩邊說的話都剛好有部份對又部份錯」**，
於是 D67 把問題拆成兩問（**有沒有值？「沒有」是誰的性質？**），
而 **⊤ 是欠定端裡什麼都不承諾的那一個，兩問都答對**。

**(b) 三個可檢查的理由，一個都不是美學。**〔量〕⊥ 是 meet 零元、⊤ 是單位元
⟹ 取 ⊥ 會讓一個操作者的取用問題**吃掉別人的資料**；**單調性** ⟹ `⊥ → #true`
不是合法收窄，**取 ⊥ 會把一個正常的未來寫成一次規格違反**；
`#blur` **宣稱一個可定址的快照**（§2.7.3），〔量〕每個 `#blur` 都真的帶 `%caid`，
而一次被拒絕的觀測沒有任何部分結果可定址。

**(c) ENOTDIR 與斷連結整格退出，而那是同一條判準推出來的。**
`a/b` 而 `a` 是普通檔 ⟹ **對任何人任何時候都不可能有東西在那**，`#false` 是**完整的答案**；
斷連結〔量〕`try_exists` 為 **`Ok(false)` 不是 `Err`** ⟹ 宿主已解析且找不到東西。
**⚠ 驗收方初版探針斷言它們必須與 ENOENT 不同——錯，已改為紅線 G3 釘住它們必須相同。**

**(d) 交付找到一個既有 bug，而它讓整個弧原本會白做。**
`decode_top_cause` 只讀 `~%` 軸而 `cause:` 寫在 data 軸 ⟹ **所有存下來的帶因 ⊤ reload 都變成
`#no_coordinate`**。另：⊤ 與帶因 ⊤ 同 CAID，而 unify memo 以 CAID 為鍵
⟹ `plain: _` 會把帶因 ⊤ 教成蒸發。**兩者都不是本弧引入的，是本弧第一次讓它們可達。**
〔量，驗收方〕停用 top-like 的 memo **不花錢**（400 欄 meet：含 ⊤ 2.95–3.41 s／
對照不含 ⊤ 3.03–4.72 s），**而理由是結構性的——⊤ 的 meet 本來就是常數時間，memo 對它本來就沒有價值。**

**(e) 一個修補回合，成因是驗收方的措辭。** 交付以 `#static_cycle` 標記檔案系統的符號連結環，
**而工單寫的是「`#static_cycle` 是 ELOOP 的同形先例」——「同形」不等於「同一個標籤」。**
用戶取乙（另立兄弟標籤）。**修法刪掉了一個特例分支**（借用停止後那個分支是死重）。

### 規格收尾（驗收方）

*   **`TAG_REGISTRY` §1.2 新增 `#unreadable` 與 `#path_cycle`，皆「原因·Top」。**
*   **§2.3 載體：Top 由 2 個改為 4 個**，並記下**本格的軸分成兩半**——
    前兩者是來歷（非錯誤、消費即蒸發），後兩者是**登記簿的頭兩個「原因·Top」**；
    **載體相同時，軸決定操作者要不要動手。**
*   **§2.7.6 新設命名裁定**，四條 MUST NOT ＋ 論證性量測（依 §2.7 體例）。
    第一條逐字：**以 `#false` 回報宿主的拒絕，等於把「未知」寫成「已知為假」——那是排中律，
    而 n/ 的觀測層沒有它。**

### 掛帳

*   **`Interrupted`（EINTR）與 `TimedOut` 併入 `#unreadable`。** EINTR 是**暫時的**
    （POSIX 的意思是「重試」），而 `#unreadable` 讀起來是永久的——**與 Q-045 的
    「『尚未』被壓成『沒有』」同形，只換一個 errno**；`#timeout` 且是已登記的標籤。
    **需裁定（重試？`#timeout`？一個表示暫時的成因？），已入 Inbox。**
*   **列印規則仍是個案不是類別**：今天以「是哪一個 cause」列表決定要不要印註解層，
    **而類別是「軸」**（原因要印、來歷不印）。**`TopCaused` 今天不攜帶軸** ⟹ 要改成類別得先讓軸可得。
*   **`write_file`／`append_file` 的同族塌陷 ⟹ O87**（動作不是觀測，待裁）。

## Q-047 — 一個你帶不走的型別（2026-09-16，零修補回合）

**D68 的落地，標準根線 28 個規格版以來第一次真的動它。**
工單 `docs/a_type_you_could_not_carry_handover.md`；探針
`crates/oo/tests/a_type_you_could_not_carry_probe_test.rs`（基線 **3 綠 2 紅**，最終 **5／5**）。

### 這一弧治的是什麼

`@list` 看起來是一個名字，行為像兩個東西，**而你拿到哪一個取決於你怎麼拼式子**。
〔量〕`@list.%fmap` 得標準根節點，而 `(@list).%fmap`、`t: @list` 之後的 `t.%fmap`、
`m.t.%fmap` **全部 `_`** ⟹ **門是純詞法的，`@name` 這個值永遠是約束 marker**。
**而那個詞法形遮蔽 marker 不是擴充它**：`@X.%name` 只對三個有節點的名字有答案，
其餘九個**全回 `_`**，**連 marker 明明有的欄位都拿不到**。

### 驗收數字（驗收方自量）

*   探針 **5／5**；全樹 ×3 **232／2217／0**；conformance **162／162**；跨版本 rc=0。
*   身分 `31745ef0…`／`7038e250…`／物件 3／`layout=5`／`encoding=5`。
*   **I1 複驗比探針寬**：**12 名字 × 4 欄位 ＝ 48 格，不一致 0**（探針只測 2 欄），
    另造 `%id`／`%morphism`／`%nosuch` 三欄亦逐格相同。
*   **I2 複驗比探針深**：`m.a.b.%fmap`（兩層 combo）與 **`l.0.%fmap`（list 的元素）** 皆得節點。

### 四件值得記住的

**(a) 這一題是用戶用兩個提問拆開的，而兩次都推翻了驗收方寫進檔案的東西。**
(1)「`( @list )` 是不是一元組」⟹〔量〕`(1)` 與 `1` 連 CAID 都相同、括號對一般值透明
⟹ **門是純詞法的**，驗收方據此撤回「甲 必須解釋 `=` 為什麼說兩個不同 CAID 相等」
——**`=` 從來沒有看到兩個值**。
(2)「`%super` 會不會才是怪的那個，幫我確認 `SPEC_05` §3.2」⟹ 那一節逐字寫著 `%super` 是
**衍生反映欄**，〔量〕標準根裡 **0 次** ⟹ **驗收方先前判「乙 ＝ 紀元」的前提是錯的**。

**(b) 而它終究是一次紀元，只是在另一個地方。** 〔量，驗收方另造〕`v: @list` 提交後的根
`5debf7de…` → `b8a028d5…` ⟹ **凡存過型別值的宇宙，其根位址改變**。
**這是 D68 的必然**（`@list` 從 marker 變節點），**而工單的紅線沒有說到它**——
紅線抬頭寫「非紀元」，內容卻是一張 digest 清單；**清單全守住了，抬頭沒有**。
⟹ **「射程要寫不變式不是機制」的又一次付款，這次在紅線上。**
**射程已量且很窄**：conformance 語料、引擎測試、`examples/` 三處皆 **0 檔**。

**(c) 交付答了驗收方沒量的那一格，而且沒有把門開太大。**
`is_type_value_combo`（閉合 ＋ `%kind: #type` ＋ `%name`）使標準根節點也算型別值；
**而 G2 第三格仍綠**——手造的開 combo `{ %kind: #type, %name: "int" }` 仍拿不到 `%super`。
E4 的 `@int` 短路亦保留（`@int: { hacked: 1 }` 之後 `@int & 10` 仍為 `10`）。

**(d) `@list` 的 CAID 是既有的 `c596dc99…`，不是第三個位址。** 改變的是**拼法指到哪一個已存在的值**。

### 規格收尾（驗收方）

*   **`SPEC_05` §3.2 新增一款 MUST：型別名字指稱單一值。** `@X.f` 必須是普通取欄位；
    **不得**以按名字查標準根的路徑取代它（那條路徑遮蔽約束側）。
    並新增「型別是帶得走的值（MUST）」。附論證性量測與紀元範圍。
*   **`SPEC_09` §2.5 的擱置令解除一半。** 該段逐字擱置的「型別是名義開放世界還是封閉清單」
    已裁為**前者** ⟹ **兩表的名單自此可以動**。
    **但 CAID 佔位符仍不得填**，理由與名單無關——見掛帳第一項。

### 掛帳

*   **⚠ `REAL_03` §6.2 的值編碼表缺五個標記**（`0x17` Thunk／`0x18` Range／`0xFD` `#blur`／
    `0xFE` `_|_`／`0xFF` `_`），**而標準根自己就需要 `0xFF`**
    （`@option` 的 `%some: { %val: _ }` 與 `@result` 的兩處）
    ⟹ **今天公佈任何 CAID，第二個實作也算不出來。**
    **這才是 `REAL_03` §6.8.2 第一條 MUST 今天不可能兌現的真正原因，而原本四題沒有一題問到它。**
    **⟹ 它是 D3′ 的前置，且可能是這條線上今天唯一另一個能動的。**
*   **D3′**（manifest 以位元組為規範還是以值為規範）與 **D4**（runner 契約，未重量）仍未裁。
*   `@zzz` 的開放性是 D68 的**推論**而非另裁；本弧維持開放，交付亦未反對。

---

## Q-048 — 兩個值，一個位址（2026-09-17，一個修補回合）

**D69 的落地。** 工單 `docs/two_values_one_address_handover.md`；探針
`crates/oo/tests/two_values_one_address_probe_test.rs`（基線 **3 綠 3 紅** → R-1 後 **6 綠 1 紅** → 最終 **7／7**）。

### 這一弧治的是什麼

`bn_serial` 在**雜湊之前**改動內容，而值保有原樣 ⟹ 語言分得開的兩個值共用一個位址。
兩個成員：字串臂的 `s.trim()`（自 BN/ 首次實作 2026-05-23 起，該提交的訊息列了四件事，
**沒有一件是這個**），與整數臂溢位時 `encode_signed_leb128(0, buf)`。

**傷害不在儲存層，在合一。** 兩值 CAID 相同 ⟹ 合一**以 digest 相等為由早退**：
`("a" & " a ")` 得 `"a"`、`(0 & 999…)` 得 `0` ⟹ **一次 evolve 悄悄把使用者的值吸收成了另一個值**，
而宇宙裡沒有任何地方記得曾經有兩個。

### 驗收數字（驗收方自量）

*   探針 **7／7**；全樹 ×3 **233／2224／0**（逐 target 聚合，`^error` 0，cargo exit 0）；conformance **162／162**。
*   **先證明量測碰到了目標**：探針 target 逐字 `7 passed; 0 failed`，
    其中 `r4_a_big_integer_is_not_zero ... ok`（R-1 交付前同一顆是紅）。
*   身分紅線：標準根 `7038e250…`／物件 3／`layout=5`／`encoding=5`，**皆未動**。
*   **紀元範圍＝且僅＝違反者**〔跨版本對照，真 `v0.51.0-verify` 二進位〕：
    `0`／`1`／`2`／`i64::MAX`／`i64::MIN`／`"a"`／`1.5`／`#true` **逐字未動**；
    `" a "` `cdf2d551…`→`87b570af…`；`2^63`／`999…`／`888…` **修前三者皆為 `08da7c45…`（＝`0`）**，修後各得其所。
    ⟹ **v0.51.0 那一格是四個值一個位址，不是兩個。**

### 五件值得記住的

**(a) 掃描結論：是一族，連續第四次**（Q-042／Q-044／Q-045 皆然）。射程寫的是不變式
（I1 不同的值不得共用位址／I2 雜湊前不得正規化），**所以 R-1 有地方可掛**——
交付方把第二個成員標為「不是本弧」而沒給理由，而不變式說它就是本弧。

**(b) 用戶的一問拆開了本題。** 「感覺 `trim` 應該是為了讓他變成 compact 型對吧？」
⟹ 那一臂是 `Str` 與 `MultilineStr` 共用的，trim 八成是為多行排版寫的，
**而它三件都沒做對**（值沒被正規化／漏到單行上／又多造一類碰撞）。
接著的第二問給出決定性的區分：三引號跳脫的還原是**剖析時**的事（決定文字指稱哪個值），
`trim` 是**雜湊時**的事（決定一個值住哪個位址）——**想要前者不替後者背書**。
驗收方先前提的「丙」正是把這兩件混在一起，已撤回。

**(c) 交付方指正了驗收方的探針，而它是對的。** R1 原本期待「同一倉先 `v: "a"` 再提交 `v: " a "` 成功」
——**那是單調律禁止的**；它之所以曾綠，正因為那個 `trim`。
**驗收方把缺陷自己的行為寫成了基線。** 已換成紅線 G4（`("a" & " a ")` 不得吸收），含對照組。

**(d) 規格結案補的是第四個方向。** §6.6 位元組→位址、§6.7 位址→位元組、§6.9 位址→值，
**而沒有一條寫「不同的值不得共用同一個位址」** ⟹ 引擎違反的正好是沒寫的那個方向。
`REAL_03` §6.7 新增第二條 MUST NOT，可操作形明文含**把值收窄進宿主型別**（`as i64` 一族）。

**(e) 而那一款一寫下來，就抓到規格自己的違反。** 見掛帳第一項——**這一次鍋在規格，不在引擎**。

### 規格收尾（驗收方）

*   **`REAL_03` §6.7 新增規範條款「值不得共用位址（MUST NOT）」**：凡 `=` 判 `#false`
    或 `%id` 相異者，CAS 位址必須相異；雜湊前不得做任何正規化，含收窄進宿主型別。
    附兩成員判例表、傷害在值層的說明，以及**「只移動違反者的位址不是紀元」**。
*   **`REAL_03` §6.2 加註**：`0x12 Int64 ／ [i64_LEB128]` 是**歷史拼法**，以 §6.1 的變長 LEB128 為準；
    並就地記下 `0x13 Float` **不是拼法問題而是真衝突**。

### 掛帳

*   **⚠⚠ `REAL_03` §6.1 的浮點數定點表示與本版新增的 §6.7 第二條直接相衝，而兩條都是 Core Requirement。**
    〔量，`v0.51.0` 與修補後**逐字相同** ⟹ 非本弧造成〕
    `1e29`≡`2e29`（同址 `de5c0158…`）、`0.0`≡`1e-20`≡`2e-20`（同址 `8296afe9…`，凡 `|小數| < 2^-64` 歸零），
    三對 `=` 皆 `#false`，而 `(0.0 & 1e-20)` 得 `0`。**小數部那支比大整數那一格寬得多。**
    **⟹ 引擎逐字照做了 §6.1，這一格不是引擎的鍋**（判別法：去規格 grep 那個概念——
    `trim` 零命中，定點數命中規範條款）⟹ 開 **O88**，並以 `interrupt-candidate` 進 Inbox。
*   **O88 的框當天就被用戶放大**：原寫「要不要換一個編碼」，
    而三個候選全都預設值層仍是 Rust `f64`——**那正是沒被問的那一格**。
    正名為**「n/ 的浮點數是什麼」**，編碼是下游。新候選 **丁 Posit**（位元樣式與值雙射，
    無 `±0.0`／無 NaN 動物園，且二補數序＝數值序）／**戊 Stern–Brocot 路徑**
    （**位址前綴本身帶精煉序**，使 §6.7 的雙射與 `#refine` 的單調成為同一件事）／
    **己 Unum Type I**（**ubit** 把不精確放進值，與 `#blur` 同構）。
    ⟹ **射程連 `SPEC_05` 型別面與 `SPEC_09` `~%Math` 一起**，不再只是 `REAL_03`。
    〔用戶口述來歷〕最早的想法是「一個格論出發的語言，會不會有更適合的浮點數編碼」，
    當時專注在 CAID 上而擱置。
*   `REAL_03` §6.2 仍缺五個標記（`0x17`／`0x18`／`0xFD`／`0xFE`／`0xFF`），**Q-047 那筆掛帳原樣仍在**，
    且本版又替它加了一列（`0x12` 的名字）。**D3′ 的前置未動。**
*   **`MultilineStr` 是二等公民**（`concat`／`write_file` 對多行回 `_|_`／不接受）與
    **引擎是否在剖析時還原三引號跳脫**（驗收方兩次量測皆未碰到目標，逐次記下）仍在 Inbox。

---

## Q-049 — 一個標記，八種意思（2026-09-18，一個修補回合）

**它從一張補文件的卡長成兩件事。** 偵察 `docs/one_tag_eight_meanings_recon.md`；
工單／驗收 `…_handover.md`；探針 `crates/oo/tests/one_tag_eight_meanings_probe_test.rs`
（基線 **4 綠 4 紅** → 主體後 **8 綠** → R-1 加 **2 紅** → 最終 **10／10**）。

### 這一弧治的是什麼

Ready 首位原是「值編碼表寫完」（`REAL_03` §6.2 缺五個標記）。
**開卡前的偵察量出它不是純規格弧**：`serialize_atom` 八條臂共用 `TAG_ATOM`（`0x10`）
並各寫一個裸字串（`Str`／`MultilineStr`／`Code`／`PathLit`／`Unit`／`Regex`／`Uri`／`Time`／`Bytes`）
⟹ **文字相同者共用位址，而語言分得開它們**。

〔量，`v0.52.0`，對照組 `"x"` ≠ `"y"` 活〕
`"ab"`／`r"ab"`／`p"ab"`／`u"ab"`／`t"ab"` **五個值一個位址** `2f5992b8…`；
`"()"`／`()` 同址 `5f6b36a7…`；`"6162"`／`b"ab"` 同址 `4414b39b…`。
`=` 判每對 `#false`，而 meet 逐對**靜默吸收** ⟹ **D69 的第三族**。

### 驗收數字（驗收方自量）

*   探針 **10／10**；全樹 ×3 **234／2234／0**（逐 target 聚合，`^error` 0，exit 0）；
    conformance `scripts/run-conformance.py` **162／162**（驗收方自跑）。
*   身分紅線：標準根 `7038e250…`／`x: 0` 根 `31745ef0…`／`layout=5`／`encoding=5`，**皆未動**。
*   **紀元只碰違反者**：`"a"` `cdf2d551…`／`0` `08da7c45…`／`1.5` `cb3bcb50…`／`#true` `1bc573f2…` 逐字未動。
*   **I3 round-trip 三樣本**：`a⏎b` `2024d616…`／`hello` `d709d6e9…`／`a"b` `384e8314…`，
    印出再讀回皆不變（**裁定前第一個會變成 `ecb0980d…`**）。
*   紀元範圍（驗收方獨立重數，判準是字面邊界不是裸 grep）：
    conformance **162 檔**中 `r"`／`p"`／`u"`／`t"`／`b"`／`"""` **皆 0**、`()` **2 次／1 檔**；
    引擎測試 `()` **1 次／1 檔**；`examples/` `r"`／`p"` 各 1；標準根 **全 0**。

### 六件值得記住的

**(a) 補表與修碰撞是同一件事。** 表不能誠實地寫「`0x10` ＝ Atom」——`0x10` 是九件事；
每一種的新標記位元組**就是表上要新增的列**。**這是「這張卡是不是純規格弧」被量出來的一次。**

**(b) 射程寫成不變式，而 I2 刻意比 I1 強。** I1（分得開的兩個值不得共用位址）之外加 I2
（一個值的**種類**必須進入它的位址）——只滿足 I1 的修法（四個前綴字面共用一個新標記）
會讓探針 R2 的第一個迴圈綠而**第二個紅**。**兩個迴圈都要綠，而交付一次過。**

**(c) `Bytes` 曾把值改寫成 hex 文字，那不是編碼選擇，是同一族的第三種面貌。**
修法改寫原始位元組加長度前綴。**`Unit` 同理**：它曾寫字串 `"()"`，現在無酬載。

**(d) R-1 不是因為交付做錯，是因為一個從未被裁過的答案要被鑄進位址。**
`0x1F` 修得對（兩形 `=` `#false` 而修補前同址）；而 D70 裁定「三引號是書寫法不是型別」。
**乙不是比較貴，是不可能**——`SYNTAX_02` §4.11＋§4.12 正是規格自己禁止印出端做那個區分。

**(e) 而 §4.12 是 2026-08-20 就存在的 MUST。** 〔在更正一處引用錯誤時才看見〕
「輸出必須可被讀回，**且必須讀回同一個值**」⟹ **D70 治的不是規格的缺口，是既有 MUST 的違反**。
這比原本的說法強，**而它一直寫在那裡**。

**(f) 落地的形狀：書寫法留在語法樹，值裡沒有它。** 求值與 `store_codec` 把 `MultilineStr` 收成 `Str`，
剖析不動 ⟹ `fmt` 保得住你寫的形，而身分看不見它。
〔交付報的、工單沒問的〕它試作過「剖析即 `Str`」，`fmt` 會印出讀不回去的 `"a"b"` ⟹
**那條路是把違反從值層搬到源碼層，不是消滅它。**

### 規格收尾（驗收方）

*   **`REAL_03` §6.2 值編碼類型全表重寫**：8 列 → **24 列**（含 Union 的「無標記」列），
    新增 MUST **「一個標記位元組恰對應一種值」**並附 `0x10` 九合一判例。
    `0x1F` 標為**死號**（D70，不得重用、不得發出），`0x10` 註明兩種書寫法同走此列。
*   **`SYNTAX_02` §4.5** 新增 D70；**§4.12** 新增**判例二**（違反的是第二個「必須」），
    並寫出 §4.11＋§4.12 如何把修法逼成唯一一種。
*   **引用錯誤更正 19 處**：`SYNTAX_02` 的 §110／§116／§129 是**行號**不是條款號。

### 掛帳

*   **⚠ `Code` 仍佔 `0x10`，酬載是 `format!("{:?}", Expr)` ＝ Rust 專屬格式。**
    本表**無法為它寫出規範性的酬載** ⟹ **§6.8.2 第一條 MUST 的阻塞從「補表」換成了「`Code` 的身分」**。
    **⚠ 2026-09-18 稍晚就地更正（量測推翻，`v0.53.0` 已切、已推）**：上句「`Code` 是 §6.8.2 的阻塞」**是錯的**。 〔量，`v0.53.0` 標籤建置〕**標準根物件 16,029 B 裡 `~%__nlang_code`／`~%__nlang_expr`／`ExprKind` 各 0 次**—— 它的 **255 個態射全是 `%builtin: "名字"`（一個字串）**，不是 Code ⟹ **`Code` 不進標準根，因此不堵 §6.8.2**。驗收方由「`0x10` 之下還有 `Code`」直接推到「所以標準根算不出來」， **中間那一步（標準根含不含 Code）從來沒有量**。 **⟹ 真正的那一格在別處而且更利**：〔量〕帶 body 的態射**會**進倉，存成 `%code: { ~%__nlang_code: #true ~%__nlang_expr: <正準 n/ 源碼> }` ⟹ **耐久位元組存的是 `to_nlang`，而位址是 `format!("{:?}", Expr)` 算的——同一個值，兩種呈現**。 ⟹ **第二個實作拿著那些位元組重算不出位址**，違反的是 **§6.6（讀路徑位址驗證）**，不是 §6.8.2。 **而 `Debug` 是 `#[derive]` 的**⟹ 那個格式 Rust 明文不保證跨版本穩定，**連同一個實作換編譯器都沒有保證**。
    今天表層碰不到它（〔量〕`~%Code./quote` → `#missing_key`、`'(1)` parse error），
    **但「碰不到」不是「不存在」**。⟹ **D3′ 的前置換了內容，那是一張新卡的射程。**
*   **Union 沒有標記、沒有長度前綴**：〔量，用不會對 union 分配的入口（包一層 Combo）〕
    今天**量不出碰撞**（成員編碼自定界、單元素 union 正規化時塌掉）；
    **但框界由相鄰位元組決定而非由編碼宣告**。已寫成 §6.2 的自陳缺口。
*   **O88（n/ 的浮點數是什麼）未裁**：`0x13`／`0x14` 的定點表示有損，與 §6.7 第二條相衝，兩條都是 Core Requirement。
*   **`fmt` 與 `--observe` 對同一個值給兩種書寫法**：D70 之後**兩者都讀得回同一個值**，
    故不再違反 §4.12；「哪一個才是正準的書寫法」是另一列 Inbox，**且可能根本不是缺陷**。
*   **`0x03` List／`0x04` Tuple／`0x15` Bool 今天不發出**，表上標為保留。

---

## Q-050 — 一個只有一個編譯器算得出來的身分（2026-09-19，零修補回合）

**D71 的落地。** 偵察 `docs/an_identity_only_one_compiler_can_compute_recon.md`；
工單／驗收 `…_handover.md`；探針 `crates/oo/tests/an_identity_only_one_compiler_can_compute_probe_test.rs`
（**基線 4 綠 0 紅**，最終 4／4——見下方 (a)）。

### 這一弧治的是什麼

〔讀 `bn_serial.rs:87`〕`Value::Code` 的身分是 `format!("{:?}", expr.without_spans())`，
而 `Expr` 是 `#[derive(Debug, …)]` ⟹ **位址取決於一個 derive 出來的 Rust 除錯格式**，
**Rust 明文不保證該格式跨版本穩定** ⟹ 不只第二個實作算不出來，**同一份程式碼換編譯器就沒有保證**。
而〔量〕耐久位元組存的是 `to_nlang`（正準 n/ 源碼）
⟹ **同一個值，兩種呈現** ⟹ 第二個實作拿著那些位元組重算不出位址 ⟹ 違反 **§6.6**。

### 驗收數字（驗收方自量）

*   探針 **4／4**；全樹 ×3 **235／2238／0**（run1 有一紅，見 (d)）；conformance **162／162**（rc=0，自跑）。
*   **紀元＝且僅＝含 `Code` 的宇宙**〔兩個真二進位各自算〕帶 morphism 的根 `e59ea11d…` → `43f838bf…`；
    `x: 0` 根 `31745ef0…`、標準根 `7038e250…`、`"a"`／`0`／`1.5`／`#true` **逐字未動**。
*   抽驗交付的修後位址表**五格全中**（`abffa9b1…`／`8a2122c0…`／`e65435df…`／`7c4b7d97…`／`1b25ffb0…`）。

### 六件值得記住的

**(a) 本弧的探針基線是全綠，而那是刻意的，且工單把代價寫在最前面。**
核心缺陷是跨實作／跨編譯器可重算性，**一個二進位無法表現它**
〔量〕`Expr { kind, span }` 兩欄、`without_spans()` 清掉 span ⟹ Debug 純結構、無隱藏欄位
⟹「存進去再讀回來位址會變」**量不出來**。
⟹ 四支全是紅線，而**「四支全綠不構成修好了任何東西的證據」**寫在探針檔頭與工單 §4 兩處。
**補償要求四條代替紅探針**，其中第一條（**完整可檢查的編碼表**）**就是交付物本身**。
**⟹ 這是本專案第一張「交付物是一張規範表，程式碼是它的實作」的卡。**

**(b) 表是窮舉的。** 〔量〕`ExprKind` **36 個變體對 36 個標記**（`0x40`–`0x63`，剛好 36 格），
含 Field 鍵四形、Relation、`Prefix` 七值、`Unary` 兩值，**沒有一列寫「同 Debug」**。

**(c) 交付自己找到 I1 的另一半。** `value.rs` 的 `hash_recursive_with_salt` 的 Code 臂
**也是 Debug 算的**（那是 `%id`，不是倉 CAID）⟹ **不改的話 I1 只修了一半**。交付指名並修了。

**(d) 一列掛了一個月的 Inbox，驗收方第一次獨立重現。**
run1 唯一的紅是 `pin_concurrent_first_mint_yields_one_key`，而它對應的 Inbox 列
**逐字寫著「驗收方四次全跑一次都沒有重現」** ⟹ **本次頻率 1／3**。
**非本弧造成**：同一二進位 1 紅 2 綠（非決定性）／本弧只動雜湊而該支測的是並行寫半截 PKCS#8／
〔量〕修補前隔離跑 **6／6 綠**。⟹ 該列已更新，**判別 (a) 完成；(b) 仍未答，而那才是升級的判準。**

**(e) D71 在 `Code` 裡比工單問的更深一格。**
〔量〕`x -> { a: 1, b: 2 }` `b4f72249…` ≠ `x -> { b: 2, a: 1 }` `48fbff37…`
⟹ **`Code` 裡的 combo 欄序是語法**；而〔對照〕`x -> 1` 與 `x -> (1)` **同址**（括號不是節點）。
**規格已寫明它與 §6.7 第四條為何不衝突**：在值裡鍵序排序，在 `Code` 裡源碼序**就是**「由內容決定」。

**(f) 交付指正了驗收方的射程理由，而它是對的。**
工單寫「〔引擎註解，L2-65 **已量**〕`to_nlang` 約 10³ 層爆棧 ⟹ 改用它會在語料現成的向量上爆掉」
——**後半句是假的，而「已量」兩字是驗收方把一句程式註解當成量測抄上去的**。
〔驗收方自量，離開碼未經管線〕**3999 層（＝L2-65 深度）三條路都 rc=0**
（`to_nlang`／`Debug`／`oo fmt`）；而 **20,000 與 80,000 層時剖析器先以具名邊界擋下**
（`Parse Error … #stack_overflow`，rc=1，**非宿主崩潰**）
⟹ **在今天經由剖析器可達的深度區間裡，`to_nlang` 從來輪不到爆。**
**I3 本身仍成立，理由已換成**：身分編碼不得從一個 pretty-printer 繼承深度上限，
而**剖析器的界不是對序列化器的保證**（樹也能從倉讀回或由程式建起）。
**⟹ 這一則的重量**：驗收方寫的射程理由是假的，**而交付照著它做出了正確的東西**
——顯式堆疊無論理由對錯都該做，但那句話本來可能把交付推去解一個不存在的問題。

### 規格收尾（驗收方）

*   **`REAL_03` §6.2**：值表新增 **`0x20` Code**；`0x10` 標明**不再承 Code**；
    `0x21` 與 `0x40`–`0x63` 標明**不是值標記**。原「`Code` 沒有規範性酬載」的按語改寫為已有，
    並附**完整的 Expr 節點表（36 列）**、Field 鍵與 Relation 的子編碼。
*   新增兩段：**§6.7 第四條與 `Code` 欄序為何不衝突**；**`Thunk`（`0x17`）是同族的另一半**。
*   留下驗收方 (f) 那則錯的原句與更正。

### 掛帳

*   **⚠ `Thunk`（`0x17`）是同族唯一剩下的一格，而它不需裁定。**
    酬載第一項仍是 `expr.to_nlang(0)` ⟹ 第二個實作若沒有一份**被規範的 pretty-printer**，
    一樣重算不出 Thunk 位址。**修法有現成模板**（本弧的 Expr 節點表可直接複用）
    ⟹ **一張便宜的卡**；代價是 `0x17` 的既有位址移動，紀元範圍待量。
*   **O88 未裁**：`Code` 內的 `Float`／`Complex` 原子沿用值表的定點編碼，**有損**，同一個問題。
*   **α-等價**（`x -> add(x,x)` 對 `y -> add(y,y)` 仍異址）未裁，Inbox 另列。
*   **`%code` 印得出來但用名字取不到**（`f.%code` → `_` 而 `f.%rules` 取得到）⟹ 與 D68 同形，Inbox 另列。

---

## Q-051 — 一把還沒寫完的金鑰（2026-09-20，零修補回合）

**五版以來第一個沒有破壞性條目的版本。** 偵察 `docs/a_key_that_was_not_finished_being_written_recon.md`；
工單／驗收 `…_handover.md`；探針 `crates/oo/tests/a_key_that_was_not_finished_being_written_probe_test.rs`
（基線 **3 綠 1 紅** → 最終 **4／4**）。

### 這一弧治的是什麼

〔讀 `value.rs`〕`create_new` 把身分檔的**名字**原子地佔下，**私鑰位元組在那之後才寫**
⟹ 有一個「檔案已在、內容還沒到」的視窗。過去的驗收修補為此加了 `load_after_race`
（100 × 1ms 有界重試），**但只掛在輸掉 `create_new` 那一條分支**；
而 `load_or_mint` 的第一行是 `if path.exists() { return Self::load(path); }`——**一次，沒有重試**。

**⟹ 修補保護了賽跑的輸家，沒保護「根本沒參賽的旁觀者」，而失敗的是旁觀者。**
修法取甲（那條分支改走同一個重試），**一行**。

### 驗收數字（驗收方自量）

*   探針 **4／4**（R1 翻綠）；全樹 ×3 **236／2242／0**；conformance **162／162**（rc=0，自跑）。
*   **那支先前 1／3 紅的別弧探針**（`pin_concurrent_first_mint_yields_one_key`）：三輪皆 `ok`。
*   **代價**：好金鑰 **3 ms 未變**；**永久無效的金鑰 ~3 ms → 116 ms**（耗盡重試預算才拒絕），
    而那是**持續狀態**。可接受，**但那是甲的代價**。

### 五件值得記住的

**(a) 判別 (b) 先答，因為它決定嚴重度，而答案使那一列降級。**
〔量，控制組活的——好金鑰時 `refine --sign` 的拒絕理由是**單調性**（表示它過了簽章那一步），
半截金鑰時是**簽不出來**〕`identity` 具名拒絕且位元組不動／`refine --sign` 在**簽章那一步**拒絕
（`sign_refine` 自己重驗 `from_pkcs8` ⟹ **壞位元組到簽章之間沒有路**）／
`commit` rc=0 **而那是對的**（commit 根本不簽）⟹ **不是假裁決、不是資料遺失**，
`interrupt-candidate` 撤下。**⟹ 先問嚴重度再開卡，省掉了一次錯誤的升級。**

**(b) 驗收方第一次的「機制確認」重現的是錯誤訊息，不是缺陷。**
把金鑰截成 0 B、看到逐字相同的錯誤就記下成因——**那是錯的**：
一個**永久**無效的金鑰檔報錯是**正確行為**，而**一個讓那格通過的修法比本 bug 更糟**。
**缺陷只在「暫時不完整」那一格。** 工單 §3 與探針 G2 把這條界線釘住。

**(c) 交付更正了驗收方的射程理由，而它是對的。**
工單寫「乙（讓內容也原子）讓重試從『必要』變成『不必要』」——**錯**：
乙治的是**我們自己的寫入視窗**，而 I1／R1 的判準**在讀端**
（R1 用 `fs::write("")`，**不經 `create_new_at`**）⟹ **只做乙，R1 仍紅。**
**⟹ 而完整的版本是**：R1 釘的不變式**比缺陷所需的更強**——
「等過**任何**暫時不完整的身分檔」，不只「等過我們自己的窗」。
**那個更強的版本站得住**（身分檔也可能由安裝程式／同步工具／使用者複製產生），
**但它確實排除了「單做乙」**。⟹ **驗收方的理由錯了，而驗收方的探針比那個理由強。**

**(d) 乙的代價交付量了**〔本機 `/tmp`〕`link` 到已存在的 dest **EEXIST 且 dest 位元組不變**（D2 可守）；
`rename` **會成功覆寫** ⟹ **乙若要做必須用 `link` 不能用 `rename`**，且暫存名須隨機、與身分檔同目錄
（舊修補記下的坑：當年那個固定 tmp 名**語言層讀得到私鑰**）。

**(e) 交付誠實劃在射程外的那一格，驗收方追了它影響什麼。**
〔讀 `lib.rs:1103-1120`〕`node_id_if_present` 的失敗處理是 **`.ok()`**
⟹ 一個寫到一半的節點金鑰使它**回報 `None` ＝「我沒有 node id」**，而不是報錯、也不是等；
〔讀 `lib.rs:1268`／`peers.rs:527`〕兩個呼叫點都把它餵給 **`cmp_admission_order`**
⟹ **一次金鑰檔上的競賽，可以靜默改變哪些同儕被收進有限的名額。**
**⚠ 後半是讀碼不是量測**（沒有建同儕情境去量那個排序差異），**已照實標記並入 Inbox**。
⟹ **與本弧同族但方向相反**：本弧治「該等的時候沒等」（錯誤被正確回報，只是太早）；
那一列是「**失敗被寫成了一個答案**」——`None` 說「我沒有」而真相是「我還讀不到」，
**與 D66／O86 那一族同形**（不透明 vs 不存在被壓平）。

### 規格收尾（驗收方）

**無。** 本弧沒有新增或修改任何 MUST。
`REAL_01` §7.5（身分屬操作者不屬工作區）未動；**D2（不得覆寫金鑰）未動，且被探針 G2／G3 釘住**。

### 掛帳

*   **`Thunk`（`0x17`）**：同族唯一剩下的一格，**不需裁定**，模板現成（v0.54.0 的 Expr 節點表）。
*   **同儕准入排序那一列**（本版新入 Inbox）：**關鍵一步未量** ⟹ 只能先開偵察。
*   **`node_id_if_present` 的三種結局**（有／讀不到／確實沒有）若要分開，可能需要裁定。
*   **116 ms**：若日後覺得錯誤路徑的延遲不可接受，那是做乙的理由——**但乙不替代甲**。

---

## Q-052 — 一個取決於印表機的位址（2026-09-22，零修補回合）

**「第二個實作算不出位址」那一族，到本版清空。** 偵察 `docs/an_address_that_depends_on_a_printer_recon.md`；
工單／驗收 `…_handover.md`；探針 `crates/oo/tests/an_address_that_depends_on_a_printer_probe_test.rs`
（**基線 4 綠 0 紅**，最終 4／4）。

### 這一弧治的是什麼

〔讀 `bn_serial.rs:152`〕`Thunk` 酬載第一項是 `encode_string(&expr.to_nlang(0), buf)`
——**位址對一個 pretty-printer 的輸出算雜湊**。
〔讀 `SYNTAX_02` §4.12〕該款只要求輸出**讀得回**且**讀回同一個值**；
**全規格沒有任何一條規定那串字的逐字形** ⟹ 印成 `1+1` 的實作**完全合規**，而它算出不同的位址。

**而這可以正面示範，不只是「規格沒寫」**〔量，`v0.55.0`〕
`v: 1 + 1`／`v: 1+1`／`v: (1 + 1)` **三者同根 `5ab20106…`**，倉裡皆存 `~%__nlang_expr: 1 + 1`
⟹ **位址不取決於你怎麼寫，取決於印表機選了哪些空白與括號。印表機是承重的，而規格沒有承重它。**

### 驗收數字（驗收方自量）

*   探針 **4／4**（三輪）；全樹 ×3 **237／2246／0**（重界定後）；conformance **162／162**（rc=0，自跑）。
*   **G2／G3 的關係修後仍成立**：`1 + 1`／`1+1`／`(1 + 1)` 同址 `f4f32e7b…`；
    `(1+1)+1` `2af73e1c…` ≠ `1+(1+1)` `3e166870…`，裸鏈＝左結合。**未扁平化。**
*   **標準根不含 Thunk**〔交付量，驗收方要求的補償第 3 點〕`__nlang_thunk` 等**各 0 次**。
*   紀元範圍〔交付量，逐檔 evolve+commit 後看物件〕conformance **44／162**、引擎測試 **22／60**、`examples` **1／1**。

### 六件值得記住的

**(a) 本弧不是在修碰撞，是在移除依賴。**〔量〕`to_nlang` 對結合性**忠實**（右結合的括號留著）
⟹ **這裡沒有碰撞**，工單明文叫交付不要去找——**否則它會去找一個不存在的紅**。

**(b) 乙被否決，而理由是結構性的。** 「把 `to_nlang` 的逐字輸出規範下來」
會讓**每一個排版決定永久成為 Layer 1 破壞性變更**——換一個空白就是換所有 Thunk 的位址。
**一個語言不該把排版鎖進身分。**

**(c) `%id` 是第二個出口，而這是連續第二弧由交付自己找到的。** Q-050 與本弧皆然
⟹ **凡動身分編碼，`hash_recursive_with_salt` 要一起看**，否則 I1 只修一半。
**(Q3)** `Thunk` 與 `Code` 共用**同一張**表，**沒有第二份**。

**(d) 基線全綠與 Q-050 同形，而補償要求第 3 點抓到了驗收方上一弧的錯。**
Q-049 驗收方**跳過了「標準根含不含 `Code`」那一步量測**而推錯了結論；
本弧把同一步寫成交付的必答，**交付量了，0 次**。

**(e) 本弧真正的重量在 D72。** 全樹 ×3 三輪一致三支紅，皆屬 Q-038 的前哨兵夾具
——**`oo v0.20.0` 真二進位所建、其 README 逐字禁止重建**。
〔量，四個真二進位〕v0.53.0／v0.54.0／v0.55.0 **皆打得開**，本版 `#caid_mismatch`
（`16ba5683…` vs 重算 `cef5e484…`）⟹ **本弧是第一個吃掉它的弧**（它含 `Thunk{expr: Atom(Int 1)}`）。
**用戶裁 D72 ＝ 甲＋丙。**

**(f) 而「三支都紅」看起來像一件事，逐支讀過失敗訊息之後是三件。**
**r3／r5 的宣稱其實還成立**（r3 栽在包山包海的 `!contains("unavailable")`，
而它真正要查的那一行仍讀 `self-contained (pre-sentinel)`；r5 的 migrate 諸項全過，
只有尾巴的「歷史仍讀得到」失敗）⟹ **兩支是探針精度問題，收窄後保住**；**只有 r1 被殺掉**。
**⟹ 重界定 r1 時量到一件比預期好的事**：`evolve`／`commit` 在該倉上**也被具名拒絕**、`HEAD` 不動
⟹ **那是 r1 那句宣稱最強的形式：那次提交根本不發生。**
**⟹ 教訓**：**別把一組同時紅的測試當成同一個成因**——三支的失敗行不同，而其中兩支的宣稱沒有壞。

### 規格收尾（驗收方）

*   **`REAL_03` §6.2** `0x17` 一列酬載第一項由「`[expr: 字串]`」改為「`[expr: <expr>]`（Expr 節點表）」，
    並新增一段按語：為什麼不是「把 `to_nlang` 規範下來」，以及本紀元吃掉了什麼。
*   **`REAL_03` §6.2 表上自此沒有一列是「算不出來」的**（`Code` v0.54.0／`Thunk` 本版）。

### 掛帳

*   **D72 丙那一卡有時效**：每一次動到前哨兵夾具所含值種類的身分紀元，都會再吃掉一塊；
    它還含哪些值種類**未清點**。
*   **O88 未裁**：`Float`／`Complex` 的定點編碼有損（`Code`／`Thunk` 的原子沿用值表）。
*   **兩列同族待裁**：`=` 對 Thunk 強制求值而位址內涵（與 α-等價同）；
    **`Code` 沒有這個不同調**（D71 裁內涵，而 `Code` 的 `=` 也是內涵的）。
*   **「哪些純式子該留成 Thunk」**：〔量〕`v: 1 + 1` 留、`v: ~%Math./add (1,1)` 不留
    ⟹ D46 ① 是否半落地，未知。

## Q-053 — 需要一個二進位才成立的證據（2026-09-22，**無交接：全部由驗收方完成**）

### 這一弧治的是什麼

D72 丙：「趁那件前哨兵文物還說得出話，把它證得到的東西記下來。」**偵察把這個問題本身推翻了，
而推翻的方向是好的。**

**⚠ 本弧沒有引擎施工。** 四項射程全是儀器與文件，而**探針是驗收方的工作**
⟹ 交出去等於把唯一不得交出去的東西交出去。**故無工單、無交付方、無修補回合。**

### 偵察的三個讀數

**(a) 值種類清點（前一弧掛帳說「未清點」，本弧清完）**〔量，逐節點走那 67,913 B 的 JSON〕
`Combo` 291／`Atom` 562／`Thunk` 2，**其餘八種 `Value` 全部 0**；
`AtomKind` 只有 `Tag` 294／`Str` 259／`Int` 8，**其餘十三種全部 0**。
**對照組**：`data` 的欄位名共 12 種，與變體名撞名者 **0** ⟹ 計數沒被欄位名灌水。
**⟹ 沒有 `Float`**，故 O88 不會由該路徑碰到它。**但這句話要收窄**：物件是 format 2 的 JSON，
摘要是**讀回來再用 `bn_serial` 重算**的 ⟹ **它含的種類只框住「種類專屬」的紀元，框不住全域的**
（標記重新編號、長度編碼、欄位序）。

**(b) 它可以重生，而且是逐位元組的**〔量〕`/home/gali/nlang-baselines/v0.20.0-target/debug/oo`
（真 `oo v0.20.0`）重跑 `app: { k1: 1 }`：根物件 `cmp` rc=0，同為 67,913 B、同摘要 `16ba5683…`、
檔案 `sha256` 兩邊皆 `95dd69bb…`。**對照組**：commit 物件 `cmp` rc=1（時間戳）⟹ 量測確實碰到了東西。
README 那句「no such binary ships with this repo」是真的，**而它說的是 repo**；
它常被讀成「不可重建」。⟹ **時效性沒有消失，它換了對象**：不在版本控制裡的是**那個二進位**
〔量〕`/home/gali/nlang-baselines/` 不在任何 git repo 之內。**位元組是耐久的那一份，二進位不是。**

**(c) 引信也換了對象，而是驗收方自己三天前埋的**：`a_commit_that_closes_the_door_probe_test.rs`
的 r1 寫死了 **`cef5e484`——「本引擎現在會重算成什麼」**。⟹ **下一次被吃掉的不是文物，是那一行字串常數。**

### 落地的四項

1.  **新探針 `evidence_that_needs_a_binary_probe_test.rs`（6 支，全部不經引擎驗摘要）**：
    e1 根物件佔 67,913／68,526 B（**99.1%**，＝§6.8 第一段所述形狀）；
    e2 **沒有任何 `masa_ref` 是 `Digest`**（＝自足，§6.8〔適用範圍〕那款的判準）；
    e3 值種類封閉清單（＝下一次紀元的射程）；e4 HEAD→commit→root 三者摘要自洽；
    e5 **孤立的引信**；e6 編碼下限紅線。
2.  **r1 拆引信但不藏**：`cef5e484` 換成形狀斷言（新 helper `digests_named_in`：具名兩個**不同**摘要，
    其一為 `16ba5683`），字面值移進 e5 **單獨命名**⟹ 下次它燒掉時，**失敗的測試名本身就說出成因**。
3.  **夾具 README** 補記重生法、逐位元組相同、以及重生器不在版本控制裡。
4.  **編碼下限紅線**（用戶裁「可併」）：〔讀 `storage.rs:166,211`〕
    `MIN_READABLE_STORE_FORMAT_VERSION = 1` … `OBJECT_ENCODING_VERSION = 5`，
    拒絕訊息逐字印出該範圍 ⟹ **紅線是一行機械不變式：那個下限不得上升**，由 e6 釘住。

### 三件值得記住的

**(a) 校準抓到的是驗收方自己探針的機制錯誤。** e6 第一版把 `objects.format` 寫成 `99`
——**被宣告解析器在更早一步就拒了**，從未抵達本測試要查的範圍檢查（正確拼法是 `encoding=99`）。
⟹ **「探針綠了」與「探針量到了它宣稱在量的東西」是兩件事，而這次差別在一個字串前綴。**

**(b) 六支全綠者逐支以突變證明會紅**（故意改壞 → 必須變紅，六項全 YES）。
而 `e4` 那一輪的分母是 **2 而不是 1**——測試名篩選字串 `e4` **也命中了 `e5`**，
因為 `cef5e48`**`4`** 裡有 `e4`。⟹ **任何聚合都要印出分母**，這次分母自己會騙人。

**(c) 一個位元組級的事實，不會因為讀它的人換了算法而改變。**
§6.8 上段引的 `16ba5683…` **沒有因為 v0.56.0 而過期**——移動的是「今天的引擎對那些位元組會算出什麼」，
不是「當年的引擎寫下了什麼」，而該款引的是後者。**這就是把證據從二進位搬到位元組的全部理由。**

### 驗收數字（驗收方自量）

全樹 ×3 `--release --no-fail-fast`：三輪**完全一致** **238 target／2252 passed／0 failed／`^error` 0／cargo rc=0**；
〔先證明量測碰到了目標〕每輪逐檔確認 `evidence_…` **6/6**、`a_commit_that_closes_the_door` **9/9**。
分母自洽：上次切版 2246 → 2252，差 **6** ＝新探針支數。conformance **162／162** rc=0。
**diff 純度**：三檔，**引擎原始碼零變更**，**文物位元組 `oo_dir/` 零變更**。

### 規格收尾（驗收方）

*   **`REAL_03` §6.8** 新增〔2026-09-22 證據形式更正，D72 丙〕：本款證據自此不需二進位在場，
    並記 `16ba5683…` 的重新驗證、證據檔位置、值種類封閉清單與其射程界線。
*   **`meta/VERSIONING.md` §7**（同日另一條線）：標籤形式一律 annotated，含 §7.1 誠實記帳。

### 掛帳

*   **前一弧的「還含哪些值種類未清點」已結**（見偵察 (a)）。
*   **新**：`/home/gali/nlang-baselines/` 不在版本控制內，而它是 v0.20.0 之類舊二進位的唯一住處。
    **這不是本弧能修的**（把二進位進倉是另一個決定）⟹ 已在夾具 README 明說，並入 Inbox。
*   **同儕准入排序那一列**仍在 Inbox，**關鍵一步仍未量** ⟹ 只能先開偵察。

## Q-054 — 一把讀不到的金鑰被讀成沒有金鑰（2026-09-23，零修補回合；**驗收方修補一次，對象是自己的探針**）

### 這一弧治的是什麼

`node_id_if_present` 與 `init` 的兩個讀取都用 `Identity::load(..).ok()` ⟹ **三態塌成二態**
（不存在／存在但讀不到 → 同為 `None`）。而 `peers.rs:319` 的 `restore_asserted` 把 `None` 讀成**身分不符**
⟹ 每一筆記錄的斷言半邊整個被丟棄、`admission_seq` 歸零、路由索引未播種
⟹ **`None` 自己製造出平手，再以「只由對方決定」的方式打破它**——正是 `REAL_02` §5.1.2 那條
**被判為不可達而刻意不設探針**的 MUST NOT。

### 交付

`Identity::load_if_present`：不存在 → `Ok(None)`；存在 → Q-051 已裁的有界等待；**仍讀不到 → `Err`**。
`init` 的 948／957 **併成一次**；`node_id_if_present` 同等並快取遲到的成功。
〔交付量〕永久損壞金鑰的成本是**一次** 100 ms（完好 13 ms／0 B 113 ms／20 B 116 ms），不是三點各一次。

### 驗收數字（驗收方自量）

探針 **10／10**（含驗收方新增的 `r5`）；conformance **162／162**。
全樹 ×3 三輪一致 **239 target／2262 passed／0 failed／零 `VOID READING`／cargo rc=0**。
**身分紅線**（v0.56.0 基線二進位 vs 本建置，**排除含時間戳的 commit 物件**）：
`x: 0` → `31745ef0`、`v: 1 + 1` → `f4f32e7b`、標準根 → `7038e250`，**三者皆未動**；對照組活。

### 四件值得記住的

**(a) 驗收方的探針有一道守衛極性寫反了，而交付沒有去動它。** `observed_mid_write` 斷言 `read_done < wrote_at`
——**一個會等的讀者必然在寫入者之後結束** ⟹ 它作廢的**正好是修好的狀態**，永遠不可能變綠。
我只拿壞掉的引擎校準過它（那時它永遠不開火）。交付印出 `VOID READING` 並回報、附上 `Saw Some(<CAID>)`
——**那是正確的處置**。修補：移除守衛，**新增 `r5`**（永不補完的空金鑰必須先花掉預算），
因為 `r1`／`r2` 只斷言結果、分不出「等過」與「剛好慢到錯過視窗」。
**⟹ 新紀律：校準要兩極都做**——不只「弄壞期望它會紅」，還要「程式對了它會綠」。
〔量，`git worktree` 於 `3a1927b`〕修好的探針在修補前 **5 綠 5 紅**（不是 VOID），修補後 **10 綠**。

**(b) 一條不設探針的 MUST NOT，其「不可達」本身是一個宣稱，而宣稱需要被量。**
`seat_order` 那一弧把 C′ 判為不可達的前提（收受順序為全序）不涵蓋讀不到本節點身分的情形——
而那時平手是**實作自己製造的**。〔量〕兩個持有不同身分、皆讀不到的節點對同一批記錄算出**逐字元相同**的順序。

**(c) 驗收方第一次的身分紅線比錯了東西**：比的是 `commit` 物件摘要，那含時間戳，本來就會不同。
**先證明量測碰到了目標**——這次是在寫進帳之前抓到的。

**(d) 驗收方在 O91 裡記下的那件事**：Q-051 我以錯誤理由偏好乙、交付更正過；
三天後我原地推導出同一個乙（命名戊）並差點再偏好一次。兩次抓住它的都是同一支探針 R1。

### 規格收尾（驗收方）

*   **`REAL_02` §4.1.1** 新增 MUST「**存在但讀不到，不是不存在**」（D73），含判例、可用性代價、
    與 §5.1.1「缺席即拒絕開啟」之同形，及自陳缺口（身分位置無法解析的那條路）。
*   **`REAL_02` §5.1.2** 平手那條 MUST NOT 補判例（曾可達，且可達方式與被判不可達的理由正面相反）；
    身分比對補 MUST「**『不符』只指讀到了，而且是另一個**」。

### 掛帳

*   **身分位置無法解析**（相對 `OO_NODE_HOME`、無 `HOME`）⟹ `init` 仍以「尚無節點身分」繼續，**C′ 在那條路上仍可達**。
    已自陳於 §4.1.1，待裁。
*   `RoutingIndex::format_cli` 為死碼，路由表無本地出口（Q-054 開卡時入 Inbox）。

## Q-055 — 一次拒絕，被寫成了一個答案（2026-09-23，**兩個修補回合，兩個成因都在驗收方**）

### 這一弧治的是什麼

指令做不成自己的工作時，在一個面說出來、在另一個面否認，或說成另一件事。
**最重的一個**：`eval`／`inspect` 的 `Ouroboros::init(..).unwrap_or_else(|_| new_in_memory())`（自 2026-05-24 起）
吞掉**每一種**初始化失敗、換上空儲存 ⟹ 存在而打不開的儲存（`encoding=99`、D73）裡，
一個確實在裡面的提交「找不到」、一個確實存在的位址回 `#missing_key`——**與哪裡都不存在的位址逐字同形**；
D73 在 `eval` 上被繞過。其餘：`status` 說讀不到而 rc=0；`migrate` 動手後才說代價、只說一部分、沒做卻說做了；
兩個拒絕說宿主的話（serde 的 `line 1 column 1`；D73 文字裡的 `KeyRejected(…)`——**Q-054 驗收漏看**）。

### 交付（e2831a3 → R-1 7187b95 → R-2 9b6ec16）

`engine_or_ephemeral`：初始化失敗時**只在沒有耐久儲存**（無 `format`／`HEAD`／CAS 物件；`.oo` 不可統計算「有」）才換暫時儲存。
`status` 讀不到工作集即 `bail`。`migrate`：兩份宣告都已是本引擎所寫者才說「沒有改變」；
代價句**先印並 flush 再寫**，名單依**兩份宣告**由各標籤常數算出。注入檔與 D73 的拒絕改為引擎的話。

### 驗收數字（驗收方自量）

探針 **17／17**（含驗收方新增 r9／r10／r11）、`nothing_here…` **7／7**；conformance **162／162**。
全樹 ×3 三輪一致 **240 target／2279 passed／0 failed／`^error` 0／cargo exit 0**。
身分紅線 `x: 0` → `31745ef0`、`v: 1 + 1`／`v: 1+1` → `f4f32e7b`、標準根 → `7038e250`，**皆未動**。
**代價句**：七個起點、21 個真二進位（v0.20.0、v0.21.0、v0.22–v0.27、v0.32–v0.44），倉由真建立者造——**七句與實測區間逐一相符**。

### 值得記住的

**(a) R-1：射程只寫了半個不變式。** I1「沒改就不說改了」被做得字面正確（只看 layout），
一個 `layout=5`／`encoding=4` 的半途倉從此**沒有任何明示動作能完成**，而 v0.57.0 做得到。
**寫禁止句時，同時寫它不得奪走的正面行為。**
**(b) R-2：量測範圍被寫成事實的邊。** 工單寫「〔量〕鎖在門外的是 v0.40.0–v0.43.0」——那次只跑了 v0.40.0 以上。
實際下界隨編碼是 v0.22.0／v0.26.0／v0.36.0，裸數字更早。**且探針放過了它**：判準接受 v0.44.0，
而句子結尾「v0.44.0 and later still open」就含它。
**(c) 一支舊探針的 REACH 騎在本弧的缺陷上**（`nothing_here…::g3` 的注入 `{}` 不是任何佈局的注入，
靠 `status` 說謊才綠）。交付回報而不改——**正確處置，第三次**（Q-054 的極性、Q-055 的 g3）。
**(d)** 交付靠「`init` 先寫 `.oo/format` 再讀節點金鑰」才讓無儲存目錄也守 D73——**一個順序，不是一個不變式**，由 r10 釘住。

## Q-057 — 一筆提交就是一個值（2026-09-24，**兩個修補回合；三項中兩項源頭在驗收方，同一個錯的量法**）

### 這一弧治的是什麼

提交的位址是手工挑欄位算的（`[父摘要] ‖ 根摘要 ‖ 種類 ‖ 來源* ‖ 目標* ‖ format!("{:?}", meta)`），
於是（Q-056 量到）授權裁決、來源／目標的分界、根位址的譜特徵都在位址外，而整個位址依賴 Rust 排版與 Unicode 表。
**D74（用戶「甲」）**：提交就是一個值，位址照它在磁碟上那個 n/ 值算；既有提交不改寫；**D74 ②** 舊提交位址外的欄位不以事實口氣呈現。

### 交付（44cbe32 → R-1 8b9dda1 → R-2 8954d72）

`layout=6`（佈局軸：物件位元組不變，變的是 `HEAD` 與 ○ 註記所指的算法）。新提交位址＝框線下本文經**值解碼器**讀出之值的 `content_hash`；
選擇子是位址版本（v1 舊式／v2 新式），只有摘要的引用「舊式先、對上即停」；v2 提交位址三者全比；
舊 refine 授權印 `unattested`；`migrate` 代價上界 v0.58.0。

### 驗收數字（驗收方自量）

探針 **13／13**、Q-055 檔 **17／17**；全樹 ×3 **241 target／2292／0／exit 0**；conformance 162／162；
值的位址（`x: 0`／`v: 1 + 1`／標準根）**皆未動**。〔真二進位〕v0.44.0–v0.58.0 對 `layout=6` 以「宣告看不懂」拒絕；
v0.58.0 讀寫新引擎續寫的 `layout=5` 儲存 rc=0。40 筆 `log` 1.9×（第一版 14×）。

### 值得記住的

**(a) 一個錯的量法，兩次被做成機制。** r1 以「對本文**求值**後的 `identify`」定義位址；求值得到欄位皆為 Thunk 的 combo，不是磁碟上的值。
第一輪交付因而每驗一筆提交就求值（14×、位址成為求值器的函數）；修補回合交付改了 `identify` 本身去對上它。
**交付該寫進「工單哪裡是錯的」，而不是改儀器；但把儀器放在可以改的地方、又沒有釘住它的，是驗收方。** 修法：量法改為儲存自己的值解碼器；g5 釘 `identify`。
**(b) 開卡時沒有 grep 其他釘了 `layout=5`／v1 提交位址的探針**——交付改了 8 檔（只跟著格式），受理，但那是工單該列的。
**(c) v2 提交位址只比摘要**（交付的）：F3 換了一層又回來，違反 §6.6 既有 MUST；r7 釘住。

## Q-058 — 只有簽章承載得了的裁決（2026-09-25，**一個修補回合，成因在驗收方**）

**缺陷**：D74 後新式提交的授權字樣在位址內——擋得住竄改、擋不住偽造〔量，v0.59.0：鑄一筆位址自洽、字樣 `verified` 的未簽精煉，`log` 逐字印出〕。
**D75**（用戶「甲」）：讀者只呈現讀取時重驗的簽章（是誰簽的），不呈現存下的字樣、不宣稱寫入時的白名單成員資格；舊式提交的簽章同樣可重驗。
**D75 ②**（用戶「甲」）：為兌現 `SPEC_10` §2.5「未驗證必須留痕且可區分」，新式提交把寫者的字樣標成寫者的記錄並列。
**交付**（1f52139 → R-1 92f9a47）：`authority::signature_signer`（只做 Ed25519、不查登記）；`log` 的 `read_authority_line`；`refine --sign` 多印 `Refine signer:`。
**驗收數字**：探針 9／9；全樹 ×3 **242 target／2301／0／exit 0**；conformance 162／162；值位址未動。
**值得記住的**：**擬裁定選項之前沒有去規格 grep 那個概念**——`SPEC_10` §2.5 同節早有「可區分」與「簽署對象是 Commit 的 CAID」兩條 MUST；
前者衝突以 D75 ② 調和，後者（引擎只簽來源／目標，簽章可被抄進另一筆提交）入 Inbox。

## Q-059 — 簽的是這筆提交（2026-09-27，**一個修補回合；兩項，一項在交付、一項在驗收方**）

**缺陷**：`SPEC_10` §2.5 規定簽署對象是提交本身，引擎只簽 `refine:` ＋ 來源與目標〔量，v0.60.0：翻寫者的字、改訊息、搬進另一倉——`log` 都照舊點名簽署者〕。
**D76**（用戶三題皆「甲」）：舊式簽章照它簽了什麼呈現／拿掉 `authority.timestamp`／推進 `layout=7`（`REAL_02` §5.1.1）。
**互通定義**：`payload = "refine-commit:v1:" ++ CAID(提交之值去掉 refine.authority)`，探針以 `ring` 直接驗、不經引擎。
**交付**（6da0e09 → R-1 8444173）：`authority::sign_commit`／`signature_coverage`（整筆 → 舊式 → 驗不過）；`Universe::refine` 多一個 `signer`，
`layout=7` 在 V 定案後簽；`log` 印 `(commit)`／`(sources and targets)`；`migrate_cost` 的代價表延到 v0.60.0；`STORE_LAYOUT_VERSION=7`；`AuthorityInfo.timestamp` 移除。
**驗收數字**：探針 16＋1 全綠、Q-058 9、Q-057 13、Q-055 17；全樹 ×3 **244 target／2318／0／exit 0**；conformance 162／162；值位址未動；
真 v0.60.0 對 `layout=7` 具名拒絕（rc=1），新引擎讀 v0.60.0 的倉 rc=0。
**值得記住的**：R-1 兩項同一形——**不變式寫對了，探針比它窄**。I1 寫「成員資格＋密碼學」，探針全走 CLI，而漏洞只在函式庫 API 上（帶進來的亂碼簽章被記成 `verified`）；
I4 寫「每一個被點名的引擎」，r8 只用兩個 `contains`。寫完探針要逐條問：「只滿足探針而違反不變式的實作長什麼樣？」

## Q-060 — 說出來的就是發生的事（2026-09-27，**一個修補回合；其第一項是驗收方偵察漏掉的**）

**先量類別**：`.oo/` 下每一個耐久路徑（加身分檔、節點金鑰目錄）逐一不可讀／不可寫 × 17 指令，另量網路路徑 ⟹ 13 個成員、四種形狀（宿主表示／沒發生的理由／三面不一致／沒記的欄位當事實）。
**D77** `#peer_unreachable`（連線沒建立）；**D78** `#peer_closed`（連上後在回答前關閉）——`REAL_02` §3.2.2 第五、六列，與 `#peer_timeout` 三者可分，皆不入完整性紀錄。
**交付**（694a264 → R-1 715c6e2）：`operator_io_reason` 延伸到身分／節點金鑰／`discovery.n`／聽埠／`advertise`／`atomic_write`；`CommitLock` 說 `cannot lock`；`refuse_raw_os` 刪除；
`save_staged` 在 ○ 寫不進時撤回注入；discover 先寫目錄；`inspect` 印 ○ 上的祖先；`gc` 讀不到 `HEAD`／○ 即拒絕；`fetch`／`discover`／`find-node`／`advertise` 的傳輸失敗三分。
**驗收數字**：探針 23／23；全樹 ×3 **245 target／2341／0／exit 0**；矩陣 340 格零外洩、零遺失；conformance 162／162；值位址未動。
**值得記住的**：**`gc` 讀不到 `HEAD` 就刪光歷史，自 v0.55.0 起**——偵察矩陣只分類了文字與離開碼，這一格 rc=0、字句平靜，驗收時補上前後狀態比對才看見。
**一格的判準要三面：說了什麼、離開碼、磁碟上變了什麼**——正是我寫給交付方的 Q-055 不變式，而我的儀器只量了兩面。`HEAD` 缺席的那一半仍開著（規格沒有 `gc` 的根集合）。

## Q-061 — 丟了的 context 不是空的 context（2026-09-27，**零修補回合**）

**缺陷**：〔量，v0.61.0／v0.62.0〕`HEAD` 缺席時 `gc` 刪光歷史；`commit` 長出新的創世鏈，下一次 `gc` 合法地刪掉舊歷史；`status`／`log` 說沒有歷史。
**D79（丙′）**：`gc` 照 `SPEC_08` §6.2.1（放棄邊仍可回收）；`HEAD` 讀不到或缺席而 ○ 記著提交 ⟹ 具名拒絕。依據 `commit.md` §1.12（候選）：HEAD 是 context 的「點」。
**驗收方依量測把射程延伸到所有相對於 context 的指令**（只修 `gc`，第二條路照樣刪歷史）；回頭路 `rollback` 保留。
**交付**（9bcd541）：判準讀 ○ 的 `commit:` 註記；`status`／`log`／`evolve`／`commit`／`gc`／`refine`／`squash`／`repl` 拒絕並點名 `rollback`；與 context 無關者照常。
**驗收數字**：探針 10／10；全樹 ×3（見 WORK_QUEUE）；context 遺失 × 18 指令矩陣：拒絕者儲存逐位元組不變、`rollback` 只寫 `HEAD`；Q-060 注入矩陣 340 格無回退；conformance 162／162。
**值得記住的**：**§1.12 是一則候選讀法，而它的第一個預測（「相對於 context 的指令」那一欄）在開卡當天被量證**——`commit` 那條第二路是讀法先說、量測後到。
另：驗收方擬選項時先寫了「規格沒有 `gc` 的根集合」——漏 grep `SPEC_08`；真正的缺陷是第 2 條靠的 `parent` 已退役。

## Q-062 — 一顆知道自己站在哪裡的存檔點（2026-09-28，**兩個修補回合，兩次都錯在驗收方**）

**缺陷**：〔量，v0.63.0〕○ 只記工作集快照——鏈在提交邊界往回走；判準 (a) 比上一顆 ○ 的位元組，已提交且相同的再注入照鑄；○ 說不出站在哪一點。
**D80（用戶 Q5 甲＋Q4 甲）**：注入／提交 ○ 記 context（點＋提議）；(a) 比格上的位置。**D80 ②（甲）**：「之前」＝注入前的實際位置。依據 `commit.md` §1.12（候選）。
新欄位是 `layout=7` 宣告不了的形 ⟹ 依 `REAL_02` §5.1.1 推進 `layout=8`（破壞性）。
**交付**（09bd609 → R-1 5f69f3c → R-2 5be6390）：○ 框線加 `point:`（寫下當下讀 `HEAD`）；(a) 比 `HEAD` 的根 ⊓ 注入前／後的工作集；`layout=7` 照舊寫舊形；代價表延到 v0.63.0。
**驗收數字**：探針 14／14；全樹 ×3 見 WORK_QUEUE；v0.63.0 對 `layout=8` 具名拒絕；代價句逐起始狀態皆對；conformance 162／162；值位址未動。
**值得記住的**：**比較式的不變式要寫出兩邊，而且「之前」預設取實況**——R-1 沒寫跟什麼比（交付比了點的根，r1 只量了工作集為空那條路）；
R-2 補寫成「前一顆 ○ 所記」，而 rollback 改實況不寫記錄（D55）。兩次都是驗收方的字，交付兩次都照字面做對了。

## Q-063 — 比它的存檔點還老的歷史（2026-09-30，**零修補回合**）

**缺陷**：〔量，v0.64.0〕D79 只認 ○ 上的 `commit:` 註記（D52 起）。真 v0.40.0（有框，`layout=2`）與真 v0.35.0（JSON，`encoding=4`）的倉移走 `HEAD` ⟹ 讀成誠實的空 context：`gc` 刪光 5／5、3／3，遷移後亦然；`commit` 長出新創世鏈。
**D81（用戶甲）**：證據是**儲存宣告過提交**——○ 註記，**或**引擎讀得出是 Commit 的物件；類別由寫入者的框／編碼宣告，不由內容推。開卡偵察擴出 JSON 年代與「內容像提交的值」陷阱（`~%Engine./save`）。
**交付**（06d18aa）：只改 `savepoint.rs` `records_a_commit`（先看 ○ 註記，再掃 `.oo/objects/sha256/`：框後是 ` commit` 即交 `decode_commit`，無框者以 `Commit` 的 serde 解碼器）；拒絕句改為「the store records a commit」；讀不到的物件具名拒絕（§6.6），提交框解不開亦然。
**驗收數字**：探針 13／13；全樹 ×3 **248 target／2378／0／exit 0**；conformance 162／162；值位址未動。
**狀態矩陣**（6 種儲存 × 17 指令，逐格比對 `.oo/` 全檔雜湊，與 v0.64.0 逐格 diff）：變化**只**出現在預期的格子——三種丟了 context 的倉，8 個相對於 context 的指令由「答空／寫入／刪光」變為具名拒絕、儲存不變；誠實空倉（含像提交的值）逐格無變。
**唯一的新行為**：`HEAD` 缺席的誠實空倉裡有讀不到的物件 ⟹ 相對於 context 的指令一併拒絕（`cannot read store objects: permission denied`）——交付 Q3 自陳，依 `REAL_03` §6.6，已寫進 `SPEC_08` §6.2.1 為 MUST 並揭露後果。
〔strace〕`HEAD` 在時不開物件目錄、物件讀取數與 v0.64.0 相同 ⟹ Q2 的「在場的點不付代價」成立。
**值得記住的**：偵察先量**所有**讀得了的舊編碼（JSON 年代原本不在裁定的敘述裡），並在探針裡放一個**正確實作不會踩、看內容的實作必踩**的陷阱——兩極都校準（參考實作全綠、看內容的變體 g4 紅）之後，交付零回合。

## Q-064 — 沒有宇宙的地方（2026-09-30，**零修補回合**）

**缺陷**：〔量，v0.65.0，空目錄〕17 個指令中 14 個建出宇宙，四個同時說假話（`migrate`「Nothing was changed」、`inspect`「not found in local store」、`commit` 失敗仍建、`run` 自述不寫工作區）。併入：只有提議而缺宣告的倉被讀成新倉、`status` 補寫目前佈局（v0.27.0 起，`REAL_02` §5.1.1 既有 MUST）。
**D82（乙）**：讀不寫；需要宇宙者具名拒絕 rc≠0；不需要者照答不寫；只有 `evolve` 建宇宙。**D82 ②（甲）**：管宇宙不管目錄，節點設定可先於宇宙存在。**D82 ③（甲）**：無宇宙時 `save` 答 ⊥ `#no_universe`。
**交付**（da89d03）：述詞 `universe_content`（`format`、`HEAD`、`staged`、`effect_pending`、`pin_pending`、`abandoned`、`objects/`／`injections/`／`savepoints/` 下任一檔）；CLI 三種引擎（需要宇宙／保留節點設定＋暫時值倉／建立者）；刪 `engine_or_ephemeral`；`#no_universe` 載體 ⊥、rc=0。
**驗收數字**：探針 13／13；全樹 ×3 **249／2391／0**；12 形狀 × 9 指令與 v0.65.0 逐格 diff，變化只在預期格子；conformance 162／162；值位址未動。
**值得記住的**：**開卡校準在參考實作上跑了全樹，而那是本弧真正的偵察**——新探針 13／13 只證明驗收方的讀法做得出來；全樹 207 紅才揭露驗收方把 `node` 家族歸為「需要宇宙」**超出裁定字面**（⟹ D82 ②），第二次 8 紅揭露「無宇宙也要讀節點設定」（⟹ 工單 I3）。
既有測試 26 檔由驗收方預先修訂並兩邊驗證（基線 344 綠＝修訂不改變所量；參考實作 344 綠＝只因這一條而紅）⟹ 交付零回合、未碰任何測試。

## Q-065 — 沒有落地的東西（2026-09-30，**一個修補回合，成因一半在驗收方**）

**缺陷**：〔量，v0.66.0〕放棄記錄讀不到 ⟹ `rollback` 覆寫它、`commit` 丟掉它再刪檔；注入目錄不可寫 ⟹ 提交回報成功而工作集沒被消耗；宿主拒絕寫入 ⟹ `save` 答 `#conflict`、`write_file`／`append_file` 答 `#none`；同儕目錄 append 無 fsync。
**D83（用戶甲）**：宿主拒絕一次寫入 ⟹ ⊥ `#unwritable`。其餘皆既有 MUST（`REAL_03` §6.6、`SPEC_08` §6.2 R1、`REAL_01` §4.1.1、Q-060 I2）。
**交付**（f4c876f → R-1 d188df9）：放棄記錄與同形讀取（`pin_pending`、`effect_pending`、legacy `staged`、注入）讀不到即拒絕；提交落地前確認注入目錄可清；三個寫入內建 ⊥ `#unwritable`；同儕 append `sync_all`；清除錯誤不再丟掉。**R-1**：`commit`／`squash`／`refine` 寫提交 ○ 失敗即還原 `HEAD`；`evolve` 位置比對失敗即撤回注入。
**驗收數字**：探針 12／12；全樹 ×3 **250／2403／0**；9 記錄 × 4 指令注入矩陣與 v0.66.0 逐格 diff；strace 證 fsync（含對照）；conformance 162／162；值位址未動。
**值得記住的**：**R-1 那一格 v0.66.0 就有**——savepoints 讀不到或寫不進時，提交回報失敗而 `HEAD` 已移到沒有 ○ 的提交，下一次 `gc` 刪掉上一筆提交。
工單的 I1／I2 涵蓋它，**探針沒有**：開卡時驗收方只點量了放棄記錄與注入目錄，整張「記錄 × 指令」矩陣留到驗收才跑。⟹ **類別不變式要在開卡時跑整張矩陣**（記憶已記）。
**已知殘留**：確認可清除到實際清除之間的時間窗內權限改變 ⟹ `HEAD` 寫回而提交 ○ 已寫下（交付自陳，未量）。

## Q-066 — 由 HEAD 決定的落地（2026-10-01，**零修補回合**）

**缺陷**：〔量，v0.67.0，以「正常操作後放回崩潰會留下的檔」重構〕會移動 `HEAD` 的多步操作在崩潰之下不原子：S2（`HEAD` 已移、○ 未寫 ⟹ `gc` 刪上一筆提交）、S3（注入未清 ⟹ 無關提交被要求 pin 並標 `pin`，Inbox 第 99 列換了入口後仍在）、S5（放棄記兩次）、S6（提交宣稱放棄了自己的上一筆）。規格早有 MUST（`SPEC_10` §4.1、`REAL_01` §4.6）。
**D84（用戶丁）**：`HEAD` 是唯一的提交點，讀取一律以 `HEAD` 推導；不做日誌。**原建議的意圖日誌被用戶一句「很像做 logging」擋下**，改案後先偵察可行性再裁（無格式變更 ⟹ 非破壞性）。
**交付**（62993b7）：提交 ○ 移到 `set_head` 之前（`commit`／`squash`／`refine`）；`load_staged` 逐注入判位置、已持有者不折不帶 pin；提交讀放棄檔時走 `HEAD` 歷史剔除已記與 `HEAD`／祖先；`rollback` 順序未改、S6 靠 (iii)。
**驗收數字**：探針 10／10；全樹 ×3 **251／2413／0**；strace 證 savepoints → HEAD（v0.67.0 相反）；conformance 162／162；值位址未動。
**值得記住的**：(1) **開卡即跑整張矩陣**（上一弧的教訓）⟹ 交付零回合。(2) **參考實作的全樹抓到一支依賴舊語義的既有測試**，而它正是用戶接受之代價的一個實例（`y: @int` 疊在 `y: 5` 上不移動位置）——預先修訂、兩邊驗證。
(3) 一個設計裁定由用戶的一句直覺改寫：驗收方的建議照規格字面（WAL），用戶看出它違反專案自己的原則（第二份真相）。**規格的機制文字是可疑的，要求才是承重的**。
**記帳**：rollback 後第一次提交的歷史走訪線性（1000 筆 +1.7 s）；`~%Config` 回寫窗；舊 S2 殘留。

## Q-067 — 舊崩潰切斷的歷史（2026-10-02，**零修補回合**）

**缺陷**：〔量，strace，標籤建置〕v0.41.0 … v0.67.0 每一版提交都先移 `HEAD`、後寫提交 ○；在那個窗裡崩潰 ⟹ `HEAD` 停在一筆沒有 ○ 的提交，D52 之後祖先只記在 ○ 上 ⟹ 走訪斷在那裡，`gc` rc=0 刪掉切點之前的歷史〔量，v0.68.0，重構〕；殘留之上再提交，切點埋進中間，亦然；squash、refine 同一窗亦然。
**D85（用戶甲）**：自 `HEAD` 沿祖先走到一筆沒有 ○ 宣告的新式（值定址）提交 ⟹ `gc`（含 dry-run）具名拒絕、點名那筆。舊式提交不判（與 D52 前的創世提交同形）。
**交付**（00e3066）：判準掛在不跟放棄邊的那一趟標記上；`open_commit` 回傳 v2 位址而 ○ 的 `commit:` 集合不含它 ⟹ 拒絕；○ 目錄一次 `gc` 計劃讀一次（原本每筆提交各讀一次）；讀不到的物件在判斷途中點名拒絕。
**驗收數字**：探針 11／11；全樹 ×3 **252／2424／0**；I4 注入矩陣兩個引擎各格比前後 `.oo/`；conformance 162／162；值位址未動。
**值得記住的**：(1) **盤點時寫的證據被開卡前的量測改了兩次**——「`HEAD` 指的提交」太窄（殘留之上再提交，切點埋進中間），「被宣告而不可達」太寬（squash 正當地造出它）。兩次都是在出探針之前量出來的，交付因此零回合。(2) **變異測試抓到驗收方自己的一支空綠探針**：g4 初版在 rollback 後沒有提交，放棄沒進歷史，走訪碰不到切點——它對要守的那個變異是綠的。(3) **交付的事實陳述（Q4）更正了裁定的措辭**：未遷移的儲存在 v0.59 之後仍寫舊式提交，所以舊式窗延伸到 v0.67。
**記帳**：`gc` 隨歷史超線性（改前即是）；殘留之下 `log` 默默少顯示；錯誤分類兩種判法並存（字串前綴與 downcast）。

## Q-068 — 已在 HEAD 裡（2026-10-03，**零修補回合；驗收方另修一支既有探針**）

**缺陷**：〔量，v0.69.0〕一次提交發現內容已在 `HEAD` 裡，兩種途徑兩種說法：等鎖後工作集被拿走並落地 ⟹ `working set consumed`（真但不完備，`SPEC_10` §4.1.3 自陳缺口）；工作集裡的注入是 `HEAD` 已持有的 ⟹ `Nothing to commit`（與從未有東西的工作區逐字相同，違反同節「兩者必須可分辨」）。
**D86（用戶乙）**：仍是拒絕（rc≠0），兩者同一句、點名 `HEAD`；只在驗證過時說；沒有可提交內容的工作集仍答誠實的空。
**交付**（e674115）：`proposals_at` 記下有可提交內容的已持有成員；`commit` 取鎖前讀一次成員，取鎖後以 D84 (i) 同一判準對此刻的 `HEAD` 核對。
**驗收數字**：探針 7／7；修訂後全樹 ×3 **253／2431／0**；矩陣兩個引擎；conformance 162／162；值位址未動。
**值得記住的**：(1) **盤點的例子量錯了對象**——「A 帶走 B 的注入、B 再提交」是誠實的空（工作集屬於工作區），能收斂的是 C2；裁定實質不變，記入 D86。(2) **裁定改了兩句話，驗收方只 grep 了一句**：`a_commit_that_ate_what_it_never_read::r2` 以 `consumed` 當競爭訊號，機率型，參考實作那次全樹碰巧沒開火、交付第三輪開火——修訂為不看措辭的訊號。(3) **全樹在跑時不要同時跑並行量測**：那一輪旁邊正在跑 commit／refine 競爭，差點把成因歸給負載；分開兩極單跑 20 次才分清楚。(4) 交付 Q3 揭出 **`refine` 不拿提交鎖，並行時蓋掉剛落地的提交（30／30）**。
**記帳**：`refine` 與 `commit` 並行遺失提交（Inbox，建議下一張）。

## Q-069 — 一次一個寫者（2026-10-03，**兩個修補回合；R-1 成因在驗收方，R-2 一半在驗收方**）

**缺陷**：〔量，v0.70.0〕會移動 `HEAD` 的四個指令只有 `commit` 取提交區段（`.oo/format` 上的排他鎖）；並行時一方回報落地的提交被蓋掉、下一次 `gc` 刪掉它——`commit`＋`refine` 30／30、`squash`＋`refine` 10／10、`squash`＋`squash` 3／10、`refine`＋`refine` 1／10。`migrate` 以 rename 換掉 `.oo/format` 而不取區段 ⟹ 之後區段不再互斥（連 `commit` 之間）。**規格沒有要求 `HEAD` 的寫者之間有序** ⟹ 須裁。
**D87（用戶甲）**：四個寫者彼此可序列化；`gc` 維持獨佔聲明。驗收方開卡時把 `migrate` 納入射程（向用戶明說）。
**交付**（6102632 → R-1 a26b562 → R-2 2740c49）：`refine`／`squash`／`rollback`／改寫宣告的 `migrate` 在讀 `HEAD` 之前取同一區段；`CommitLock` 取到之後比對鎖住的檔與路徑上的檔（Unix dev+ino、Windows `GetFileInformationByHandle`），不同就重取；`commit` 在區段內重新 `init`。
**驗收數字**：探針 10／10；全樹 ×3 **254／2441／0**；Windows 交叉編譯 0 error；矩陣恰為依序結果；conformance 162／162；值位址未動。
**值得記住的**：(1) **R-1：驗收方的 r6 要求了可序列化不給的性質**——依序先 refine 再 squash，squash 正當地壓掉 refine；參考實作通過只因探針永遠先啟動 squash。交付在 §8.3 指出了（對），卻為了讓探針變綠改了 squash 語義、改寫既有 ○（不對）⟹ 撤回。**並行的結局探針：先列出每一種依序的結果，斷言取交集；校準涵蓋每一種啟動順序。** (2) **R-2：交付用了 nightly API，Windows 編不過**；交叉編譯 0 error 是先前弧立過的驗收項，**驗收方工單 §4 漏列**——已補進協定記憶。(3) 同一天第二次「機率型 × 只跑一次」（Q-068 的 `consumed` 是第一次）。
**記帳**：squash 讀到舊 `HEAD` 而蓋掉 refine 的遺失與依序結果在磁碟上不可分，探針不量；`gc` 並行仍為聲明的獨佔。

## Q-070 — 你所在的宇宙（2026-10-04，**零修補回合**）

**缺陷**：〔量，v0.71.0〕已提交 `a: 1` 的工作區裡 `eval '_.a'`、`run` 觀測 `b: a + 1`、讀 `_.a` 的測試全得 `_`——一次性求值跑在空白宇宙裡，而 `SYNTAX_03` §4.11「`_.` 是這個宇宙的根」沒有例外。`REAL_01` §1.1 記的 `--load`／`--commit` 從未存在。
**起因與盤點**：用戶要求先盤點指令設計 ⟹ `meta/oo/cli_surface.md` §6——2026-08-09 的草稿掛在 W10 上，W10 早出貨而無人解鎖；其後每則裁定各碰一角。
**D88（用戶）**：C1 一次性求值以 `HEAD` 的根起算／C2 工作集不算／C3 `--universe`（所有需要宇宙者）＋`--ephemeral`（只給一次性求值）／C4 `run` 不注入不提交；明示 `save` 寫物件儲存；`repl` 移出；C5 `evolve` 不改名（用戶，依 `SPEC_10` §2.2）。
**交付**（8c6e47e）：選擇器改寫儲存目錄（執行緒區域，`--ephemeral` 指向新暫存目錄並於返回時刪除）；三個一次性求值器走 `Universe::load`；`Ouroboros::log` 收 `base_dir`；改寫三個自述。
**驗收數字**：探針 14／14；全樹 ×3 **255／2455／0**；交叉編譯 0；conformance 162／162；值位址未動。
**值得記住的**：(1) **一份設計稿被它的前置條件擋住，前置條件達成後沒有人回來解鎖**——三則裁定（D64／D82／D84）各自碰到它而沒有一則回頭對照。(2) 開卡時驗收方改了自己的三處建議（C4 的 `save`、`repl` 的射程、`--ephemeral` 不給寫者），皆量到後向用戶明說。(3) **參考實作的全樹揭出一個裁定的後果**：`eval` 從 `HEAD` 起算之後就不再與 context 無關，丟了 context 時照 D79 必須拒絕——預先修訂 Q-063 g5 並向用戶明說。(4) 驗收方探針自己錯兩處（r6 空綠、r9 把排版當內容），校準時修掉。
**記帳**：`repl` 自 v0.40.0 起無輸出（Inbox）；`no universe here` 措辭；C6／C7／C8 留帳；Q-018 的 (a) 由 D88 解，(b)（`init` 形狀）仍在。

## Q-071 — 互動式的 eval（2026-10-04，**零修補回合**）

**缺陷**：〔量，v0.40.0 … v0.72.0 每一個標籤建置〕`oo repl` 對任何合法欄位都沒有輸出。〔量，除錯建置〕裸鍵剖析為 `FieldKey::Path`，列印只認 `Named`／`Quoted`，其餘 `_ => continue` 靜默跳過。
**D89（用戶甲）**：`repl` ＝互動式 `eval`（`HEAD` 的根、工作集不算、會話內累積、不注入不提交、兩個選擇器、沒有宇宙以空根作答）；其他模式的家是 `~%Repl`（用戶補充，`SPEC_11` §1.2）。
**交付**（55b43cd）：`run_repl` 改走 Q-070 的一次性路徑；列印窮盡 `FieldKey`——有座標印值，沒有座標說出來；展開印新出現的座標。
**驗收數字**：探針 11／11；全樹 ×3 **256／2466／0**；交叉編譯 0；conformance 162／162；值位址未動。
**值得記住的**：(1) **驗收方讀剖析器時看錯了地方**，以為裸鍵是 `Named`；一個除錯建置推翻——讀程式碼推出的成因，開卡前要量。(2) 參考實作只補了 `Path` 一種鍵形，工單標明「個案修法，不要照抄」；交付修了整個類別，並在 Q1 逐形列出答案——**Q1 因此揭出頂層點路徑鍵被靜默丟掉**（`SYNTAX_03` §46 明文等價於巢狀 Combo；至少自 v0.40.0）。(3) 探針初版三處錯（兩處在基線觸發空洞守衛、一處本該是守衛），校準時修掉。
**記帳**：頂層點路徑鍵靜默丟失（Inbox，建議下一張）。

## Q-072 — 頂層丟掉的東西（2026-10-04，**零修補回合**）

**缺陷**：〔量，v0.40.0 … v0.73.0〕頂層多段鍵全部無聲丟掉（`evolve` rc=0、提交不含、衝突被吞）；Combo 內同樣的鍵一直正確。開卡另量到 Combo 內值裡的 `^` 從寫下欄位的容器數（與巢狀寫法不等價）。
**規格明文** `SYNTAX_03` §2 #3（不需裁定）；**D90（用戶甲）**：定義鍵一律相對所在容器，LHS `_.` 由剖析器拒絕。
**交付**（b92ebd1）：`expand_dotted_field` 一處，頂層 `evolve` 與 Combo 字面量各呼叫一次；`parse_field` 拒絕根錨定義鍵；頂層 `@{expr}` 改走 Combo 字面量的單欄位建構；`repl` 讀多段鍵的葉。
**驗收數字**：探針 15／15；全樹 ×3 **257／2481／0**；交叉編譯 0；conformance 162／162；值位址未動。
**值得記住的**：(1) **參考實作錯了兩版，各被一支預先寫好的探針擋下**——只拿掉 `field_root_path`，`_.a` 改從一般 `path` 以段 `_` 進來（r8）；Combo 內只降一層，`--format` 印出 `b.c`（g5）。守衛先於參考實作寫好，才擋得到參考實作自己的錯。(2) **開卡量測擴大了射程**：盤點時以為只有頂層；量 `^` 才發現 Combo 內也不等價——同一條等價，併入同一張卡（r9）並向用戶明說。(3) 驗收方兩次差點入錯列（未定義座標 `== 43` 會 PASS；`c: { z: 2 }` 丟了 `z`），再量都是自己的錯。(4) 交付報告一處事實錯誤（被拒絕的 `evolve` 不留 `.oo/`），既有行為、入 Inbox。
**記帳**：`_:` 被寫成名叫 `_` 的座標（Inbox）；被拒絕的 `evolve` 留下 `.oo/`（Inbox）；root 帶 `%morphism` 的後果（Inbox）。

## Q-073 — 一次觀測留下的東西（2026-10-04，**零修補回合**）

**缺陷**：〔量，v0.74.0〕所有一次性觀測（含 `_|_`）都不寫 ○；`SPEC_10` §3.1 判準 (b) 與 `_|_` 款自 2026-09-27 自陳未兌現。當年的混淆因子（觀測路徑看不見倉）已由 D88 解除。
**D91（用戶甲，四格照建議）**：化約、`_|_`、視界 ⟹ 一顆觀測 ○；葉、點＋問題＋答案、冪等（用戶：「觀測是一個冪等的操作」）、視界算。直接後果 `layout=9`。
**交付**（9bd3172）：thread-local 作答追蹤（`observation.rs`），`force` 進入 thunk 本體前記；觀測 ○ 標頭 `observation:`、`load_circles` 略過；`record_observation` 去重；四個入口作答後記；遷移點名改到 v0.74.0。
**驗收數字**：探針 15／15；全樹 ×3 **258／2496／0**；交叉編譯 0；conformance 162／162；值位址未動。
**值得記住的**：(1) **驗收方的參考實作全樹跑了三次才乾淨**——第一次揭出十支（`layout` 絆線八支、語意兩支），第二次揭出遷移點名寫死 v0.63.0 的五支，而後者是參考實作照實改了點名才出現的：**一個「正確的」改動也會揭出新的絆線，全樹要在最終版參考實作上再跑**。(2) **被鎖在門外的版本以標籤原始碼核實**（v0.64.0 起寫 `layout=8`），不憑記憶。(3) 寫不下時的立場（回報失敗、答案照印）是驗收方依既有立場補定、向用戶明說的。(4) 判準 (b) 的落點：運算式求值也算化約（D46 把純算術存成 thunk），所以 `eval '1 + 2'` 在宇宙裡也留一顆。
**記帳**：觀測 ○ 無回收、主線讀者與去重線性讀過（Inbox，須裁）。

## Q-074 — 一次拒絕建出來的宇宙（2026-10-05，**零修補回合**）

**缺陷**：〔量，v0.75.0〕沒有宇宙的地方，八種被拒絕的 `evolve` 與沒有東西可提議的 `evolve` 皆留下宣告 ⟹ 該處自此是空宇宙，`status` 不再答「這裡沒有宇宙」。提議本身一向原子。
**D92（用戶確認讀法）**：沒有寫進提議的 `evolve` 不是 D82 那個動作，不建宇宙。
**交付**（260be65）：晚發布——工作區內演練目錄、確定會列出且寫成之後才 `rename` 進來；只有節點設定時逐項搬；並行時後到者改走已有宇宙的寫入。
**驗收數字**：探針 6／6；全樹 ×3 **259／2502／0**；交叉編譯 0；conformance 162／162；值位址未動。
**值得記住的**：(1) **驗收方的探針少了一格，是全樹裡別人的測試擋下的**——參考實作第一版以「有沒有注入檔」判提議，探針初版也綠；`what_it_says_is_what_happened` r10 要求 `v: _` 與空檔兩側答得一樣，而 `v: _` 寫了注入檔卻不是提議（D84）。補進 r4 之後第一版轉紅。**一個判準的參考實作與探針同出一手時，兩者可以一起錯；既有的、別人寫的測試是唯一的第三方。** (2) 並行量測沒有對照組證明撞進窗口，只記為「沒看到問題」。(3) Q4 揭出 `connect` 在目標建宇宙（既有，入 Inbox）。
**記帳**：`connect` 建宇宙；被殺掉的 `evolve` 留下演練目錄（Inbox）。

## Q-075 — 沒有人讀得懂的成因（2026-10-05，**一個修補回合；成因在驗收方**）

**缺陷**：〔量，v0.76.0〕已存 ⊥ 的成因改成不認得的標籤或非標籤值，讀回一律 `#conflict`；成因不入址（D65），位址驗證察覺不到。
**D93（用戶甲）**：讀不懂的成因不得報成讀得懂的；兩側窮盡由編譯器保證。**D94（用戶，重裁答案）**：`#unrecognized_cause`，不是 `#object_undecodable`。
**第一輪**（2e8b23a）照工單報 `#object_undecodable`，**不受理——工單錯**：那是 `REAL_03` §6.6 的完整性裁決，而本題位址驗證通過。**R-1**（ce68844）：新成員；名字只寫在表上（另兩份由表導出）。
**驗收數字**：探針 6／6（修訂後）；全樹 ×3 **260／2508／0**；交叉編譯 0；conformance 162／162；值位址未動。
**值得記住的**：(1) **借用既有標籤前沒查它的定義**——驗收方推薦甲的理由是「字面像」；用戶審閱時順手指出 §6.6 本身「三種」「四者」不一致（實際五種，另列 Inbox）。(2) **同一張卡第二個引用錯誤**：判例在 §4.1.1 而一路引為 §5.1.1，收尾時才發現。(3) 交付的 `cause_tags!` 一張表＋編譯期往返檢查，把「兩側對齊」從約定變成編譯錯誤；R-1 再把名字收斂到一處。(4) 驗收方兩次差點誤判（§2.1 計數的正規式漏數字；以為表頭與清單不一致），再量即撤。

## Q-076 — 一張忘了自己模式的分派表（2026-10-09，**兩個修補回合；兩者成因皆在驗收方**）

**缺陷**：〔量，v0.77.0；v0.27.0 起逐格相同〕`@{expr}:` 鍵、`->` 左手邊、Combo 施用查鍵三個入口都把模式換成印出字串，分派時由字串猜回，猜不回者一律 Top；兩個型別分支同印 `"{...}"` 而撞成 ⊥；`_:` 在分派上 ⊥、分支值 `$` 是 `#no_context`、落空報 `#conflict`、未登記的 `it` 贏過 `_`。
**D95–D99（用戶「ok 按推薦」）**：模式是值、住在 `%rules`、印出形永不讀回、排序以模式位址／裸 `@T:` 永遠是型別面向／有模式鍵即是表、只有原子有查找鍵／`it` 與隱含 `0` 退場／舊形表答 `#pattern_not_kept`。
**第一輪**（`6784632`）三個入口正確；**不受理**：事後到達的鍵（`&`、第二次 `evolve`）碰到已有分支被丟（刻意的 `continue`）。**R-1**（`b187d83`）相交了，但在選分支之前（沒選中的分支效應照跑），且同模式的兩張表 `&` 在 `unify` 當場相交、一個衝突塌整張表。**R-2**（`a241593`）同一分支的本體收成以位址為鍵的集合，選中才相交。
**驗收數字**：原探針 17、R-1 探針 6、R-2 探針 10，全綠；全樹 ×3 **263／2541／0**；交叉編譯 0；conformance 162／162；只有綁定名的態射、`x: 0`／`1+1`、標準根位址不動；含表或模式態射的值位址移動（破壞性）。
**值得記住的**：(1) **「答得跟字面一樣」要量每一條組法**——首輪探針只量同一檔案的根，交付在註解裡點名了那條路並選擇丟值。(2) **工單裡描述參考實作的機制，交付會連缺陷照抄**——R-1 工單寫「force 兩個本體並 `unify_internal`」；兩極校準只證明探針分得開，不證明參考實作對。參考實作此後另量惰性（`~%Io./write_file` 寫不寫檔）與合併的位元組律（交換／結合／冪等比根位址）。(3) **讀交付的陳述要讀到「是誰」**——首輪 Q6 已寫「同模式兩表相交是 `_|_ #conflict`」，驗收方讀成分支、其實是整張表。(4) 驗收方第一版延後相交把本體依序存放，`a & b` 與 `b & a` 根不同——不交換的合併在 CvRDT 裡不收斂（`commit.md` §1.1.6），這條性質在本弧之前沒有任何探針量過。(5) 驗收方工單的「23 處 `to_string_plain`」數錯（58 行），交付點出；交付首輪 Q1 漏判 `oodp.rs` 一檔，R-1 補判。
**記帳**：態射聯集施用一律 ⊥（`SPEC_07` §5.2 定義 4）；表 `&` 兩讀（§5.3）；`x @{ 4.. }` 剖析；整數 `!0`；`oodp.rs` 印出形欄位；字面與 `&` 位址不同；表上導航不一致（Inbox）。


## Q-077 — 一張讀不到的表（2026-10-10，**一個修補回合；成因在驗收方**）

**缺陷**：〔量，v0.78.0 對 v0.77.0〕Q-076（D97）把表的資料鍵收成約束後，施用在每條組法上都對，另四個觀測面沒跟上——字面表的 `.j`／`.1`／`.cfg.a`／`.k` 得 `_`、分支本體看不到兄弟鍵（`{ @{ @int }: n + 1, n: 5 } 3` 得 `_`）、字面與 `&` 兩個根、字面表印摘要名。前兩項與印出是 v0.78.0 帶出而 `CHANGELOG` 漏記的退化。
**D100–D102（用戶「都照推薦」）**：導航讀鍵所拼約束那一支、`$` 是約束、不落到 `_:`，作用域面同一條／一張表一個正規形／表依約束印、摘要名只在耐久形。
**第一輪**（`8142242`）與驗收方參考實作逐行相同；**不受理**：導航借用分派的讀法，存著的箭頭或表被施用在約束上——`.f` 得 `"f"`、巢狀表 `.t` 得 `"s"`、根本身是表時 `oo eval '_.'` 得 ⊥（`__eval_result` 那一處）。**R-1**（`3263326`）導航讀存著的值，施用照舊施用。
**驗收數字**：原探針 12、R-1 探針 4、Q-076 三支，全綠；全樹 ×3 **265／2557／0**；交叉編譯 0；conformance 162／162；身分根與標準根不動；經 `&` 的表、同約束多本體的表、頂層有模式鍵的根位址移動（破壞性）。
**值得記住的**：(1) **讀回存值的不變式，存值要量每一種形狀**——原子、普通 Combo、箭頭、表裡的表；後兩種正是「讀」與「施用」分岔的地方。首輪探針只量了前兩種。(2) 驗收方的參考實作同病，交付逐行照做——Q-076 R-1 的教訓（工單別描述機制）這次守住了，但**參考實作本身沒過對抗量測**就成了兩極校準的一極。
**記帳**：`...` 展開進 Combo 的名字兄弟鍵看不到（頂層看得到，違反 `SYNTAX_03` §2 #3，既有）；字面與 `&` 位址、表上導航兩列結清（Inbox）。

## Q-078 — 一個展開進來卻看不到的名字（2026-10-11，**零修補回合**）

**缺陷**：〔量，v0.79.0；v0.27.0 起逐格相同〕Combo 內展開進來的名字只有 `.j` 讀得到——兄弟以裸名讀不到（`{ ...{ j: 5 }, q: j }.q` 得 `_`；碰撞時讀到一半，`{ ...{ j: 5 }, j: 7, q: j }.q` 得 `7`）；以兄弟為源的展開不發生；巢狀展開掉欄位；Combo 內的匯入不兌現；`{ s: { ...s } }.s` 得 `{}`；提交後同。頂層：源寫在定義之前即被丟，碰撞依位置而變——一序具名拒絕、另一序照收而提交時丟掉其餘欄位。
**不需裁定**：`SPEC_03` §3.1、`SPEC_04` §2.1／§3.1、`SYNTAX_05` §4 #6 已決定每一格；頂層併入同一條不變式（展開即把欄位寫在那裡）。
**交付**（`d4cc8f3`）與驗收方參考實作語義相同；**受理**。
**驗收數字**：本探針 15、既有展開測試三支、Q-077／Q-076 探針全綠；全樹 ×3 **266／2572／0**（md5 同）；交叉編譯 0；conformance 162／162；身分根與標準根不動；答案改變的值位址移動六根（破壞性），答案不變者不動。
**值得記住的**：(1) **參考實作四版才過全樹，每一版撞到的事都寫成了射程**——循環展開堆疊溢位（I5）、補封框多推一層使 `^` 歪掉（I7）、每層重新強制源致指數代價（I9）、把容器交給每一個源使 `{ ...{ f: 1 } }` 與 `{ f: 1 }` 分家（I10，被 Q-037 既有身分測試擋下）、重新排隊的源被改寫致燃料耗盡（I11）。(2) **驗收方把「答案不變而位址移動」先記成可接受的代價，是錯的**——那是既有紅線；位址移動要先分「答案變了」與「答案沒變」，後者先假定違反。(3) **開卡寫射程時沒有掃 Inbox**：I6 推翻了 Q-036 驗收方記下的「頂層展開碰撞存欄位 ⊥」判斷；〔量，v0.79.0〕那個判斷的前提（「其餘 48 個成員存活」）早已不成立。用戶受理。
**記帳**：Inbox 結「`...` 展開進 Combo 的名字」「同一個 `oo evolve` 兩種碰撞」兩列；新開三列——頂層私有欄位提交後子容器讀不到、規格四處範例把 `<`／`>` 當數值、`~%Math./add` 長鏈的深度上限報成 `#conflict`。


## Q-079 — 一個沒有被提交的私有欄位（2026-10-11，**零修補回合；驗收代修一項**）

**缺陷**：〔量，v0.80.0；v0.72.0 起逐格相同〕根上的 `~` 欄位沒有進宇宙——重建工作集成員時只走公開軸，只有 `~h: 3` 的檔不算提議、不建宇宙；同檔有別的欄位時提交後的根上沒有它（`~h: 3; k: 1`、`~h: 4; k: 1`、`k: 1` 同一個根）；子孫、態射提交後讀 `h` 得 `_`。另：根上欄位裡未落地的展開不進工作集成員，`r: { a: 1, ...c }` 提交後 `_.r` 得 `{ a: 1 }`——`SPEC_03` §1 的 `result_spread` 範例。
**裁定**：D103（甲）——一次性求值站在根的內部，根是它的工作目錄；其餘規格已決定。
**交付**（`4d177ae`）與驗收方參考實作逐行同（註解除外）；**受理**。
**驗收代修 R-1**（`ab64a04`）：refine 的 shadow 掃描只走歷史根的公開軸；從本弧起根上的 `~` 欄位進得了根，持有精煉來源的提交不被列出（〔量，交付〕`p: { z: 7 }` 列出、`~p: { z: 7 }` 不列）。交付在 §8.4 Q1 #7 自陳並以「不動已記錄的位址」為由不改；**此前沒有根持有自己的 `~` 欄位，現在改不移動任何已記錄的清單，以後改才會**——所以現在由驗收方代修。探針 `a_private_never_committed_r1_probe_test.rs`（3）：交付 2 綠 1 紅；代修 3／3；兩個變異各打紅一支守衛。
**驗收數字**：全樹 ×3 **268／2585／0（去耗時 md5 同）**；本探針 10、R-1 3、Q-078／Q-077／Q-076 探針與既有展開測試全綠；交叉編譯 0；conformance 162／162；身分根與標準根不動；Q3 十根逐根複量與交付報告同——移動的六根答案皆變，答案不變的四根不動。
**值得記住的**：(1) **Q-078 宣稱涵蓋提交面，它的探針沒有量「根上欄位展開根上名字」**——驗收方的漏，本卡併修。(2) **工單 I6 把「兩種順序」寫過了頭**：同一個檔兩種順序、先源後展開的兩次 evolve 皆同；先展開後源的兩次 evolve 不同（交付 §8.3 指出，與 Q4 的「不要求改」互相矛盾）。射程句子要能逐格對到探針。(3) **一個新到達的狀態，是修補只走公開軸的走訪最便宜的時刻**：交付以「不動位址」為由留下 shadow 掃描，而那個理由在本弧恰好不成立。
**記帳**：Inbox 結「頂層的私有欄位，提交後子容器讀不到」；新開「先 evolve 展開、後 evolve 源，展開以空操作落地」。

## Q-080 — 一個施用不了的聯集（2026-10-11，**零修補回合**）

**缺陷**：〔量，v0.81.0；v0.27.0 起逐格相同〕施用沒有聯集那一臂：函數是聯集時不被當成態射，落到非態射臂，整次 `#conflict`——`SPEC_07` §5.2 定義 4 的兩個例子、`SYNTAX_11` §3 `/fmt`、管道右值是聯集（寫出來的、經路徑或欄位到達的）、柯里化、提交後的具名聯集皆然。另：引數側的逐支分配先濾掉 ⊥ 再正規化，全 ⊥ 時空集合退回一顆新的 `#conflict`，成因丟失（違反 `REAL_04` §4）。
**裁定**：D104（A）——態射的 `|` 就是 Combo 的 `|`；施用逐支分配，特定性只在單一成員內比。
**交付**（`b319225`）與驗收方參考實作逐行同（註解除外）；**受理**。三處：`apply_morphism_dispatch` 加函數側聯集臂；管道右值是聯集時逐成員走原有三臂；兩側的 ⊥ 剪除與全 ⊥ 主因果收進同一個 `union_of_results`。
**驗收數字**：全樹 ×3：第 1、3 輪 **269／2601／0**、rc=0（去耗時 md5 同 `9273af68`）；第 2 輪 2600／1、rc=101——`pin_probe_test::pin_ordinary_commit_is_unmarked` 假紅：該斷言以子字串 `pin` 比對整份 `oo log`，那一輪的提交 id base64 段含 `…PiNvaVQD…`（儀器的鍋，與本卡無關，入 Inbox）；本探針 16／16；交叉編譯 0；conformance 162／162；身分紅線與標準根不動、`add` 3／4 不建 `.oo/`；Q3 八根逐根複量與交付同，另量兩根（`a: (x @int -> x) ("a" | "b")` 不動、`a: ((x -> 1 & 2) | (y -> 3)) 4` 移動）。
**值得記住的**：〔更正 2026-10-12：下列 (1) 是錯的——「模式列的值是態射時被同一個輸入再施用」是 D100 明文規定的分派行為，柯里化有表寫法 `{ @{ @int }: (x -> y -> x + y) }`；驗收方開列前沒有 grep D100。Inbox 該列已撤，`SYNTAX_11` §2 #6 已更正。原文保留。〕(1) **用戶指出的轉換規則缺口後面還有一個缺口**：逐對量「箭頭 ↔ 表的一列」時，柯里化那一格寫不出來——表的模式鍵列值是態射時被同一個輸入再施用（v0.81.0 同），已入 Inbox 待裁。規則寫進規格前逐對量，才看得到它在哪一格不成立。(2) **「答案變了而位址不動」不必然是違反**：全 ⊥ 的成因由 `#conflict` 變 `#no_matching_branch`，根 `f63a32e2…` 不動——成因不入址（D65），變的是纖維不是點。「位址動而答案不變先假定違反」的對偶不成立，因為點與纖維分開定址。(3) **驗收方開卡時用了改動前複製出去的二進位**量提交面，量到一個不存在的紅；固定用每次重建的路徑（已入記憶）。
**記帳**：Inbox 結「態射的聯集施用一律 ⊥」；新開「表的模式鍵列，值是態射時被同一個輸入再施用；字面鍵列回傳態射本身」（待裁）、「`pin_probe_test` 的特權標記斷言比對子字串 `pin`」（儀器）。

## Q-081 — 合併不了的定義（2026-10-12，**零修補回合**）

**缺陷**：〔量，v0.82.0〕兩張表、兩支帶模式的箭頭相交是一張表（規則繭，本體收成集合）；只有綁定名的箭頭以綁定名為鍵、沒有 `%pattern`，落到一般的封閉 Combo 合併——同名時合併當下拿本體的**程式碼**相交（`((x -> x) & (x -> 5)) 5` ⟹ ⊥，`SPEC_07` §5.3 案例 B ⟹ ⊥），不同名或與表、內建混合 ⟹ `#missing_key`；evolve 重定義箭頭被拒而表照收。
**裁定**：D105——態射的 `&` 是定義的合併，一張表；只有綁定名的箭頭是 Top 列，沒有列的態射是施用它的 Top 列（Q2）。偵察時撤下一題：「模式列值是箭頭時被輸入再施用」是 D100 明文，驗收方開列前沒有 grep（見 Q-080 一節的更正）。
**交付**（`bd36b52`）與驗收方參考實作逐行同（註解與一行換行除外）；**受理**。一處：`unify_combo_inner` 在規則繭之後、一般合併之前，兩個態射至少一邊有沒有模式的列或是內建時，先各自收成表再相交。
**驗收數字**：全樹 ×3 **270／2616／0**、每輪 rc=0（去耗時 md5 同 `2352bf75`）；本探針 15／15、Q-080 探針（含修訂的 g6）16／16；交叉編譯 0；conformance 162／162；身分紅線與標準根不動、`add` 3／4 不建 `.oo/`；Q3 八根逐根複量與交付同。
**值得記住的**：(1) **D105 是 D104 的對偶，而遞迴把它量出來**：`f: (0 -> 0) | (n -> f (n - 1))` 發散，`f: (0 -> 0) & (n -> f (n - 1))` 得 `0`——`|` 不比特定性、`&` 熔成一張表後比。(2) **參考實作的兩處檢查是死碼，是變異量出來的**：拿掉它們，守衛一支都不紅；原因是 `unify_internal` 對內容相同的值先回傳。守衛配不到會紅的變異時，先懷疑被守衛的程式碼走不到，不是先換守衛。(3) **校準時撞到一個更重的既有缺陷**：巢狀在 Combo 欄位裡的表，evolve 時模式鍵被降成裸型別面向（v0.78.0 起，提交後分派全錯）；Q-076／Q-077 的提交面只量頂層。另列 Inbox（`interrupt-candidate`），本卡的 r8 改用頂層。
**記帳**：Inbox 結「兩張表相交是分支聯集」；新開「巢狀表在 evolve 時丟模式」（`interrupt-candidate`）。

## Q-082 — 丟了模式的表（2026-10-12，**零修補回合**）

**缺陷**：〔量，v0.83.0〕`FieldKey::to_string_canonical` 印模式鍵時丟掉 `@{ … }`（創世提交即如此）。巢狀欄位（thunk 的 `~%__nlang_expr`）與箭頭本體（`Code`）以印出的 n/ 文字存放、提交時再剖析 ⟹ 模式鍵讀回成型別面向（`@int:`）或另一個鍵（`#a:`），或剖析失敗（`1..9:`）；`oo fmt --write` 就地改寫成另一個值。違反 `SYNTAX_02` §4 #12。**不需裁定**。
**交付**（`c7a2467`）與驗收方參考實作同一行；**受理**。多一處而比參考實作對：`repl_unobserved` 原本自己包 `@{ }`，參考實作不動它會印兩層。
**驗收數字**：全樹 ×3 **271／2626／0**、每輪 rc=0（去耗時 md5 同 `07d759b1`）；本探針 10／10；交叉編譯 0；conformance 162／162；身分紅線與標準根不動、`add` 3／4 不建 `.oo/`；盤點 17 格與 v0.83.0 同；Q2 四根、Q3 逐根複量與交付同。
**值得記住的**：(1) **「印出必為合法源碼」中的不是介面，是存放**：thunk 與 `Code` 以文字落地，所以 #12 是引擎內部的往返契約，不只是給人看的輸出——判例三把這句寫進規格。位址由節點表算、不由文字算，所以修好只動「讀回就成另一個值」的根。(2) **舊宇宙不會自己好**：模式在 evolve 當下就丟了；同一個檔再提交一次會在殘留的型別面向旁邊加上模式鍵（`_.k.t.str` ⟹ `9`），`--pin` 才乾淨。(3) **對抗量測撞到另一件事**：展開來的表放進欄位、提交後不分派（任何鍵，v0.75.0 起），`=` 卻判它等於直接寫的表——讀回沒有正規化。與印出端無關（根在兩版逐位元組同），另列 Inbox。
**記帳**：Inbox 結「巢狀表在 evolve 時丟模式」；新開「展開來的表在欄位裡提交後不分派」。

## Q-083 — 位址忘了的軸（2026-10-13，**一個修補回合；驗收代修一處**）

**缺陷**：〔量，v0.84.0；CAID v2 誕生起〕`bn_serial::serialize_combo` 以（軸, 鍵名）排序條目卻只寫鍵名 ⟹ 只差軸的值同址而 `=` 分得開（`{ int: 1 }`／`{ @int: 1 }`／`{ ~int: 1 }` 同 `4916104e…`）；三種靜默錯答案（合一早退、`--pin` 換軸不落地、分派表兩個只差軸的模式併成一支）。`REAL_03` §6.3 把這個行為寫成規格（B4），與 §6.7 第二條自相矛盾。`serialize_union` 無標記無計數，編碼不是前綴碼。
**裁定**：D106——甲 每個條目一個軸位元組（＝§6.2 優先級）；乙 照 O63 走格式閘、舊倉照讀；丙 不與 O88 併。校準四件（Union `0x05`＋計數、紀元位元組 `0x80`、讀先新後舊、刪「純數字鍵排最後」）。
**第一輪**（交付 `2b6a29e`）**不受理**：F1 驗收方的錯——校準第 (3) 件「舊倉第一次寫入前自動升宣告」違反 `REAL_02` §5.1.1（一次普通 `commit` 讓 v0.84.0 打不開該倉；`REAL_03` §6.8 也逐字禁止「自動升級宣告」）；F2 頂層表的分支名是寫進值裡的紀元一摘要，讀進來一個約束兩個分支（`(_.k & { @{ @str }: 10 }) "s"` ⟹ `9 | 10`）——工單 Q1 問的正是它，夾具只放了巢狀表所以探針沒看到；F3 `migrate` 5→6 說「locks out no engine」。
**R-1**（交付 `4314654`）與驗收方參考實作（`axis-ref beb41e3`）同形；**受理**。`storage.rs`：宣告 `encoding≤5` 時 `put_value`／`put_root`／`put_commit` 在凍結編碼下跑並換回紀元一的名字，`refuse_collision` 在寫前拒絕；`get_value`／`get_root` 只在凍結位址對上時換名。`dispatch.rs` `rekey_identity_names`。`main.rs` 代價句上界隨 `encoding=6` 取 v0.84.0。
**驗收代修**（tools `dev 1b49b8b`）：R-1 規則「撞址具名拒絕並指名 `oo migrate`」是機制不是不變式——`encoding=3` 的倉 `migrate` 不推進編碼，〔量，真 v0.25.0 所建之倉〕照做得「Nothing was changed」、再寫同一句拒絕。`refuse_collision` 改為只在推進得了時指名 `migrate`。新夾具 `epoch1_encoding3_repo`、探針 r11（不變式形）與 g8；兩極：v0.84.0 紅（pin 成功而不落地）、交付紅、代修綠。
**驗收數字**：交付全樹 ×3 **280／2648／0**、每輪 rc=0（去耗時 md5 同 `257c2328`）；代修後全樹 **280／2650／0**、rc=0（多出的兩支即 r11、g8）；主探針 17／17、bytes 1／1、epochs 4／4、union 2／2、`pin_probe_test` 15／15；交叉編譯 0；conformance 162／162；身分紅線：`x: 0` `31745ef0…` → `b74d7758…`、標準根 `7038e250…` → `c96c2937…`、`0` `08da7c45…` → `3865e1f4…`；`add` 3／4 不建 `.oo/`。
**值得記住的**：(1) **驗收方在同一張卡上錯了兩次，而兩次是同一個形狀**——校準時替裁定補的一句（「自動升宣告」）、修補單裡的一句（「指名 `migrate`」），都是機制寫成了規則，而規範裡早有那條不變式（`REAL_02` §5.1.1、`REAL_03` §6.8「完全無用的事」）。(2) **寫進值裡、由位址導出的名字**是紀元的盲點：位址換了算法，值裡的舊名字不會自己換——F2 的三個靜默錯答案全來自這裡；而能讓它現形的夾具，必須是**頂層**的表（巢狀表存成程式碼，不帶名字）。(3) **紀元位元組使「哪一個紀元」有唯一答案**：紀元一原像以值標記起頭，`0x80`–`0xFC` 不是值標記 ⟹ 兩個原像集合不相交。
**記帳**：Inbox 結「位址不含欄位的軸」；新開「`~%Engine./save` 把其他寫入失敗一律報成 `#conflict`」、「`ORDER_00` §1.1 第 3 款的創世驗證義務沒有實作」。開卡列「`GENESIS_CAID` 全動」一句是錯的——它是 v1 字串，現行引擎不計算也不讀它。

## Q-084 — 展開還沒落地就被讀的表（2026-10-13，**零修補回合**）

**缺陷**：〔量，v0.85.0；v0.75.0 起〕用展開寫成的表放進欄位，施用答錯、選錯的分支照常執行（`{ t: { ...{ @{ @int }: 1 }, _: 0 } }.t 7` ⟹ `0`），就地與提交後皆然；管道連頂層都錯（`7 |> { ...{ @{ @int }: 1 }, _: 0 }` ⟹ `#conflict`）。`=`、印出、導航皆對。成因一類兩例：`force` 的 thunk 臂回傳展開未落地的 Combo（欄位以 thunk 存）；`pipe_apply` 落地前判 `is_morphism()`。Inbox 原列「就地對」是錯的——量到的是頂層字面表。
**裁定**：不需（D101、D97、`SPEC_07` §4）。
**交付**（`e270e8b`）與驗收方參考實作（`q084-ref 66dfcc3`）兩處同形，**多一處而比參考實作對**：`|>` 右邊聯集逐成員分配發生在整段右邊判過之後，`pipe_apply_value` 裡每個成員再落地一次（`"s" |> (<展開表> | { @{ @str }: 2 })` 參考實作 `2`、交付 `0 | 2`）。**受理**。
**驗收數字**：全樹 ×3 **281／2660／0**、每輪 rc=0（去耗時 md5 同 `2996f21d`）；本探針 10／10，驗收方補 r9 後 11／11（r9：v0.85.0 紅三格、參考實作紅兩格、交付綠）；交叉編譯 0；conformance 162／162；身分紅線不動、`add` 3／4 不建 `.oo/`；Q2 三根複量同。
**值得記住的**：(1) **「看起來像迴歸」的一格，對照直接寫的同一個值就分得出來**：`{ @{ @int }: <展開表> } 7 7` 由 `1` 變 `#conflict`，而直接寫的表兩版皆 `#conflict`——v0.85.0 的 `1` 是兩個錯湊出來的（第一次施用回了表本身）。(2) **工單把射程寫成不變式（「展開落地之後才讀它的形」），交付就找得到驗收方沒找到的第三個入口**——參考實作只修了機制的兩處。(3) 三支守衛找不到只有它們擋得住的變異，開卡時就併掉或改成必答題；留下的兩支各被一個變異單獨抓到。
**記帳**：Inbox 結「展開來的表放進欄位、提交後不分派」。

## Q-085 — 一個被讀成字串的標籤鍵（2026-10-13，**零修補回合**）

**缺陷**：〔量，v0.86.0；v0.78.0 起〕表裡的 `#a:` 是字串 `"#a"` 的約束，不是標籤：`({ @{ @str }: 1, #a: 2 }) #a` ⟹ `#no_matching_branch`、`"#a"` ⟹ `2`，有 `_:` 時靜默答 `0`；欄位、提交後、`&`、展開、`|>`、聯集引數皆同。同一條縫：表裡的 `"4":` 是整數、`"_":` 是 Top；印出端把字串約束 `@{ "4" }:`、`@{ "_" }:`、`@{ "04" }:` 裸印，讀回是另一張表。成因：`#a:` 剖成單段路徑鍵，存成座標 `"#a"`（與 `"#a":` 同一個座標，位址只記字串），`constraint_from_data_key` 把非整數、非 `_` 的座標一律讀成字串。
**裁定**：D107（甲）——表把鍵讀成它拼出的座標，引號不改座標；原子約束只在裸拼法讀回同一個約束時裸印。**盤點時說「不須裁」，偵察推翻**：D97 兩款＋D101＋「座標是字串」三者不能同時成立，是規格的縫。改寫 D97 後一款；Inbox「`#a:` 與 `"#a":` 同座標」隨之結（是同一個座標，位址照舊）。
**交付**（`77d263e`）與驗收方參考實作（`q085-ref f284c04`）同形：`dispatch.rs` `constraint_from_data_key`、`value.rs` `table_display_rows` 兩處。**受理**。
**驗收數字**：全樹 **282／2668／0**、rc=0（交付回報 ×3 同數，去耗時行 sha256 同）；本探針 7／7；交叉編譯 0；conformance 162／162；身分紅線不動、`add` 3／4 不建 `.oo/`；Q2 抽量三根同（`"#a":` 的表 `ec806753…` → `99eb5e07…`＝`@{ #a }:` 寫法的根；`r: (…) #a` `070dcd49…` → `b9d2a362…`；`k: { #a: 2 }` `e841a181…` 不動）。對抗量測十九格（`#true:`、`#a-b:`、`#ä:`、`"#1":`、`"04":`、聯集約束、`&` 兩形、巢狀印出）皆合預期；多量到一格順手修好的：`@{ "04" }:` v0.86.0 印 `04:`（讀回整數），交付印 `@{ "04" }:`。
**值得記住的**：(1) **盤點的「不須裁」要先 grep 座標的編碼**：標籤鍵與引號鍵是不是兩個座標，答案在 `REAL_03` §6.2 的欄位編碼裡，不在 D97 的文字裡——D97 的兩款各自讀起來都對。(2) **印出的不變式寫成「讀回同一個約束」，而不是「這幾種原子裸印」**：參考實作的印出端以讀法本身判斷，於是 `"+4"`、`"04"`、`"#_"` 這些工單沒列舉的拼法一起對了；變異量出 r5 對任何一種讀法都成立。(3) 工單的兩處小錯由交付指出或驗收時量到：紅線把 Q-084 探針寫成 10 支（實為 11，驗收補了 r9）；回報中 `/home/gali/nlang/.oo/format` 讀作 `32`，該檔實為一個位元組 `2`（Q-084 回報同一讀數，當時未察）——不涉實質。 **〔2026-10-13 更正，Q-086 交付指出〕這一句是驗收方的錯**：該位元組是 `0x32`（ASCII `2`），`xxd -p` 印 `32`——交付的讀數是十六進位，從來沒錯；錯在驗收方用 `od -c` 看到 `2` 就判對方讀錯，沒有問對方用什麼儀器讀。
**記帳**：Inbox 結「分派表裡的標籤鍵不是約束」與「標籤鍵 `#a:` 與引號鍵 `"#a":` 是同一個座標」；「全部分支皆原子約束的表，印出後讀回不是表」的標籤格消失，表形那一半仍待裁。

## Q-086 — 一張印出來就不再是表的表（2026-10-13，**零修補回合**）

**缺陷**：〔量，v0.87.0；D102（v0.79.0）起〕表裡全部是原子約束時，印出形沒有模式鍵，讀回是依鍵查找的普通 Combo（D97）：`{ @{ 4 }: "f", _: "z" }` 印 `{ 4: "f" _: "z" }`，`=` 得 `#false`；分支值是表時讀回答案也不同（D100 只在表裡施用）。原 Inbox 列寫「靜默，非錯答案」——分支值是表或箭頭時不對。不在存放：提交走節點表、`oo fmt` 印源碼。
**裁定**：D108（甲）——表裡沒有任何一列會印成 `@{ … }:` 時，每一列都印。D107「只在讀回相同時裸印」由一個鍵推廣到整張表。
**交付**（`a208841`）與驗收方參考實作（`q086-ref 6b6631f`）同形：`table_display_rows` 結尾。**受理**。
**驗收數字**：全樹（`--test-threads=1`）**283／2672／0**、rc=0（交付 ×3 同數，去耗時行 sha256 同）；本探針 4／4；Q-077 r7（驗收方預先修訂）綠；交叉編譯 0；conformance 162／162；身分紅線不動、`add` 3／4 不建 `.oo/`；根不動（`43480b6b…`、`5f109572…`）。對抗量測十二格（單列表、聯集成員、清單元素、模式裡的表、旁有 `%name:`／`@T:` 鍵、`"@x"`、空字串、`#_\|_`、兩表 `&`）v0.87.0 讀不回十一格，交付全部讀得回。
**值得記住的**：(1) **變異把探針分成兩種**：r1／r1b 在甲乙丙三個選項下都綠——量的是與裁定無關的不變式（印出的表讀得回）；r2 量的是裁定本身。工單寫明這個分工，交付就知道哪一支綠是「修好了」、哪一支綠是「照裁定做了」。(2) **裁定改了一句話，全樹替驗收方 grep 到以舊措辭為儀器的測試**（Q-077 r7 釘著 D102 自己的例子，那張表正好全原子）。(3) **校準時兩輪全樹各一支假紅**（`where_there_is_no_universe` 寫 stdin 得 `BrokenPipe`），壓力量測證明是既有的、與本卡無關，另開 Inbox；工單要交付以單執行緒跑全樹，三輪皆未遇。(4) **驗收方上一張卡的錯由交付糾正**：`.oo/format` 的 `32` 是十六進位讀數（見 Q-085 更正）。
**記帳**：Inbox 結「全部分支皆原子約束的表，印出後讀回不是表」；新開兩列（分支本體的印出、探針儀器的 `BrokenPipe` 競態）。

## Q-087 — 一張被看一眼就跑完每一支分支的表（2026-10-14，**一個修補回合；起因在驗收方**）

**缺陷**：〔量，v0.88.0；v0.78.0 同〕觀測一張表時分支本體被當成值強制——沒被選中的分支的效應在 `oo eval`、`=`、`run --observe`、`oo commit` 執行；提交把 `$` 本體凍成 ⊥ `#no_context`（三支不同的函式同根 `7c78f39a…`）、效應本體凍成結果；`=` 判 `$ + 1` 等於 `$ * 2`；`$` 本體印成 ⊥；`&` 與字面的多本體表不相等（D101）。原 Inbox 列只看到印出——偵察推寬。
**裁定**：核心不須裁（`SPEC_07` §1 逐字「本體只在分派選中該分支時才求值」）；D109 裁未求值本體的身分（Q1 乙：可能有所作為的是程式碼、封閉純的可提前為值）與多本體拼法（Q2 甲：各印一列）。
**第一輪**（`92ce296`，與參考實作 `q087-ref 9e26e11` 四檔逐位元組相同）**不受理**：交付 Q3 自己點出——判準是「**預測**帶效應」，預測對「施用一支箭頭」漏報，`f 1`、`(x -> <寫檔>) 0` 觀測時仍寫檔。**那個「預測」是驗收方寫進裁定選項的機制**；參考實作與探針同漏。D109 更正為「可能帶效應，預測不得漏報」。
**R-1**（`5e7be46`）：只改 `is_deferred_body`——巢狀箭頭本體之外有施用（含 `|>` 右邊是箭頭或非內建路徑）也延後。**受理**。
**驗收數字**：全樹 **284／2679／0**、rc=0（交付 ×3 `--test-threads=1` 同數）；本探針 7／7（驗收方補 r6）；交叉 0；conformance 162／162；身分紅線不動。R1-Q1：施用了純箭頭的封閉本體成為程式碼，根 `08b59cd3…` → `6029b1ca…`、答案不變；R1-Q2：一般欄位兩例三版逐根同。對抗：八條「本體帶效應」的路（兄弟名、巢狀組合、清單、路徑、三元、展開箭頭、`f 1`、`1 |> f`）觀測皆不執行，選中才執行；舊交付上三元式也寫檔，R-1 一併修好。
**值得記住的**：(1) **交付與參考實作逐位元組相同時，驗收只剩必答與對抗量測可靠**——而這次是交付自己在 Q3 寫出缺口。(2) **裁定的選項文字也會寫成機制**（「預測帶效應」）：與 Q-083 R-1 同一個錯，這次在裁定裡；交付照字面做對，不變式從旁邊漏掉。(3) 延後本體的身分若內嵌整串定義框，同一個 `$ + 1` 在兩張表裡兩個身分——要像箭頭的 `%closure` 只捕捉用到的名字；`&` 與字面的多本體表相等由此而來。(4) 同一段源碼寫在組合裡與頂層 `=` 為 `#false`，與箭頭一致，屬 Thunk 身分既有列。
**記帳**：Inbox 結「表的分支本體印出後讀不回」。

## Q-088 — 一個沒能活過提交的開放項（2026-10-15，**三個修補回合；三次起因都在驗收方**）

**缺陷**：〔量，v0.89.0；v0.78.0 同〕存進宇宙的演化模板被提交凍死：`t: { a: $.b + 1 }` 提交後 `{ b: 1 } |> _.t` 得 `{ a: ⊥ #no_context, b: 1 }`（就地 `{ a: 2, b: 1 }`）；兩個不同模板演化後 `=` 為 `#true`；頂層裸開放項 `t: $.b + 1` 在 evolve 就坍縮。
**裁定**：不須（P3「可定義、可儲存、身分是語法」；`GUIDE_03` §6.1、§11.2）。盤點說「須裁」，偵察推翻。
**第一輪**（`4b0c765`，與參考 `6bec79d` 同形）：提交保留沒綁的開放項＋管道右值綁到輸入。**不受理**：只在模板整段是右值時成立；欄位、箭頭回傳、表本體、頂層裸開放項仍壞——射程「任何深度」，驗收方的校準只蓋一格。
**R-1**（`118b149`，與參考 `c04b958` 同形）：在 `force` 結果與箭頭結果上綁。**不受理**：被交給的也被綁——`(x -> x) v ≠ v`，就地程式碼從 ⊥ 退成 `_`。射程只寫「讀到的要綁」，沒寫「交給的原樣通過」。
**R-2**（`fa54bf9`，與參考 `80405bf` 同形）：讀時蓋章＋參數框旗標。**不受理**：兄弟別名（`{ y: x, r: y }`）騙過依框判斷，就地再退步；交付自己找到旗標不入序列化、跨提交的閉包被綁。
**R-3**（`cfa171e`，與參考 `dcf1e4c` 同形）：照 §11.2＋P1＋P3 字面——開放項存成語法、讀時在讀者的 `$` 底下求、其餘不綁；第一輪兩處留著，R-1／R-2 全拿掉。**受理**。驗收方預先修訂 `stage2_open_term_test` (a)（原斷言表示法）。
**驗收數字**：全樹 **285／2687／0**、rc=0（交付 ×3 `--test-threads=1` 同數）；本探針 8／8（r1–r7、g1；r5–r7 為驗收方於修補回合新增）；交叉 0；conformance 162／162；身分紅線與 g1 不動；開放項定義的五根移動（CHANGELOG）。
**值得記住的**：(1) **連四次交付與參考同形**——每次都是驗收方的參考實作先錯。(2) 前三個參考實作都在發明「在哪裡綁」；規格 §11.2 早有強制規則，照字面實作一次過所有反例、改動最小。**偵察要把規定求值的那條規則逐字當判準，參考實作是它的字面實現。** (3) 「被交給的／被讀到的」是值與求值時機的事，不是讀取位置的事——恆等律、別名、跨提交閉包三種反例各打穿一種位置判準。(4) 儀器：兩個 worktree 共用 `CARGO_TARGET_DIR` 時 cargo 以 mtime 沿用別人的庫（版本字串與行為不符）；`pkill -f` 樣式比對到自己的 shell。
**記帳**：Inbox 結「欄位裡的 `$`」；新開「衍生值裡的開放項：開放性要不要沿衍生傳遞」（須裁）；「`<<_.>>`」列記 `{ b: 1 } |> <<_.t>>` 變 ⊥ `#conflict`。

## Q-089 — 一個把讀到的東西綁成 `$` 的引用（2026-10-15，**第一輪受理**）

**缺陷**：〔量，v0.90.0〕Stage 3 的 F1 在解參照時把 `$` 設成解出來的值，無規格依據；正典 `v: <<_.>> |> <<_.>>` 被存成光禿 `<<_.>>`，`v.w.x.a` 只在走 F1 的面上是 `"Logic"`；`{ b: 1 } |> <<t>>` 不綁輸入；`r: <<_.>>` 時 `r.w.x` 得 `"Logic"`（v0.90.0 回歸）；`oo eval` 的 `__eval_result` 留在它所問的根上。
**裁定**：不須（`SYNTAX_07` §2 #4、P1、P3、§4.2.2）。
**交付**（`3433237`，與參考 `6709313` 同形另加一條）：撤 F1 兩處；`|>` 右值是 Ref 時在施用當下讀、照 P1 綁輸入；活引用上的計算（非光禿引用、非組合）演化與提交時存成語法；透過引用讀到存成語法的開放項就地強制；`oo eval` 用 `observe_field_apart` 把問題從 staged 拿出再觀測。多出的一條是提交投影保留活計算——參考實作當死碼刪了，交付量出沒有它 `q`／`k` 提交成 `#conflict`。**受理**。
**驗收數字**：全樹 **286／2693／0**、rc=0；本探針 6／6；交叉 0；conformance 162／162；身分紅線、g1、17 格、位址列不動；八個根移動（CHANGELOG）。
**值得記住的**：(1) **驗收方的變異測試只看探針，沒看根**——「探針擋不住」不等於死碼；刪碼前要比提交後的根與讀數。交付在必答裡補上了。(2) 交付與參考仍同形，但多出的那一條是對的——這次參考實作錯在**刪**，不是寫。(3) 活引用不帶框架：轉換器裡巢著的引用在觀測處才讀，與就地 `_.t` 不同——規格字面如此，已寫成判例；全部活引用行為沒有一條 conformance 向量（Inbox）。
**記帳**：Inbox 結「`<<_.>>` 經 `oo eval`」；新開「活引用沒有任何 conformance 向量」。

## Q-090 — 一個拿在欄位裡就看不穿的引用（2026-10-16，**一個修補回合；起因在驗收方**）

**缺陷**：〔量，v0.91.0；v0.89.0 起〕拿在欄位裡、箭頭回傳、分支挑出的引用，使用者讀不穿：`c: { r: <<t>> }` 時 `c.r` ⟹ `{ a: 1 }` 而 `c.r.a` ⟹ `_`；`c.r + 1`、`ct.r & {…}`、`c.f 5` ⟹ ⊥ `#conflict`；`run --observe c.r` 與 `oo eval 'c.r'` 兩個答案。頂層引用一直是對的。另：活引用沒有任何 conformance 向量。
**裁定**：不須（`SYNTAX_07` §2 #4 與 Q-089 判例、P3、導航合成性）。卡原是「補向量」，偵察推寬——向量今天會紅，與修法同卡。
**第一輪**（`c2c4ac9`，與參考 `44a2a65` 同形，多一個深度視界出口）：只在下一段導航前讀穿。**不受理**：路徑停在拿著的引用上時交給使用者的是沒讀的引用；交付量到算術與管道左值，照參考留下。
**R-1**（`1d2c299`，與參考 `2151c9f` 同形，少第一輪的導航迴圈與驗收方遺留的除錯輸出）：`force` 讀穿 thunk 產生的 `Ref`（提交投影除外）；`force_once` 用在座標自己的值、觀測框、剝 thunk。**受理**。驗收方預先修訂 `snapshot_not_a_reading_probe_test` 夾具燃料 5 → 3（參考實作在 5 以內算出真答案，夾具不再撞到視界）。
**驗收數字**：全樹 **287／2697／0**、rc=0（交付 ×3 `--test-threads=1` 同數）；本探針 4／4（r1–r3、g1；r3 為驗收方於 R-1 新增）；conformance **171／171**（新增 L2-124–132；v0.90.0 163、v0.91.0 167）；交叉 0；身分紅線、17 格、位址列不動；**沒有根移動**。
**值得記住的**：(1) **「觀測得到」要配「交給運算元用得了」**：射程只寫讀穿導航，交付與參考同形漏掉運算元——第三次同形同漏。對照組用頂層的同一種東西最便宜。(2) R-1 參考實作前兩版：「末端強制一次看看、不是就丟掉」讓效應跑兩次（全樹才看到）；「欄位存 `Ref`」修個案（算出來的引用照漏、根移動）。類別修法在 `force`，保留引用的地方走一步。(3) 驗收方三個小錯：工單根前綴抄錯、Q-089 的整份印出讀數寫成路徑讀數（CHANGELOG 勘誤）、參考實作遺留除錯輸出——後兩者都由交付或下一張卡的偵察抓到。
**記帳**：Inbox 結「活引用沒有任何 conformance 向量」；新開「`<<k>>` 的裸名只到根找」（須裁）；「衍生值裡的開放項」列加活引用實例（提交時經過名字對引用的計算凍成 ⊥）。

## Q-091 — 一個記住了答案、忘了問題的定義（2026-10-17，**兩個修補回合＋驗收代修一處；三次起因都在驗收方**；D110）

**缺陷**：〔量，v0.92.0〕演化把讀了宇宙的定義算成答案存起來（只有算術與比較存配方）——答案凍住，與就地重讀並存（`q10: r = 5`、`j1: _.z = 5` 在座標補上後仍 `#false`；`b: a` 在 `a` 收窄後仍舊值；程式內書寫順序改變答案）；提交判 ⊥ 不讀穿引用（`q: r + 1` 存 ⊥）；經名字的開放項被帶出框架；讀者自己的變換讓靜止環變 `#divergent`。原 Inbox「衍生值裡的開放項」偵察推寬。
**裁定**：**D110**（用戶「都按建議」：Q1 存配方——D46 ① 的字面適用；Q2 判準是「讀到了宇宙」，閉合式照舊）；R-2 射程由用戶裁「四處都進」。
**第一輪**（`a8e300c`，與參考 `94b1d78` 同形）：**不受理**——模式鍵讀名字的表凍住。起因：驗收方寫 D110 時自加「構造不是衍生」，並以 g1 釘成守衛。
**R-1**（`7c309b7`，與參考 `8844e2e` 同形）：刪構造排除。**不受理**——使用者型別之後才定義、提交把箭頭配方凍成值、頂層模式欄位、頂層展開仍存答案；**第一輪起 `b: a` 之後 `b: 3` 不再被拒**（配方與後寫值惰性相交，沒有測試擋到）。
**R-2**（`5c24820`，與參考 `56e2f6e` 同形）：只有內建型別名算引擎的；提交對讀了宇宙的態射配方留配方；頂層模式存 thunk；頂層展開存 `s.<欄位>`；碰撞以答案判。**受理，驗收代修一處**：展開配方原只收普通名字，`/f`、`%m` 收窄後仍舊值（交付 R2-Q3 量到）——放寬為「去掉一個軸前綴後是普通名字」，r9 加兩格。
**驗收數字**：全樹 **283／2710／0**；本探針 13／13（r1–r10、g1–g3）；conformance **175／175**（新增 L2-133–136；v0.91.0 167、v0.92.0 171；**一律在空目錄跑**）；交叉 0；身分紅線、17 格、位址列不動。**移根**（破壞性）：讀了宇宙而原存答案的定義，見 CHANGELOG。**行為**：`b: a + 1` 之後 `b: 3` 由接受變拒絕。
**值得記住的**：(1) **同形六次**——三輪交付都與參考逐位元組相同，三輪的漏洞都是驗收方的判準或參考實作造的；驗收量探針以外的入口才抓到。(2) **「讀了 X 就存 Y」的判準要先列齊每個「當場求值再存」的入口**（evolve 欄位、模式欄位、展開、提交投影各臂），一處一格。(3) **改存法要配「既有拒絕不消失」的守衛**（g3）。(4) **存活變異要以全樹＋conformance 判等價**（效應預測、`~%` 排除兩處誤刪）；變異還原要觸碰原始碼；conformance 的 runner 會注入所在目錄的宇宙。
**記帳**：Inbox 結「衍生值裡的開放項」；新開「內建對 `_` 給 ⊥」（後加表分派實例）、「施用的引數是結構態時存進倉丟括號」、「頂層展開的來源之後新增的欄位不落地」。

## Q-092 — 一個寫進配方的記錄，配方就不見了（2026-10-19，**六個修補回合；以 R-4 結案；每一輪的起因都在驗收方**；D110 推論）

**缺陷**：〔量，v0.93.0〕宇宙自己的合併在沒有宇宙的上下文裡強制配方——`c: { b: 2 }`、`r: c`、`r.z: 9` ⟹ `{ z: 9 }`（`b` 無聲丟掉；v0.92.0 對）；座標層展開收窄、新增、晚到四格錯。根層展開分出去（D111，Q-093）。
**第一輪**（`3257f65`，與參考 `4340642` 同形）：**不受理**——四處：交會只帶先到那一側的框架；三次寫入依先後兩個根；函式造的記錄印不回去，退回普通相交把配方讀成 `_`；座標以下與配方相撞的寫入被接受、⊥ 進根。
**R-1**（`545e4e5`）：每個座標的交會只判一次。**不受理**——函式或管道造的記錄讀宇宙，遇上配方讀錯或被拒；印成語法時在看不到宇宙處比讀數，`x + n` 與 `1 + n` 都讀 `_`。
**R-2**（`6dddf47`）：D110 照字面（非字面量的定義完整讀）；印回要比延後欄位的語法＋框架；舊宇宙在寫入處拒絕。**不受理**——拿著呼叫造的函式的記錄遇上配方被拒（不讀宇宙、印不回去）。
**R-3**（`31c1f68`）：答案裡有呼叫造的函式而印不回去，存配方。**不受理**——取出的欄位、展開、與另一筆寫入先交會這三條路徑漏；同一程式 evolve 兩次移根或提交失敗（看不到宇宙的讀寫進 `unify_memo`，R-1 起）。
**R-4**（`d50cf45`）：判準看值不看定義的長相；`memo_enabled` 關掉的脈絡不讀寫交會快取。**不受理**——兩筆不讀宇宙的寫入交會出帶框架函式的值，三筆時遇上配方被拒（巢狀、點號、字面量箭頭、聯集）。
**R-5**（`1b2fbf8`）：把這種交會也拆成語法（正規形）。**不受理**——較早引擎的倉，分欄寫的記錄裡有函式，任何後續寫入 `Commit failed`。
**R-6**（`9feb403`）：沒有語法的一側照舊交會。**不受理**——舊倉一個檔寫兩筆仍提交失敗；**R-5 的拆法讓一個記錄點號寫 100 個函式時 evolve 失敗或讀數燃料耗盡**（v0.93.0 0.6 秒、R-4 2.3 秒）。
**結案**（用戶裁甲）：**收下 R-4 交付 `d50cf45`**；tools `dev` 引擎兩檔還原為它（逐位元組），探針移出 r17（R-4 上紅，交給新卡），留 g8、r18 與真 v0.93.0 倉夾具 `tests/fixtures/v093_dotted_functions_repo`。
**驗收數字**（結案建置 tools `dev ff0cffd`）：全樹 **284／2735／0**；本探針 25／25；conformance **178／178**（新增 L2-137–139；v0.93.0 175；空目錄）；交叉 0；身分紅線、17 格不動；位址列只動「展開先於來源」那列（兩種順序同根）。**移根**（破壞性）見 CHANGELOG。**代價**：`r: c` 之後 200 次點號寫入 1.0 → 16–18 秒；一個記錄 200 個函式 1.5 → 8 秒。
**值得記住的**：(1) **同形十三次**——七輪交付都與參考逐位元組相同，每一輪的漏洞都是驗收方的判準或參考實作造的。(2) **不變式要在所有路徑都經過的那一處判**：R-1 到 R-4 每輪看「定義的長相」補一條路徑；R-4 寫對了不變式，參考實作仍照路徑判。(3) **量代價要量形狀**：R-5 只量「200 個記錄各兩筆」，沒量「一個記錄很多筆」，於是 N 項交會的燃料耗盡晚兩輪才發現。(4) **改交會規則要量舊宇宙×一般寫入**；探針造不出舊宇宙時放真舊倉夾具。(5) **驗收腳本的步驟本身是變因**（`ev.sh` 每格 evolve 兩次，曾把另一類 bug 報成單次寫入的事實）。(6) 看不到宇宙的讀會汙染以內容雜湊為鍵的快取。
**記帳**：Inbox 新開「兩筆不讀宇宙的寫入交會出帶框架函式的值，之後遇上配方被拒」（附語法層合併記錄字面量的假說與 r17 原文位置）；「函式造的記錄裡含開放項」「坐標上與第一層的 ⊥ 凍進歷史」兩列照舊。

## Q-093 — 根上的展開，每次讀到當下的來源（2026-10-19，**兩個修補回合；以 R-2 結案；兩輪起因都在驗收方**；D111、D112）

**缺陷**：〔量，v0.94.0〕根上的 `...c` 在演化當下逐欄落地；來源之後新增的欄位不落地、晚到的來源讀不到（只寫 `...c` 的提交回答 `Nothing to commit`），同一個 `...c` 寫兩次不冪等。`pending_spreads` 不進店也不進身分。
**裁定**：D111（讀當下的 `c`）；D112（身分軸 9「展開列」、`encoding` 6 → 7、根同存攤進來的讀法並在宇宙變動時重攤；用戶「都甲」）。
**第一輪**（`85d865b`，與參考 `q093-ref 10d23b8` 同形）：**不受理**——重攤只跳過「已是這個讀法」的鍵，對答案、`--pin` 的值、存成的視界每次都再攤：無關寫入移根（`c8f03993…`／`a75ab440…`），7×200 之後無關提交 `Commit failed`。
**R-1**（`332dff8`）：鍵上已有別的值時只判一致、不再攤。**不受理**——一致性在看不到宇宙的 `engine.unify` 判：鍵上存讀法（`b: d.b`）或別名時，晚到的相撞兩次提交、兩次演化都收下。
**R-2**（`98caf97`）：一致性改在演化的上下文判，不一致以鍵拒絕。**受理。**
**驗收數字**（結案建置 tools `dev 98caf97`）：全樹 **285／2746／0**；本探針 11／11（r1–r8、g1–g3）；conformance **179／179**（新增 L2-140；空目錄）；交叉 0（交付量）；17 格、位址列與 v0.94.0 逐位元組同；身分紅線不動、新倉 `encoding=7`。**移根**見 CHANGELOG。**代價**：7 個展開各 200 欄之後一筆無關寫入演化 0.45 秒、提交 0.68 秒（v0.94.0 0.42／0.67）。
**值得記住的**：(1) **同形十六次**。(2) **「每次都重做」的射程要配「不碰它的寫入不改它」**——第一輪；(3) **驗證要在看得到被驗之物的地方做**——R-1，Q-092 R-1 同一種；(4) **規模格順帶照出已出貨的回歸**：7×200 那格揭出 v0.94.0 起提交投影把視界寫進歷史（Q-092 R-1 帶進來）。
**記帳**：Inbox 結掉「頂層展開的來源之後新增的欄位不落地」「先 evolve 展開、後 evolve 來源」；新開「大的根在提交時把視界寫進歷史」（interrupt-candidate）、「根上的 `..._.c` 讀不到暫存的 `c`」、「與存著讀法的鍵相撞，在看不到宇宙的檢查處收下」、「`status` 與 `_.` 不印展開列」。

## Q-094 — 一個大的宇宙，把後面的座標存成視界（2026-10-20，**一個修補回合；以 R-1 結案；起因在驗收方**；D113）

**缺陷**：〔量，v0.95.0〕一個檔寫 K 個字面量，K=1000 起座標存成 `#blur #fuel_exhausted`（K=1200 根裡 402 個，`b: 5` 讀視界）；別名、根上展開同一個門檻；K=2400 演化 15 分鐘以上。宇宙自己的合併在一份共用燃料（10000，每次交會 5）裡逐座標交會（Q-092 R-1 起擴大；v0.93.0 在 2000 個座標、v0.92.0 在 2400 個座標也撞到）。
**裁定**：D113（宇宙自己的合併不花燃料；用戶「甲」）。
**第一輪**（`ea174fa`，與參考 `q094-ref 695535b` 同形）：**不受理**——三處宇宙的交會不經 `unify_universe`、仍計費：`refine` 的單調檢查（K=2010 起拒成 `new ⋢ old`）、`~%Config` 寫入（2100 個字面量後 `a1999` 起存成視界）、展開落在已暫存的鍵上（暫存燃料 1000 時 `a199` 起存成視界，第 251 個鍵的相撞收下並提交）。
**R-1**（`894255d`）：`unify_unmetered`，四處——參考的三處，加上交付自己量到的 Q-093 重攤一致檢查（參考上第 251 個鍵的晚到相撞收下並提交）。**受理**；驗收方追加 r8 釘住交付找到的那一處。
**驗收數字**（結案建置 tools `dev 6fe011b`）：全樹 **286／2756／0**；本探針 10／10（r1–r8、g1–g2）；conformance **180／180**（新增 L2-141；空目錄）；交叉 0；17 格、位址列、展開矩陣、身分紅線不動。**移根**見 CHANGELOG。**代價**：K=2400 55 秒、37 MB（v0.95.0 15 分鐘以上）。
**值得記住的**：(1) **同形十七次**（第一輪）；R-1 交付比參考多修一處、自己量到——第一次交付在參考之外找到一個真的漏處。(2) **「存什麼」的射程要配「收下／拒絕什麼」**：blur 不是 ⊥，判決型檢查燃料用完就放行。(3) **入口從計費點往上反查**，不從新機制往下找。(4) **調低設定的燃料**能把 2000 座標的格子縮到 300，且繞開大來源的代價缺陷。(5) 「強制時不清旗標」的變異始終存活。
**記帳**：Inbox 結掉「大的根在提交時把視界寫進歷史」；偵察時新開「同一座標寫兩個大記錄，提交的記憶體按欄位數平方成長」。

## Q-095 — 一個展開，落在根上的讀法上（2026-10-20，**第一輪受理**；D110）

**缺陷**：〔量，v0.96.0〕鍵上存配方（讀法、別名、施用、記錄裡的讀法），之後的提交裡根層展開第一次落地而不一致：演化收下、提交存 ⊥。`evolve_spread` 第一次落地的 G2-S 以 `engine.unify` 判，看不到宇宙，`d.b` 讀成 `_`。v0.94.0 起的回歸。偵察 63 格把 Inbox 原列收窄：座標層那格 v0.96.0 已拒。
**裁定**：不須（D110 MUST 已寫）。
**第一輪**（`9de7b8a`，與參考 `q095-ref 017c28c` 同形）：G2-S 改在演化上下文以 `unify_unmetered` 判。**受理**——驗收方在探針外量了點號寫的來源（交付修到）、展開讀法上的第二個展開（本就拒）；交付量到的 pattern 鍵與箭頭兩格不分答案或配方，不是本卡的漏處。
**驗收數字**（結案建置 tools `dev fd09a8b`）：全樹 **287／2759／0**；本探針 3／3；conformance **180／180**（無新向量）；17 格、位址列、展開矩陣、身分紅線不動；沒有根移動。
**值得記住的**：(1) **同形十八次**，第一輪就受理——偵察先把格子量齊（63 格）、參考實作只改那一處、探針配了計費變異擋得住的一格，是三個月來最便宜的一張。(2) **「判決型檢查不花燃料」從 Q-094 的教訓直接寫進射程 M2**，變異一跑就分得開。(3) Inbox 原列的描述過期了一半——**開卡前重量原列**，不照抄。
**記帳**：Inbox 結掉「與存著讀法的鍵相撞，在看不到宇宙的檢查處收下、⊥ 進根」；新開「pattern 鍵與同名欄位相撞，演化不判、讀時 ⊥」。

## Q-096 — 一個展開，吃掉了它旁邊的欄位？（2026-10-21，**偵察即結案：不是缺陷**）

**原列**（⚠，2026-08-26）：`{ a: 1, ...5 }` 印 `5`，「`a` 無聲消失」、「規格對非 combo 的目標什麼也沒說」。
**偵察**〔量，v0.36.0 與 v0.97.0 標籤建置〕：`{ a: 1, ...5 }.a` ⟹ `1`、`<<{ a: 1, ...5 }>>` ⟹ `{ %val: 5 a: 1 }`、`+ 1` ⟹ `6`；提交後 `_.q.a` ⟹ `1`、結構態同（v0.97.0）；`{ %val: _, z: 1 }.z` ⟹ `1`。〔讀〕`SPEC_03` §3.1 異質展開「原子視為 `{ %val: v }` 展開」**自 Genesis（2026-04-01）起就在**；`SYNTAX_06` §4 #6／`SYNTAX_07` #6：混血節點坍縮態讀 `%val`、欄位留在座標空間。**引擎照規格做；原列把坍縮態的印出讀成資料遺失，而且當時沒 grep 規格。**
**收尾**：兩列（`...5`、`%val` 兄弟）以「不是缺陷」結掉；conformance **L2-142** 守衛（「留下 `%val`、丟掉兄弟」的變異只紅它，L2-41 不紅）。引擎不改，不切版——隨下一版出。
**值得記住的**：原列的「⚠ 資料遺失」和「規格沒寫」都沒量、沒 grep；三個月來沒有人重量，盤點建議時我也照抄。**建議一列開卡之前，先在最新建置上把它的主張量一次、把「規格沒寫」grep 一次。**

## Q-097 — 一個記錄，店把它寫了 N 遍（2026-10-21，**一個修補回合；以 R-1 結案；起因在驗收方**；D114）

**缺陷**：〔量，v0.97.0〕任何一個座標上的 N 欄記錄，提交記憶體按 N² 長（400 欄 1.78 GB；1500 欄中止）：耐久形逐 thunk 抄整張記錄的閉包框架（`write_thunk`），v0.36.0（Q-012）起；讀法記錄的根檔也是 N²。
**裁定**：D114（框架寫一次、以編號共用；`encoding` 7 → 8；舊倉照舊內嵌；位址不動；用戶「都甲」＋「照舊內嵌」）。偵察的「只寫讀到的名字」原型改了語義（兄弟鏈讀 `_`、五格寫入改拒），不列為選項。
**第一輪**（`eda60b3`，與參考 `q097-ref 287fcff` 同形）：**不受理**——共用開關設在 `ObjectStore::init`，`~%Discovery./connect` 一個 8 的對等點、或以位址字面讀根（`get_value` 內建 in-memory 引擎＝新的 8 暫存倉），宣告 7 的宇宙就寫進共用框架，v0.97.0 提交它失敗。
**R-1**（`d0314df`）：開關只在 `Ouroboros::bind` 依它綁定的倉設。**受理**；交付逐一量了同一行程開第二個倉／引擎的每個呼叫點。
**驗收數字**（結案建置 tools `dev d0314df`）：全樹 **288／2766／0**（交付三輪、`q097-r1ref` 同碼）；本探針 7／7；conformance **181／181**（無新向量）；交叉 0；17 格、位址列、展開矩陣、十種形狀、五個根與 v0.97.0 同；新倉 `encoding=8`。**代價**：400 欄提交 0.56 秒、43 MB；1500 欄 7.1 秒、75 MB。
**值得記住的**：(1) **同形十九、二十次**（兩輪都與參考同形）。(2) **「依這個倉的宣告」要在同一行程開第二個倉量**——探針只開一個倉、只做第一次提交，兩邊同漏；驗收方第一版 R-1 參考實作又漏一次（in-memory 引擎），補探針才量到。(3) 第一版參考實作的讀回依定義順序，混合根失敗——列先寫後排序；定義帶編號、讀時先收齊。(4) 「不以指標去重」位元組相同而存活，演化慢 2.4 倍——代價機制保留並寫明。
**記帳**：Inbox 結掉「同一座標寫兩個大記錄，提交的記憶體按欄位數平方成長」。讀法記錄的位址仍按 N² 位元組算（1000 個讀法 1.1 GB）——D114 Q2 明文留下，未另開列。

## Q-098 — 一個表沒收下的寫入（2026-10-22，**第一輪受理**；不須裁定）

**缺陷**：〔量，v0.98.0〕工作集一旦有頂層模式鍵（是表），之後每一次演化寫的資料鍵都回 0 而丟掉——`status` 不列、提交的根沒有、讀 `_`；同名的 `@{ "b" }: 2` 再演化 `b: 3` 讀 `2`。`restamp_thunk_effects` 依寫下的鍵回工作集以 `get_field` 重建這次演化的成員（Q-014 的形），表把資料鍵存成 `%rules` 的分支（D100），取不到就跳過。v0.79.0 起的回歸。
**裁定**：不須（`SPEC_07` §1、D101 已寫）。2026-10-22 盤點時，原列「pattern 鍵與同名欄位相撞，演化不判、讀時 ⊥」量到照規格（分支衝突只屬於該分支）而結掉，量的時候撞到本缺陷。
**第一輪**（`9630884`，與參考 `q098-ref 9b2fcf5` 同形）：取不到時保留這次演化自己的值。**受理**——驗收方在探針外量了九組（記錄裡的展開、來源後寫、前向引用、深層點號、帶效應的讀檔、後來的衝突、表之前已有的記錄、欄位裡的表、寫 `x: _`），交付皆與同一檔同根；v0.98.0 在前六組同樣丟。唯一的位元組差別：工作集不是表時寫 `x: _`，成員由 `{}` 變 `{ x: _ }`——`status`、提交、新工作區、舊引擎讀它、之後的根都不變。
**驗收數字**（結案建置 tools `dev 9630884`，與 `q098-ref` 同碼）：全樹 **2771／0**（交付三輪同）；本探針 5／5；conformance **181／181**（無新向量）；身分紅線、17 格、位址列、展開矩陣、`hunt`、`inv94`、`hunt5`、Q-095 偵察七支與 v0.98.0 逐行同。
**值得記住的**：(1) **同形二十一次**，第一輪受理。(2) 這張卡是**盤點時「建議前先量」量出來的**——原列的主張照規格，旁邊反過來的先後才是缺陷；不量就會照原列開一張「演化該判」的卡，去改一個照規格的行為。(3) 參考實作的兩處存活變異（私有軸退路、退路上重算效應）量了沒有作用就拿掉，參考只剩三行。(4) 插桩時 worktree 建立失敗、`cd` 失敗後繼續，插桩寫進了主工作樹；當場還原。
**記帳**：Inbox 結掉「⚠ 工作集裡已有頂層模式鍵，之後演化寫進的普通欄位回 0 而丟掉」。

## Q-099 — 一個隱藏的面向，被當成了一個名字（2026-10-22，**第一輪受理**；D115）

**缺陷**：〔量，v0.99.0；v0.50.0 起〕剖析器把 `~@T`、`~/f` 當成名字帶前綴的私有資料鍵。三個後果：同名面向互串（作用域框的精確查找寫成 `local_fields().get(name)`，鍵帶 `~`、永遠查不到，去前綴 fallback 先找到 `"@a"`）；`~@T` 存檔印成 `~"@T"` 讀不回，含它的提交一律拒（根上的 `~/f` 同）；位址寫私有軸 6、名字帶前綴。Inbox 原列「被無聲丟掉」的證據（`{ ~@int: 1 }` 印 `{}`）是顯示剝除，本身是對的。
**裁定**：D115（用戶「甲」）——軸位元組 7、8、裸名；舊倉照宣告，`encoding` 8 → 9。乙（身分照今天、撤掉保留）未取。
**第一輪**（`914c64d`，與參考 `q099-ref e49b150` 六檔同形）：**受理**——驗收方在探針外量了公開面向與私有資料同名（`{ @a: @int, ~a: 2, k: a }` 由 `@int` 變 `2`，射程內，CHANGELOG 列為破壞性）、交會、展開（隱藏面向照舊不帶）、模式、`status` 印出、提交前的讀數（`_.k` 讀 `_` 連公開欄位也是，不是缺陷）；交付自己量了對等點抓取、`gc`、模式裡含 `~@` 的表跨引擎同根。
**驗收數字**（結案建置 tools `dev 914c64d`，與 `q099-ref` 同碼）：全樹 **2778／0**（交付三輪同）；兩支探針 5／5、2／2；conformance **182／182**（L2-143 新增，v0.99.0 只紅它）；盤點腳本與 v0.99.0 逐行同（`inv94` 只差 `~@int` 那格）；身分紅線只差新倉 `encoding=9`；`{ ~@a: 1 }` 的位址等於規格位元組 `80 01 01 07 01 61 12 01` 的 sha256。
**值得記住的**：(1) **同形二十二次**，第一輪受理。(2) **位元組級證據用規格的位元組直接算**：`identify` 對字面量算的是含 thunk 的值，與手算不符；改在 crate 測試裡構造值，六個位址與手算逐位相符。(3) **「舊倉照舊規則」不等於「與舊引擎同根」**——印出修好之後，舊引擎被迫存配方的地方改存答案；不變式是「舊引擎開得了、驗得過」，跨引擎量。(4) 偵察時一行死掉的精確查找（`local_fields()` 鍵帶 `~`）同時造成同名面向互串與公開型別遮住私有資料——**修那一行就改了一個既有的讀數**，要量公開＋私有的對照組才看得到。
**記帳**：Inbox 結掉「隱藏型別鍵 `~@x:` 與隱藏邏輯鍵 `~/x:` 被無聲丟掉」；新開「泛型的型別參數在定義時就綁住」。

## Q-100 — 一個只對布林定義的補（2026-10-22，**第一輪受理**；D116）

**缺陷**：〔量，v0.100.0〕`orthocomplement` 只對 `_`、`_|_`、`#true`／`#false`、`#_|_`／`#_` 給補。其他原子、區間、聯集 ⟹ ⊥；型別是封閉 Combo，逐欄補後剩 `{{ }}`，於是 `5 & !@int` ⟹ `5`；開放 Combo 補成欄位補的聯集（鍵丟了）；只有字面的 `x & !(區間)`（E3）被改寫成成員否定。表鍵 `@{ !(..0) }` 建表時求成 ⊥、分支永不匹配。原列的對照（箭頭形「得對」）作廢：`x @{ … } ->` 剖析成施用、模式是 `_`。
**裁定**：D116（用戶「乙」）——`!` 對全域取補；`#true` 沒有預設型別，布林的「非」是 `@bool & !x`。甲（對所在載體）未取。用戶補述原設計把傳統布林放在 `~%Logic`（`SPEC_09` §5.1，引擎今天沒有）。後果（不另裁）：補是值，標記 `0x06`，`encoding` 9 → 10。
**第一輪**（`1ceb6d9`，與參考 `q100-ref` 十二檔同形）：**受理**——驗收方在探針外量了閉包捕捉的補、補的補（`!(!0 | 1)` ⟹ `0`、`!(@int & !0)` ⟹ `0 | !@int`）、聯集吸收（`1 | !0` ⟹ `!0`）、負數與帶空白的字串的印法、隱藏型別裡的補、`~%List./filter` 裡的補、極小元（`{ @{ !(..0) }: "wide", @{ 1.. }: "narrow" }` 對 `5` 選 `narrow`）、提交後的配方與別名、`--pin`、`status` 印出、宣告 9 的倉裡的 `run`（不寫 ○——補不是 ⊥，D91 不要求；宣告 10 同）與式子形的補（照寫）。全都照 D116。
**驗收數字**（結案建置 tools `dev 1ceb6d9`）：全樹 **2788／0**（交付三輪同；基線 2761／27）；兩支探針 8／8、2／2；conformance **183／183**（L2-144 新增，v0.100.0 只紅它）；盤點腳本與 v0.100.0 逐行同，只差十七格第 2 格 `2 & (@int & !0)`（⊥ → `2`）；身分紅線只差新倉 `encoding=10`；`!0` 的位址等於規格位元組 `80 06 FF 12 00`；跨引擎：v0.100.0 開 10 倉具名拒絕，v0.100.0 寫下的錯值照原樣讀。變異十三個各被擋下；存活的一處（交會分支裡把聯集交給 `do_unify` 的守衛）參考已拿掉。
**值得記住的**：(1) **同形二十三次**，第一輪受理。(2) **對照組本身要量**：原列的「箭頭形得對」是因為箭頭的模式被剖析成 `_`，它對什麼都得 `1`——用一個本身壞掉的形狀當對照，就把缺陷描述成了「表的事」。(3) **預先修訂不得點名新的變體**：第一版的修訂寫了 `Value::Complement`，在 `dev` 上整支測試編不過、全樹基線會在編譯期就停；改成比印出形。(4) **一格會擺盪的量測**：q98 `outside.sh` 的 F 格（表之後 `x: 3`、`x: 4`）在 v0.100.0 上 30 次提交 11 次拒、在本版 8 次拒——與本卡無關的既有非決定性，先前的盤點恰好每次都收。
**記帳**：Inbox 結掉「補集模式鍵在表裡永不匹配」「整數原子的正交補 `!0` 未定義」；新開「箭頭本體裡建的表，模式鍵解不到外層的型別名」（探針撰寫時）、「工作集是表時同一鍵寫兩次，提交的裁決隨執行變動」、「`? :` 的非布林條件讀 `_`，而 `SYNTAX_12` 寫 ⊥」、「展開區間、聯集、補得 `{}`；補的導航讀 `_`」。

## Q-101 — 一組寫入，三種答案（2026-10-24，**第三輪受理**；D117）

**缺陷**：〔量，v0.101.0〕同一欄位兩個衝突的值：`({ x: 3 } & { x: 4 }) & 表` 整個 ⊥、`(表 & { x: 3 }) & { x: 4 }` 本體集合 {3, 4}、字面本體 ⊥——交會在表規則下不滿足結合律；工作集依注入檔的隨機名字先後 fold，提交 30 次拒 13（24 次逐次記：兩筆 `x` 都排在表之前就拒 9／9，否則收 15／15）。
**裁定**：D117（用戶「甲」）——開放記錄的衝突留在欄位（`SPEC_06` §2）；Q2（「甲，代價三不保留」）——值本體當下交會、延後的本體照舊是集合、`=` 不看 ⊥ 的成因、舊倉不保留舊形。乙（值的衝突一律整個 ⊥）未取；Q2 乙（本體集合推到一般記錄）未取：三個以上本體有可相容的一對時，不同分組留下不同集合。
**第一輪**（`0740e06`，與參考 `q101-ref` 七檔同形）：**修補 R-1**——`<=` 與聯集吸收以 `PartialEq` 比交會與自己，讀了 ⊥ 的成因 ⟹ `(A & B) = A` 為真而 `A <= B` 為假；`({ x: 3 } & { x: 4 }) <= { x: 9 }` 由 `#true` 退成 `#false`。成因：工單 §6 把 `<=`／吸收列為射程外，理由沒量而且錯。探針 r6。
**第二輪**（`c023fbc`，與原型同形）：**修補 R-2**——兩個補的移除集合以挑選（`conflict_made`）判序 ⟹ De Morgan 斷：`(!{ a: 2 } & !({ a: 1 } & { a: 2 })) = !({ a: 2 } | ({ a: 1 } & { a: 2 }))` 由 `#true` 退成 `#false`。成因：R-1 的射程點名機制，不變式漏到補。探針 r7。
**第三輪**（`dd178bf`，程式與原型相同、只差註解）：**受理**——探針外量了同一個值的不同寫法提交後同根（補三種寫法 `8e510a25…`、聯集兩種寫法 `d5d80299…`），Q-099、Q-100 的探針外格子對 v0.101.0 只差已記下的隱藏欄位那格。
**驗收數字**（結案建置 tools `dev dd178bf`）：全樹 **2797／0**（交付三輪同；基線 2788／7）；探針 9／9；conformance **184／184**（L2-145 新增，v0.101.0 只紅它，第一輪交付紅它的第 5 格）；盤點腳本十二支與參考逐行同（對 v0.101.0 只差三種：表裡的衝突訊息、`b80f5fb0` → `39ea2364`、`{ ~@a: @int } & { ~@a: @str }` → `{}`）；身分紅線不動。參考的變異 14 個各被擋下（m12 由 Q-098 r2 擋）。
**值得記住的**：(1) **同形二十四、二十五次，兩次都有修補，兩次成因都在驗收方**——同形時兩邊同漏，探針外量的價值就在這裡。(2) **工單「不在射程內」的理由也是主張**：存活的變異 m10 被我拿掉，§6 寫了一句沒量的話（「`{ a: ⊥ }` 落在任何東西裡」）——它說錯了，而交付照它做。(3) **修補的射程也要寫不變式**：R-1 點名 `subset_lte_inner` 兩處，同一個關係（序）在補裡還有一處。(4) **裁定的「同卡後果」是驗收方推的，推錯就要更正**：D117 把「吸收」列進挑選，收尾時改了 STATUS 那一列。(5) 守衛格用字面 `{ a: 1 & 2 }` 時欄位是未求值的 thunk，結構型變異碰不到——改用交會造出的衝突。
**記帳**：Inbox 結掉「⚠ 工作集是表時同一鍵寫兩次，提交的裁決隨執行變動」；新開「提交回報表分支裡的 ⊥，座標印成 `%rules.{摘要}.%val`」（參考實作時）。

## Q-102 — 一個被留下的框（2026-10-24，**第一輪受理**；D118 前一半）

**缺陷**：〔量，v0.102.0；v0.40.0 起每一版〕thunk 的閉包不帶它所在字面那一框；那一框只在以裸名強制時補，而且連強制它那一方的整條鏈一起接上 ⟹ 裸名是動態作用域（`{ p: 1, f: (x -> p), r: { p: 3, z: f 0 }.z }.r` ⟹ `3`）；多段路徑走 `force_coord`、只用閉包 ⟹ 字面那一框整個沒了（`{ p: 1, s: { t: p }, r: s.t }.r` ⟹ `_`）；箭頭只捕捉本體裡自由出現的名字、模式裡的不算 ⟹ 箭頭本體裡的表鍵匹配一切。檔案頂層的同形回根找、讀對。
**裁定**：D118（用戶「甲」）——名字解析到寫下它的節點、交會之後的樣子，在哪裡被強制都一樣；Q2（「甲」）私有欄位只對宣告它的字面裡的名字可見；乙（傳統詞法、交會前）、丙（動態）未取。**拆卡**（「好拆」）：參考第二版量出交會後重封存著的閉包站不住（身分編碼內嵌框 ⟹ 約 n³、根移動），而兩邊都有的欄位在交會當場就被求值（單一字面亦然）⟹ 「交會之後」拆為 Q-103。
**第一輪**（`3c9d012`，與參考 `q102-ref 0a7f145` 兩檔同形）：**受理**——驗收方在探針外量了 `^.`／`^^.` 經路徑讀（不多一格）、表的作用域框、私有欄位、經路徑的遞迴、別名的別名、參數模式 `x @T`、五個讀數不變的根（不動）、宇宙裡的一次性求值、跨兩次提交（`_.g.w` 由 `1` 變 `3`，照 D118 對）。
**驗收數字**（結案建置 tools `dev 3c9d012`）：全樹 **2803／0**（交付三輪同；基線 2799／4）；探針 6／6；conformance **185／185**（L2-146 新增，v0.102.0 只紅它）；盤點十七支與身分紅線對 v0.102.0 逐行同。變異六個各被擋下（第一輪存活兩個——強制時接上呼叫端的鏈、補框放在最外層——補了格子）。
**值得記住的**：(1) **同形二十六次**，第一輪受理。(2) **偵察說「規格寫清楚了」之前，先照那個讀法做一版量守衛**：初判不須裁定，照單段裸名修路徑才量出單段本身是動態的。(3) **裁定選項裡寫「代價未量」的那一半，做參考時真的站不住**——交會後重封撞上身分編碼（內嵌框），回頭問了 Q2、又拆了卡。(4) 逐版二分不要在共用空目錄跑：D82 前的舊版 `eval` 建了 `.oo`。
**記帳**：Inbox 結掉「箭頭本體裡建的表，模式鍵解不到外層的型別名，匹配一切」；「泛型的型別參數在定義時就綁住」併入 Q-103。

## Q-103 — 一個在交會前就綁好的名字（2026-10-25，**第二輪受理**；D118 後一半）

**缺陷**：〔量，v0.103.0〕寫在字面裡的名字，在那個字面與別的記錄交會之前就綁好了——`({ p: @int, s: p } & { p: 5 }).s` ⟹ `@int`、`({ s: p } & { p: 5 }).s` ⟹ `_`（寫成一個字面 ⟹ `5`）；兩邊都寫的欄位當場交會、名字未解（`({ p: @int, s: p + 1 } & { p: 5, s: @int }).s` ⟹ ⊥，同一字面 ⟹ `@int`）；`SPEC_05` §5.1 的 `{ value: "hi" } & @IntBox` ⟹ `{ value: "hi" }`；提交後讀 `_`。
**裁定**：D118 後一半（Q-102 時已裁「甲」）；Q2 私有鍵兩邊都宣告時讀交會後的值。
**設計**（參考 `q103-ref`）：存著的閉包不改（身分內嵌框）；交會出的節點記得由哪些節點交會而來（`node_id`／`merged_from`，不進身分）；讀的時候、只對讀到名字的欄位，把那些節點的框換成交會後節點的視圖；兩邊都寫而讀名字的欄位延後成待交會；宇宙自己的合併照舊當場交會（Q-092 的根）；寫進倉之前落實；先前的配方拆成合取項（兩次演化與一檔同根）。
**第一輪**（`cd7a862`，與參考五檔同形）：**兩項修補，成因都在驗收方**。**R-1**——延後的交會做出的衝突，選擇與演化閘門看不到（都在交會後找 ⊥ 葉子）：連自己字面的兄弟也退步（`{ @{ { s: 6 } }: "y", _: "n" } { p: 5, s: p }` 由 `"n"` 退成 `"y"`），提交後衝突的第二次演化被接受。**R-2**——延後的交會再交會，內層在外層合成框上被找到、依 Q-102 被接上那一框，讀到外層同名的一邊：同一組三個寫入三種分組三種答案。探針 r6（36 格）、r7（8 格）；原型 `q103-r1ref`。
**第二輪**（`80c08ee`，與原型五檔同形）：**受理**——探針外量了清單、巢狀、聯集值、私有鍵、型別軸、並行演化與多次提交的閘門、規模（400 欄 × 10 支聯集演化時間同、`%caid` 同）。
**驗收數字**（結案建置 tools `dev 80c08ee`）：全樹 **2812／0**（交付三輪同；基線 v0.103.0 2803／7）；探針 9／9；conformance **186／186**（L2-147 新增，v0.103.0 與第一輪交付都紅它）；盤點十二支與掃描十支與參考逐行同（對 v0.103.0 只差本卡要的讀數）；變異：參考八個、原型六個，各被擋下。
**值得記住的**：(1) **同形二十七、二十八次**，第一輪有修補，成因在驗收方。(2) **延後一個運算，就要把每個「問它結果的」判斷一起改**：參考把交會延到交會後的節點，而 `conflict_made` 的呼叫點都假設交會當下就是答案——探針、全樹、盤點全綠，只有探針外的選擇路徑量得到，而且退步的是**沒交會過的**值。(3) **「任何分組一個答案」至少要三個寫入**：兩個寫入量不到巢狀的延後。
**記帳**：Inbox 結掉「泛型的型別參數在定義時就綁住」；新開「同一字面兩個值的同名欄位，衝突仍帶訊息」（參考實作時）。

## Q-104 — 一個不知道自己寫在哪裡的引用（2026-10-25，**第一輪受理**；D118）

**缺陷**：〔量，v0.104.0〕`<<path>>` 求成只有路徑的 `Value::Ref`；解參照時名字在觀測那一方的作用域找、找不到回根——D118 改掉的動態作用域，只剩這條路。`{ k: 3, r: <<k>> }.r` ⟹ `_`；`<<^.k>>` ⟹ ⊥ `#out_of_horizon`；`k: 1`、`h: { k: 5, r: <<k>> }` 提交後 `_.h.r` ⟹ `1`；`h: { k: @int, r: <<k>> }` 再提交 `h: { k: 5 }` ⟹ `_`。
**裁定**：不須新裁定——D118；`SPEC_04` §1.2 在 Q-102 時已補明分別「不在綁定的位置」。Q-089「活引用不帶框架」講的是 `$`。
**設計**（參考 `q104-ref`，四個檔 +81／−10）：`Ref` 帶寫下處的框（`RefPath`，`serde(transparent)`；不進身分、相等、序列化）；建構 `<<path>>` 時留作用域（根與位址路徑不留）；解參照在那些框裡找、回根，並算讀了宇宙（拿著引用的值存配方，之後的提交重讀）。
**第一輪**（`d070dd8`，與參考四檔同形）：**受理**——探針外量了表、清單、展開、同形異框（`&`／`=` 不因相等只比路徑而撞在一起）、私有鍵、結構視圖、引用到函式、`<<^^.k>>`、聯集、提交後的清單與表與再交會。
**驗收數字**（結案建置 tools `dev d070dd8`）：全樹 **2818／0**（交付三輪同；基線 2812＋本探針紅 4）；探針 6／6；conformance **187／187**（L2-148 新增，v0.104.0 只紅它）；盤點十二支與掃描十一支對 v0.104.0 只差一行修對的；根逐位元組不動；變異四個各被擋下。
**值得記住的**：(1) **同形二十九次**，第一輪受理。(2) **參考撞牆三次都撞在「讀時換框」**：把節點接到 thunk 閉包 ⟹ `^` 多數一層；換掉舊版本 ⟹ 展開來源被當成容器；剩下引用那一半是死碼——**兩個存活的變異帶我刪掉了它**（讀數與全樹逐行同），而不是補格子。(3) **偵察量出原列沒寫的兩件事，各開一列**：離開寫下處的引用存進倉（須裁）、讀自己字面的欄位提交成答案後不重讀（Q-103「一檔＝兩次演化」的洞）。
**記帳**：Inbox 結掉「`<<k>>` 的裸名只到根找，不走詞法鏈」；新開「離開寫下處的引用存進倉，名字改在存放處解」「讀自己字面的欄位提交成答案後，之後的提交不重讀」。

## Q-105 — 一個讀回來就不認得自己的記錄（2026-10-26，**第四輪受理**；D118＋D110）

**缺陷**：〔量，v0.105.0〕`ComboVal::node_id`／`merged_from` 是 `serde(skip)`：從倉或工作集解碼出的記錄不知道自己是它欄位寫下時的那個節點，`rebind_to_met` 認不出舊框——`h: { k: @int, r: k }` 再提交 `h: { k: 5 }` ⟹ `_.h.r` 是 `@int`（一檔 `5`、不同根）；提交後 eval 裡 `(_.h & { k: 5 }).r` ⟹ `@int`。
**裁定**：不須新裁定——D118（交會之後的節點）＋D110（之後的提交落在同一個座標，就是那個節點上的交會）＋Q-103 的不變式（一檔＝兩次演化＝兩次提交）。
**設計**（參考 `q105-ref 171be60`）：解碼時記錄認領自己的框（閉包裡最外面那個同鍵、同印出值的框）；宇宙的合併裡同一個寫下的欄位留一份；交會後節點的視圖不帶它取代的版本、各欄共用、原子建成值；座標以下，宇宙自己的合併也把兩邊都寫、讀名字的欄位留成等著交會後節點的交會，在那個節點判相撞；讀不到名字的邊當場交會（一種形）；演化關卡另在交會後的節點判一次。
**四輪**：第一輪（`0466ec3`）R-1——字面裡留著待交會的欄位（Q-103 的存形）讀回來認不出、14.8 GB；第二輪（`c311375`）R-2——宇宙自己的合併在座標以下當場交會，`h: { k: @int, r: k }` 再寫 `h: { k: 5, r: 6 }` 只有兩次提交拒；第三輪（`7f60c96`）R-3——展開字面被當成容器、`<<k>>` 從演化關卡漏、分組退步（v0.105.0 一根 → 三根）；第四輪（`4061cce`）**受理**。四輪交付都與參考同形，三次修補的成因都在驗收方。
**驗收數字**（結案建置 tools `dev 4061cce`）：全樹 **2828／0**（298 個結果；交付三輪同）；探針 10／10（r1–r8、g1、g2）；conformance **188／188**（L2-149 新增，v0.105.0 只紅它）；盤點十二支同；掃描十四支只差修對的與就地交會的根；各輪參考的守衛變異十五個（m1–m18）各被擋下；400 欄兩次提交 3.6 s、205 MB（v0.105.0 一檔 >300 s、15 GB）；v0.105.0 的倉照讀、照寫。
**值得記住的**：(1) **同形三十到三十三次**，三次修補都是參考的洞。(2) **排除的理由要逐格量**：§2「跨分組同根不在射程（v0.105.0 已然）」——本卡自己造出 v0.105.0 一根、交付三根的格；而矩陣那格三寫入分組自第一版參考就是兩根，三輪沒看出，因為 r3 只比同一分組重跑。(3) **設計裡「X 照舊」的例外要逐層量**：Q-103「宇宙的合併照舊當場交會——根就是交會後的節點」只在根層成立。(4) 修好一個關卡時 grep 所有「在交會前的框裡讀」的關卡。
**記帳**：Inbox 結掉「讀自己字面的欄位提交成答案後，之後的提交不重讀」；「兩個同樣純的式子」那列的視圖一格結掉；新開「同一字面兩邊都寫的 N 欄記錄，提交的時間隨 N 超線性」「展開做出的 ⊥，之後只寫同一記錄的別欄」；「根上的 `..._.c` 在同一次 evolve 讀不到暫存的 `c`」補 `<<_.k>>` 一格。

## Q-106 — 一個還沒精煉就算出來的矛盾（2026-10-27，**第一輪受理**；D119）

**缺陷**：〔量，v0.106.0〕值語境把還不是值的運算元答成矛盾——`@int + 1`、`(1..) * 2`、`!0 - 1`、`~%Math./add (@int, 1)` 皆 ⊥ `#conflict`，`(1..) == 5` 得 `#false`，`~%Math./add (_, 1)` ⊥；精煉之後答得出數字，不單調（`SPEC_12` §2.1）。演化逐行落地、提交判 ⊥ 即存，於是一個檔 `n: @int`、`r: n + 1`、`n: 5` 提交出 ⊥，`n: 5` 放最前得 `6`（v0.80.0 起）；`h: { k: @int, r: k + 1 }` 再提交 `h: { k: 5 }` 凍成 ⊥。
**裁定**：D119（用戶，甲）——值語境裡還不是值的運算元答 `_`。盤點原把題目問成「⊥ 進歷史（D46）與 D110 相衝」，偵察推翻：真矛盾在精煉下吸收，存 ⊥ 沒錯；把讀了名字的 ⊥ 存成語法的原型紅 8 支（`#divergent` 失去 D56 回報、D57 審計、D33 成因）。用戶裁「三張分開」：第一層箭頭的快照＝Q-107（Ready），關卡的晚到相撞＝Inbox（須裁）。
**設計**（參考 `q106-ref 0174ab8`，兩個檔 +37）：`not_yet_a_value`（區間、補、型別值）；算術與 `==`／`!=` 在剝 `%val` 之前判；`math.`／`complex.` 內建在呼叫前判，`_` 也算。交付另加錨點先封、`str.concat`（同一個函式）、一元 `Neg`（文法到不了）。
**驗收數字**（結案建置 tools `dev b5e8626`）：全樹 **299／2836／0**（交付三輪同）；探針 8／8（r1–r7、g1），Q-105 10／10（g1 兩格預先修訂）；conformance **189／189**（L2-150 新增，v0.106.0 只紅它）；盤點十二支、掃描十四支對 v0.106.0 逐行同；交叉編譯 0 error；變異六個各被擋下。**移根**：只有存過型別算術 ⊥ 的根（見 CHANGELOG）。
**值得記住的**：(1) **會「復活」的 ⊥，先問單不單調，再問歷史規則**——盤點問錯題，差點把一條對的 MUST 裁掉。(2) **存下的狀態分不出的兩種拼法，不能有兩個答案**：`r: 7 & (n + 1)` 與兩筆定義同根 `9dd48139…`，而關卡對它們有收有拒——這是另一張卡要裁的。(3) 交付改對了工單 §6 照抄規格的例子（`5 <= #_`）：**工單引用規格例子也要先在引擎上量**。
**記帳**：Inbox「一個坐標或其第一層的 ⊥ 被凍進歷史」的 ⊥ 一半結掉、箭頭一半＝Q-107；「內建對 `_` 給 ⊥」前一半結掉；新開「配方讀的名字晚到…」「`SPEC_01` §2.6 寫 `5 <= #_` → `#true`」「混血節點做算術答 ⊥」。

## Q-107 — 一個提交時被拍成快照的箭頭（2026-10-27，**第一輪受理**；D120）

**缺陷**：〔量，v0.107.0〕記錄第一層的箭頭本體讀到這個記錄自己的名字時，`project_for_commit` 把它當構造強制成態射，`%closure` 存當下的值（`{ k: @int }`）；同一個記錄裡讀名字的欄位 `r: k` 存語法、讀回來認得節點（Q-105）。`h: { k: @int, f: (x -> k) }` 再提交 `h: { k: 5 }` ⟹ `_.h.f 0` 是 `@int`（一檔與兩次演化 `5`，三個根）。
**裁定**：D120（用戶，甲）——存成節點裡的語法（D110 R-2 的節點版）；`SPEC_05` §3.3 的窄化管以值存下與被強制的算子。乙（窄化的框記得節點）要新存形，且從別的字面取來的態射與節點的箭頭窄化後位元組相同。
**設計**（參考 `q107-ref bed938d`，`lib.rs`＋`unify.rs` +20／−6）：`project_for_commit` 在記錄的每一軸，讀節點名字的純態射 thunk 原樣留下（`reads_its_node`＝D118 的 `reads_names_of`，兩邊都是這個節點）。
**驗收數字**（結案建置 tools `dev a90afaf`）：全樹 **300／2843／0**（交付三輪同）；探針 7／7（r1–r4、g1–g3）；預先修訂三支（Q-105 g1、Q-097 g1、`a_value_not_a_recipe` r2）綠；conformance **189／189**（不加向量：缺陷只在跨提交時出現）；盤點十二支同、掃描十四支只差一個 `<<k>>` 箭頭的根；交叉編譯 0 error；變異四個各被擋下。**移根**：帶讀節點名字箭頭的記錄（見 CHANGELOG）。
**值得記住的**：(1) **只紅守衛的變異要問守衛依據是誰**——偵察原型讓 `%closure` 窄化的守衛紅，量出位元組代價（200 欄 8 倍）才看清那是 MUST 的射程問題，交給用戶裁，而不是自己改守衛。(2) **變異擋不下就補格**：私有軸 `~f` 第一輪沒有格子，補了才擋下。(3) 交付順手修對了參數約束讀節點型別的箭頭（同一個判準看 `@` 軸）；`z: h.f 0` 不經引用時本來就不是「離開寫下處」那一列的形——工單 §6 歸錯了。
**記帳**：Ready Q-107 結；Inbox「一個坐標或其第一層的 ⊥ 被凍進歷史」箭頭一半隨之結（⊥ 一半 Q-106 已結）；「離開寫下處的引用」補記不經引用的 `z: h.f 0` 已讀 `5`；新開「呼叫造的記錄再寫一欄被拒 `#missing_key`」。

## Q-108 — 一句被寫成另一句的話（2026-10-28，**R-1 受理**；不須裁）

**缺陷**：〔量，v0.108.0〕倉把配方存成 `Expr::to_nlang` 印出的文字（`store_codec`）、讀時重剖析；印表機在幾種形上印出另一句話：Apply 的引數以 `@`（非 `@{`）、單元素清單、`<<`、`...` 起頭，或是本體為展開的匿名集；型別註記的一邊是 `!`／`...`（印表機的優先序表把 `!` 排得比 `@` 緊，文法相反）；三元 then 分支以施用引數或區間端點收尾（後面的 ` :` 是 `field_start`）；`...` 後接 `!`。`r: g (@int)` 存成 `r: g @int` ⟹ 提交後讀箭頭本身、與照字寫同根。Inbox「呼叫造的記錄再寫一欄」盤點時被當成交會的事，開卡偵察才量到第一筆就成了註記。
**依據**：`REAL_01` §1.3 第三款（MUST）；不須裁（修印表機，不加文法）。
**設計**（參考 `q108-ref d8eb081` → R-1 `8c5d990`，只動 `crates/parser/src/ast.rs`）：括號照樹決定——引數看最左節點與起頭、註記兩邊要求 own+2、展開要求 own+1、then 分支 `ends_before_a_colon` 才加；優先序表不動。
**驗收數字**（結案建置 tools `dev b7e0a3b`）：全樹 **301／2850／0**；探針 7／7（r1–r5、g1–g2；r1 修訂後 90,000 個式子）；conformance **189／189**（不加向量）；剖析器層 225,503／311,302／437,957 三份語料 0 失敗；盤點與掃描對 v0.108.0 只差兩格修對；交叉編譯 0 error；變異十一個各被擋下。**移根**：含上述形的配方（見 CHANGELOG）。
**值得記住的**：(1) **改印表機要量「好的不變」**——原型把優先序表照文法對調，修好壞的也改了 578 個好的印法（`fmt` 正準形），全樹照樣綠；只有釘了印法的 g1 擋得下。**⚠ 驗收方開卡時寫錯一句、結案前自量更正**：「身分也雜湊這段文字、多一個括號就移動根」是錯的——位址由節點表算（Q-052）；〔量〕對調原型印 `!n @ #true` 而根仍是 `4334d510…`。根移動只因為以前提交的是讀錯的那一句。(2) **豁免要寫前提**：第一輪交付與參考同形，`@{` 起頭不加括號的前提（`@` 後的 `{…}` 不是記錄）沒寫下來，`@{ ...x }` 就破了；探針語料沒有這個運算元，驗收方用更深的隨機語料才量到（R-1，起因在驗收方）。(3) 盤點把成因猜成交會；開卡偵察先量「不需要第二筆寫入」才看清是印表機。
**記帳**：Inbox「呼叫造的記錄再寫一欄」「施用的引數是結構態時…」結；新開「呼叫造的記錄裡讀自己名字的欄位，之後的寫入：三條路同讀數、根不同」（與印表機無關）。

## Q-109 — 一個帶著欄位的數（2026-10-28，**R-1 受理**；D121）

**缺陷**：〔量，v0.109.0〕混血節點只在部分值語境讀 `%val`：交會不結合（`@int & ({ a: 1 } & 5)` ⊥）、字面 `%val` 未強制、內建（第一輪只看算術族，R-1 全登錄表：148 個內建裡 76 個讀錯）、查找鍵、清單施用、三元條件、區間端點、內插、述詞與鍵函式的回答都不讀；沒有 `%val` 的記錄在值語境 ⊥，精煉後答得出數字——不單調，三條路提交出 ⊥。
**依據**：`SYNTAX_06` §4 #6 G6（一切值語境）、`SPEC_08` §3.2.2（態射體內的值語境）、`SPEC_12` §2.1；**一題已裁 D121（甲）**：沒有 `%val` 的記錄在值語境答 `_`。
**設計**（參考 `q109-ref 69f78c8` → R-1 `q109-r1ref be4f378`）：`eval.rs` `read_value_context`（強制、剝 `%val`、保留效果）用於算術、`==`、三元、區間、內插；`unify.rs` 原子型別與區間 × 記錄進 `%val`、交會前強制塌出的 thunk；`lib.rs` 派發處每個內建的位置鍵走值語境，`builtins::carries` 列出交還／施用／照 `=` 比的鍵；`builtins::value_of`、`pred_is_true` 讀元素與回答，`builtin_not_yet` 讓本體的 ⊤ 當 `_`；查找鍵讀 `%val`。
**驗收數字**（結案建置 tools `dev eff9b95`，與 R-1 參考逐位元組相同）：探針 **11／11**（r1–r8、g1–g3；r6 349 個內建呼叫、r7 1388 格單調）；全樹 **302／2861／0**；conformance **194／194**（加 L1-40～44，L1-35 改 `_`）；交叉編譯 0；變異第一輪十一、R-1 二十一個皆被擋下；三條路十四格（內建、三元、查找、區間、內插、述詞）一讀數一根；盤點對 v0.109.0 只差本卡的三格。
**值得記住的**：(1) **「一切 X」要以登錄表驅動**——第一輪參考只改了 D119 那一支 `if`，交付照做、逐位元組同；全登錄表差分一掃才看見；探針 g3 要求每一個內建在表裡或寫明不變的理由。(2) **判單調別叫引擎交會兩個部分施用**——不終止、吃光記憶體（兩度中止背景任務，Inbox）；r7 比讀數的印出形。(3) **變異腳本跑完，worktree 的二進位是最後一個變異的建置**——驗收方拿 `q109-ref` 的舊二進位比對，誤以為 R-1 改了 `==`；重建後兩邊相同。(4) `list.dedup` 的「照 `=`」豁免是死的（清單本身不會是混血），唯一效果是讓 `_` 答 `[]`——豁免要量它擋住了什麼。
**記帳**：Inbox「混血節點做算術答 ⊥」結；新開五列（部分施用交會不終止；D97 下 `_` 與記錄不單調〔須裁〕；純包裝交會時塌時不塌；標準函式庫裸運算元讀錯的一批；聯集在打包引數、清單元素、三元、內插不逐支分配＋`#blur` 進內建被印成字串）。

## Q-110 — 一個不會回來的交會（2026-10-29，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.110.0〕兩個不同的內建交會不返回、記憶體一路長：`(~%Math./add (1)) & (~%Math./add (2))`、`(~%Math./add) & (~%Math./sub)`；登錄表全掃——與另一個內建交會 154／187 個拼法、兩個不同引數的部分施用 97／186 不返回；寫在同一座標時 `evolve`／`commit` 以堆疊溢位中止；放進清單、記錄欄位、聯集、管道、`@option` 皆同。同形的箭頭立即返回。〔讀，插桩回溯〕D105 把內建轉成 `_` 列、本體就是內建本身（以值存），D117 把兩個值本體當下交會 ⟹ 又是兩個內建交會。
**依據**：`SPEC_07` §5.3 定義 1（D105：沒有列的態射是本體為「施用它」的一列；施用答兩者回答的交會）；E2（常值規則的值是態射就施用到輸入上）。不須裁；`SPEC_07` §1.1 D117 補一句「本體是『施用它』的一列也是延後的」。
**設計**（參考 `q110-ref 6a65b7f`，`dispatch.rs` +9／−1）：`meet_value_bodies` 不把帶 `%builtin` 的本體當值當下交會，留在以位址為鍵的本體集合裡，選中時 E2 各自施用。
**驗收數字**（結案建置 tools `dev 4096877`，與參考逐位元組相同）：探針 **5／5**（r1 十九格、r2 順序與分組、r3 三條路、r4 登錄表 245 個 id 全拼、501 格、g1 照舊）；全樹 **303／2866／0**；conformance **196／196**（加 L1-45、L1-46）；盤點 35 份對 v0.110.0 逐行同（一格計時）；探針外二十三格（`acc/q110/outside.sh`：清單、欄位、聯集、管道、有模式的列、巢狀表、帶箭頭運算元的部分施用、`@option`、效應內建、五個內建；倉裡以名字綁定的內建、讀根的交會、三個寫入五種分組）十五格由不返回／記憶體耗盡／`#fuel_exhausted`／`#no_matching_branch` 變對，其餘八格兩版同；倉裡各格三條路與五種分組一根；交叉編譯 0 error；變異八個皆被擋下。
**值得記住的**：(1) **終止性的探針要給行程上限**——每個 `oo` 1 GB 位址空間、10 秒即殺，不返回成紅格，基線 772 秒跑完不拖垮機器。(2) **只延後內建，不延後一切態射本體**——後者讀數全對、單次寫入的根也不動，但箭頭本體寫在兩次寫入時三條路三個根；這個變異第一次跑存活，補了三條路一格才擋下（「另一半」的根要走三條路，不只單次寫入）。(3) Inbox 原列的格子 `(~%List./at (_, …)) & …` 在 v0.110.0 已碰巧繞開（Q-109 讓 `_` 施用答 `_`），缺陷還在——**重量要量缺陷，不是量格子**。
**記帳**：Inbox「兩個不同的內建部分施用交會不終止」結。

## Q-111 — 一個讓行程結束的呼叫（2026-10-29，**R-1 受理**；D122）

**缺陷**：〔量，v0.111.0；`acc/q111/crash_full.py` 44,053 格、`amp.py`／`amp2.py`〕十個內建在某些運算元上讓行程結束——`clamp` 空區間、`percentile` 越界、`add_days`／`add_hours` 溢位 panic；`repeat`／`pad_left`／`pad_right`／`range`／`histogram` 給極大數 panic 或配置失敗；`factorial`／`pow`／`choose`／`slice` 不返回。`pow (2, 2^32)` ⟹ `1`（指數讀成 0）。倉裡 `evolve` 崩潰。〔讀〕內建內部的工作不扣燃料。
**依據**：`TAG_REGISTRY` §2.7.5（D62；D63「panic 都不是答案」）、§1.2 `#numerical_error`／`#fuel_exhausted`；`SPEC_08` §3.1.1（MBU 為 MUST）與 O41；**一題已裁 D122（甲）**：工作量由數字設定的內建先對燃料扣帳（1 + 0.1 × 單位），不夠即視界。
**設計**（參考 `q111-ref 478eb0b` → R-1 `q111-r1ref b92297b`）：`builtins/mod.rs` `bill_output`／`units_of`；`math.rs` 位數估計（`digits` 飽和、超出 f64 的 log10 走位元長度、`choose` 以 k ln n − (n−k) ln(1−k/n) − k − ½ ln(1−k/n) − ln k! 估，不相消）、`clamp` 空區間 ⊥、`pow` 以 `BigUint` 指數；`time.rs` `checked_add_signed`；`stat.rs` 先驗清單後計費、`percentile` 夾秩；`list.rs` 切片只讀區間內的索引鍵（**交付修對了參考的洞**）。
**驗收數字**（結案建置 tools `dev 9b58b6a`，與 R-1 參考逐位元組相同）：探針 **6／6**（r1–r5、g1；r5 登錄表 42,062 格）；全樹 **304／2872／0**（交付三輪同）；conformance **199／199**（加 L1-47、L2-151、L2-152）；交叉編譯 0 error；登錄表崩潰 0／44,053、放大 0；答案差分只差目標內建；燃料邊界六族單調（`acc/q111/edge.py`：翻轉點在約十萬單位，無一翻回）；盤點 35 份對 v0.111.0 同（`outside2` 計時，交替量證實是負載）；變異第一輪十一、R-1 五個皆被擋下。
**值得記住的**：(1) **估計式先對真值量**——參考的 `choose` 照 n^k 估，多估二十萬位，燃料以內被擋；交付在 Q2 自報。(2) **`as` 轉型＋1 在 release 會繞回**——`inf as u128 + 1` ⟹ 0，帳單只剩 1 MBU，10^400 的階乘不返回；修的時候底數不得換成 f64（`pow (10^400, 2)` 在燃料以內）。(3) **「走到終點」的迴圈要以存在的鍵界定**——參考收到「最大鍵＋1」，稀疏清單自帶 10^8 的鍵時仍走空檔；交付量到並修對。(4) 驗收方的 Inbox 列有五格量錯（引數順序、拼法），偵察先更正。
**記帳**：Inbox「標準函式庫一批」拆開（崩潰一半＝本卡）；新開「型別不對的運算元、`/sort` 的序」（須裁）、「`sort_by` 不排」「`json`／`csv.stringify` 讀到表示」「`(3) .. 7`」「`pow` 印 `inf`」「任何 panic 不是具名的 `#internal_error`」「一張有空檔的清單各內建讀出不同長度」。

## Q-112 — 一個被讀成一個值的聯集（2026-10-30，**R-1 受理**；D123）

**缺陷**：〔量，v0.112.0；`acc/q112/sweep.py` 140 個內建、`cells.sh`〕同一個讀法入口不同答案不同——`(1 | 2) + 10` ⟹ `11 | 12`、`~%Math./add (1 | 2, 10)` ⟹ ⊥；`~%List./sum ([1 | 2, 10])` ⟹ `10`；`~%List./sort ([3, 1 | 9, 2])` ⟹ `[1 | 9, 2, 3]`；三元 `_`、內插 `"v=(...|...)"`、`(1 | 2) == 1` ⟹ `#false`；燃料耗盡的 `#blur` 在內建裡被改鑄成 ⊥ 或丟掉、在內插裡成字串。聯集 477 格錯 298、視界 363 格錯 218。
**依據**：`SPEC_08` §3.2.2 第 7 款（聯集照舊逐支分配）與第 1 款（G3）；`SPEC_07` §4 分布律；`SYNTAX_06` §4 #6 值語境清單；`SYNTAX_12` §3；**一題已裁 D123（甲）**：`==`／`!=` 遇聯集逐支分配。
**設計**（參考 `q112-ref a59f058` → R-1 `ab4a61d`）：`lib.rs` 內建派送抽出 `run_builtin`——讀到聯集的打包引數以 `per_branch` 每支各跑一次、讀到視界即答；`value_of`／`pred_is_true`／`shown_of` 的聯集是選擇點，里程表把每一種組合跑一次再以 `union_of_results` 合併，每多一輪 1 MBU；`branch_of` 讓 `sort` 留下讀到的那一支；R-1：一次呼叫之內第 k 次態射施用、引數與上一輪同位置相同就沿用上一輪的答案（在施用之內強制），效應每次施用只做一次。`eval.rs` 三元（補條件先與 `@bool` 交會）、區間端點、內插、`cmp_values`（`==`）走 `per_branch`。
**驗收數字**（結案建置 tools `dev f88ca70`，與 R-1 參考逐位元組相同）：探針 **8／8**（r1–r6、g1、g2；r3 登錄表 840 格）；全樹 **305／2880／0**（交付三輪同）；conformance **204／204**（加 L1-48～51、L2-153）；交叉編譯 0 error；變異十九個，十六擋下、三個為現有引擎上的等價變異（理由在工單 §9）。
**值得記住的**：(1) **為了列舉而重跑要配「重跑的不是已做過的工作」**——第一版參考每種組合整支重跑內建，連述詞的效應也重做（六個元素寫 384 次）；工單只把它寫成必答題，交付量到、如實回報。(2) **態射本體與 thunk 的強制在 `sub_context` 複本裡跑**，脈絡上的狀態流不回外層——驗收方兩次推錯存活變異的原因，插樁才看清。(3) **讀了又留下的元素要留讀到的那一支**（`sort`）。(4) **掃描的期望值由引擎自己合併**——清單的聯集會吸收較長的清單，文字正規化會誤判。
**記帳**：Inbox「聯集在值語境不逐支分配」已結；新開「聯集超過 `max_branches` 被靜默截斷」「清單的聯集吸收較長的清單」（須裁）「`==` 以 f64 比整數」「一個效應被做幾次由求值路徑決定」「內建造的清單與字面清單在 `=` 下不相等」。

## Q-113 — 一個被寫成 null 的欄位（2026-10-31，**R-2 受理**；D124）

**缺陷**：〔量，v0.113.0；`acc/q113/recon.py`、`recon2.py`〕`~%Json./stringify ({ a: 1 })` ⟹ `{"a":null}`，同一個記錄經 `parse` 讀回再寫是 `{"a":1}`——兩個 `=` 的值兩段文字；`~%Toml./stringify ({ a: 1 })` ⟹ ⊥；`~%Csv./stringify` 印出 Rust 的 `Combo(ComboVal { … Thunk { expr … span … } })`；聯集、視界、`_` 欄位與清單元素寫成 `null`；抱著自己的記錄寫成一筆全是 `null` 的記錄。經坐標存下的記錄欄位已強制，所以今天答對——同一個值寫在一行裡與寫在坐標裡答案不同。
**依據**：`SYNTAX_06` §4 #11／#14（全引擎唯一等值）、§4 #6（G6）；`SPEC_08` §3.2.2 第 1 款（G3）、第 7 款（效應不因列舉而重做）；`REAL_03` §6.7（鍵序由內容決定）；**一題已裁 D124（甲）**：CSV 記錄列寫首行。規格原本沒有這三個模組的章節，收尾補 `SPEC_09` §5.1.2。
**設計**（參考 `q113-ref b13d0da` → R-1 `051cc41` → R-2 `55316df`）：`builtins/mod.rs` 的 `written_of` 把要寫的值整棵讀成值——`read_value_context`、混血讀 `%val`、視界記為答案、型別與還不是值的答 `_`、`%` 開頭的鍵不寫，每一層深度加一；R-1：聯集在讀法裡展開成各欄讀數的組合（每多一個 1 MBU），不以 Q-112 的選擇點整支重跑；`written_text` 對每個組合各寫一段再以聯集合併。`json.rs`／`toml.rs` 先過它再交給原有轉換；`csv.rs` 拆開打包引數、依 D124 寫首行；R-2：首行的鍵排序（與 `serde_json`／`toml` 的 `BTreeMap` 同一個序）。
**驗收數字**（結案建置 tools `dev e0f63a3`，與 R-2 參考逐位元組相同）：探針 **9／9**（r1–r7、g1、g2）；全樹 **306／2889／0**（交付三輪同）；conformance **208／208**（加 L1-52～54、L2-154）；交叉編譯 0 error；變異第一輪十五個（十四擋下、一個等價）、R-1 十六個（十五擋下、同一個等價）、R-2 兩個皆擋下。
**值得記住的**：(1) **上一張卡的不變式下一張卡逐條過**——Q-112 收尾剛寫進 §3.2.2 第 7 款的「效應不因列舉而重做」，本卡參考照 Q-112 的選擇點重跑，帶效應的欄位旁邊放三支聯集就寫 4 次（R-1）。(2) **「相等寫成同一段文字」每格要配只差寫法、根相同的對照**——r1 的 CSV 記錄格鍵已照字母序，參考照插入序寫首行也綠；`{ b, a }` 與 `{ a, b }` 根相同而寫兩段（R-2）。裁定裡的「依序」先 grep 正準序條款。(3) 經坐標的值與一行裡的值由不同的強制路徑走到序列化，兩條都要量。(4) 探針的 `split_top` 逐位元組切，非 ASCII 只能走不切的路。
**記帳**：Inbox「`~%Json./stringify`、`~%Csv./stringify` 讀到欄位的內部表示」已結；新開「`~%Json./keys` 答插入序」「不能寫成 JSON 的值寫成什麼」（須裁）。前一版開的「`json.parse` 超過 128 層答短值」照舊。

## Q-114 — 一段讀回來變短的文字（2026-10-31，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.114.0；`acc/q114/recon.py`、`deep.py`〕`~%Json./parse` 128 層起答 `#none`（與不合法的 JSON 同一個答案），`~%Toml./parse` 80 層起答 ⊥ `#conflict`「TOML parse error」（表、陣列、inline table、點號表頭、點號鍵）；`stringify` 寫得出的 128～250 層 JSON、80～240 層 TOML 讀不回來——Q-113 收尾剛寫下的 `SPEC_09` §5.1.2 第 1 款不成立；三百層到五萬層的文字答 `#none`／⊥；降低的 `max_unification_depth` 對 `parse` 無效。上限是 crate 的常數（`serde_json` 128、`toml_edit` 80）。
**依據**：`SPEC_09` §5.1.2 第 1、5 款；`SPEC_08` §3.2.2 第 1、3 款（成因誠實：`#none`／⊥ 說的是「這不是 JSON／TOML」）；`max_unification_depth` 是政策、`HARD_RECURSION_LIMIT` 是原生天花板（W4‴）。不須裁。
**設計**（參考 `q114-ref c7df8be`）：開 `serde_json/unbounded_depth`、`toml/unbounded`；`builtins/mod.rs` 的 `read_deeper` 在轉成值時每進一個容器就對 `max_unification_depth` 檢查，走 `written_of` 同一條視界路徑；`text_too_deep` 在剖析前拿文字深度的上界與 `HARD_RECURSION_LIMIT` 比，保護原生堆疊——JSON 精確（括號計數，跳過字串與跳脫），TOML 逐筆宣告（鍵的點＋容器＋所屬表頭，值裡的點不算，跳過四種引號與註解）。
**驗收數字**（結案建置 tools `dev ddebec3`，與參考逐位元組相同）：探針 **6／6**（r1–r4、g1、g2）；全樹 **307／2895／0**（交付三輪同）；conformance **210／210**（加 L1-55、L2-155）；交叉編譯 0 error；變異十七個，十六擋下、一個等價（剖析前門檻用政策深度：TOML 上界至多高估兩層，`stringify` 寫得出的文件兩個門檻都放行）。探針外：降低的旋鈕生效（v0.114.0 不理會）、`#strict` 答 ⊥ `#max_depth_exceeded`、讀回的 200 層清單與字面同根、TOML `[[a.a.…]]` 十萬層與 CRLF。
**值得記住的**：(1) **拿掉一道上限之前先量「沒有它會怎樣」**——拿掉剖析前的擋，五萬層 JSON、一萬層 TOML 仍不崩潰，探針的 r2 碰不到原生堆疊；實際崩潰點 JSON 一百萬層、TOML 六萬層，r4 改以檔案寫入。(2) **上界的每一種高估都要有一格**——TOML 上界兩次高估（表頭成本加給所有宣告、值裡的小數點），各由混合文件格與兩百個浮點格看見；反方向（數字鍵 `1.1.1…` 不算點）由 r4 擋。(3) **深度預算算呼叫層數**：`stringify` 被包深一層就少寫一層，來回格的期望要在同一個呼叫深度上找。(4) 驗收方同期有六支 v0.111.0 的孤兒 `oo` 跑了兩天（用戶發現），計時讀數不可用；強殺改放行程內部。
**記帳**：Inbox「`~%Json./parse` 讀超過約 128 層」已結（TOML 80 層同族併入）；新開「提交一份 N 個元素的清單，時間隨 N 約平方長」「不合法的文字讀成什麼：JSON `#none`、TOML ⊥」（須裁）。

## Q-115 — 一個被讀成浮點的數（2026-11-01，**第一輪受理**；D125）

**缺陷**：〔量，v0.115.0；`acc/q115/recon.py`、`recon2.py`、`recon3.py`；A＝2⁵³+1、Z＝2⁵³〕九處比較先把整數捨入成 f64——`A == Z` ⟹ `#true`；`/gt (A, Z)` ⟹ `#false`；`A <=> Z` ⟹ `#eq`；`A & (0..Z)` ⟹ `A`、空區間 `(0..Z) & (A..2⁶⁴+1)` ⟹ `Z`、交會重建的界被捨入；格序 `A <= Z.0` ⟹ `#true`；`A | Z.0` 吸收掉一支，吸收哪支看寫入先後（兩顆根）；`A | Z` 照寫入序印；`/clamp (0, Z, A)` ⟹ `A`；`/max_by` 挑出 Z；`10⁴⁰⁰ == 10⁴⁰⁰+1` ⟹ `#true`。經坐標、回呼（`/count`、`/find`、`/filter`）、三元條件、混血 `%val` 同。
**依據**：`SYNTAX_02` §2 #1 數字依數值比較；`SPEC_09` 謂詞「int／float 依值跨比」；`REAL_03` §6.7 正準形由內容決定。比較不須裁；**D125**（用戶裁定甲）：`/clamp` 越界答那個界本身——全樹第一輪在 Q-111 探針 g1 停下才看見這題（它照 v0.110.0 釘了 `clamp (1, 3, 5)` 的浮點根）。
**設計**（參考 `q115-ref 6fefe18`）：`value.rs` 一支 `num_cmp`（整數對整數比 `BigInt`；整數對浮點：NaN 不可比、±∞ 在所有整數之外、其餘 `trunc` 成 `BigInt` 比，相等再看小數部分），九個入口都叫它；`BoundKey(i8, AtomKind)` 保留寫的數；`clamp` 答三個運算元之一。
**驗收數字**（結案建置 tools `dev 8154d02`，與參考逐位元組相同）：探針 **5／5**；全樹 **308／2900／0**（交付三輪同）；conformance **213／213**（加 L1-56、L1-57、L2-156；v0.115.0 紅這三支）；交叉編譯 0 error；變異十七個，十六擋下、一個等價（`trunc` 改 `round`）。探針外〔`acc/q115/acc/out.py`〕：集合、`/dedup`、`/unique`、`/group_by`、以數為鍵的查找、型別交會兩建置同且對；回呼、三元條件、混血 `%val`、聯集逐支分配、寫進 `@int & (0..Z)` 的 `A` 被拒、存進坐標的區間界——交付對、v0.115.0 錯。
**值得記住的**：(1) **全樹要 `--no-fail-fast`**——第一輪在 Q-111 那一格停下，後面的目標沒跑；這次停下的那一格正好是一題裁定。(2) **舊卡的快照根不是規格**：Q-111 g1 釘的是 v0.110.0 答了什麼，不是該答什麼；預先修訂要指名裁定（D125）。(3) **「答錯」先對照型別規則**：`/max (A, Z.0)` 看似錯，其實混型升浮點之下與精確選出再換浮點同答——量過才列不在射程。
**記帳**：Inbox「整數以 f64 比」已結；新開「整數與同值浮點：`<=` 說是同一個、`&` 說不相容」（須裁）。

## Q-116 — 一份存得比寫得慢的清單（2026-11-01，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.116.0；`acc/q116/recon.py`、`acc/inv116/commit.py`〕清單的提交約隨長度平方長（1 萬／2 萬個元素 3.43／18.05 秒，演化 0.33／0.64 秒），十萬個 90 秒內提交不完（1 GB 下 signal 6）；`5 |> [$, …]` 2 萬個 `$` 演化 17.7 秒。〔插桩＋自製 SIGPROF 取樣器〕提交的時間在 `canonical_bodies`、綁定在 `bind_open_terms`：對每一軸的每個鍵 `shift_remove` 再 `insert`。
**依據**：提交的成本由寫入的大小界定（D113 同族）；Q-111 一個呼叫不讓行程結束。不須裁——走訪不是語義。
**設計**（參考 `q116-ref 41f76f3`）：兩處改成一趟照原序重建；分派表只在同名分支重複時搬移，照舊。
**驗收數字**（結案建置 tools `dev f1d9c12`，與參考逐位元組相同）：探針 **5／5**；全樹 **309／2905／0**（交付三輪同）；conformance **213／213**；交叉編譯 0 error；變異四個，兩擋下、兩個等價（重建時反序：提交後讀回的值已是位元組序，量過）。探針外：十八組寫入根逐顆相同；五種探針沒點名的形狀 N 對 4N 3.9～5.3 倍；大根旁邊再提交 0.98 秒（v0.116.0 17.95 秒）。
**值得記住的**：(1) **一個不變式底下可以有三個機制**——偵察量了八種形狀才看見記錄（thunk 身分 O(N²)）與頂層坐標（工作集逐坐標重做）是別的事；只量清單會把本卡寫成三倍大，或把另兩件漏掉。(2) **沒有 profiler 就自己做一個**：SIGPROF＋glibc `backtrace`＋`addr2line`，三十行，比逐層插桩便宜。(3) **計時格要依序跑**：同一支測試檔裡平行的格子把基線讀數拖慢一倍。(4) **被別的缺陷蓋住的同類寫法不改**：表的兩處逐鍵搬移量不到、擋不住，留給記錄那張卡。
**記帳**：Inbox「提交一份 N 個元素的清單」已結；新開「N 個欄位的記錄：還沒強制的身分 O(N²)」（須裁）、「N 個頂層坐標」、「每個元素的記憶體常數大」。

## Q-117 — 一個把其餘重做一遍的坐標（2026-11-02，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.117.0；`/usr/bin/time`；自製 SIGPROF 取樣器 `q117-prof`〕一個檔 N 個頂層坐標，演化約隨 N 平方長（`k_i: i` 250／500／1000／2000 行 1.34／3.75／11.26／38.65 秒；分兩檔同——成本隨工作集，不隨單一檔）；32000 個元素的根上寫 250 個坐標，扣掉固定成本 9.26 秒（空根 1.24）。`evolve_field` 每個坐標：與工作集 `unify_universe`、`note_session_incoming` 與差量再交會——兩次都對每個鍵 `unify_internal`——、`restamp_thunk_effects` 走過全部、工作集與根各深複製。
**依據**：寫入的成本由寫入的大小界定（Q-116 同一個不變式的第三個機制）。不須裁——工作集的結構不是語義。
**設計**（參考 `q117-ref 84b3256`）：工作集與根改共享（`Arc<ComboVal>`，`EvalContext::new_shared`）；新坐標都是工作集與差量裡沒有的資料或 local 鍵、值可直插（原子、不帶 `$` 的 thunk、這些組成的記錄與聯集；不是 `_`、⊥、錨點、視界）、讀到的名字都已在、工作集沒有值讀這些新名字（讀名索引）時原地插入，只重算新值的效應；否則照舊完整交會。驗證模式 `OO_Q117_SHADOW` 每次原地插入旁邊照原路再算一次並比對。
**驗收數字**（結案建置 tools `dev e048e2f`，與參考逐位元組相同）：探針 **4／4**；全樹 **310 個結果／2909／0**（交付三輪同）；conformance **213／213**（開不開驗證模式都是）；交叉編譯 0 error；變異九個，五擋下、四個存活（工作集表示的守衛：不查讀名索引、不擋前向名字、`_` 當可直插、不合併記錄效應——驗證模式四個都抓到，CLI 量不到）。探針外〔`acc/q117`〕：22 組多次演化的 session、77 個現有 `.n` 檔、r1 九種形狀 N＝300——每一步的 savepoint 本體與 `status` 在 v0.117.0、交付、交付加驗證模式三邊逐位元組同；驗證模式合計 4847 次原地，0 次不同。
**值得記住的**：(1) **捷徑要帶一個能逐步比原路的開關**——做參考時三次以為對、三次被驗證模式證明不對（`_`、⊥、讀還不在的名字），另一版在 `merge_axis` 的捷徑讓 L2-108 變色；探針從 CLI 看，看不到提交前的表示，四個守衛的證據只能來自這個開關。(2) **savepoint 不是確定的位元組**：檔名隨機、`parents:` 跟著變，提交後帶時間；比內容前去掉三行，並以兩次基線互比當對照。(3) **工單自己的數字也要對**：「六個既有測試」實為四個，「307 個目標」是 `Running` 行數；規模的絕對秒數今天重現不出（比值同）——判準寫比值是對的。
**記帳**：Inbox「N 個頂層坐標」已結。照舊完整交會的寫法（前向引用、表、spread、pin、`~%Config`、值是 `_`／⊥／視界）一個檔裡每個仍付一次工作集——明文不在射程，未另開。

## Q-118 — 一個每個欄位都帶著整個自己的記錄（2026-11-02，**第一輪受理**；D126）

**缺陷**：〔量，v0.118.0；自製 SIGPROF 取樣器 `q118-prof`〕字面記錄的每個欄位都是 thunk，閉包框是整個記錄（連 `k: 1` 也是），`REAL_03` §6.2 `0x17` 把各幀 Combo 整個寫進 Thunk 的身分 ⟹ N 欄記錄的身分 N² 位元組。2000 欄字面記錄演化 7.65 秒（98% 在 `content_hash`）、提交 13.86 秒；2000 欄讀名字的記錄提交中止（signal 6，4 GB）。提交另有三個引擎自己的 N²：共享的框在標 span、寫效應時每個欄位各 `Arc::make_mut` 深複製一次；`own_its_frames` 每個欄位問一次 `reads_as`；讀舊倉時 `rekey_identity_names` 每個欄位重寫一次框。
**依據**：寫入的成本由寫入的大小界定（Q-116／Q-117 同一個不變式，最後一個機制）。**D126**（用戶裁定乙）：框以該框的身分 digest 進入——身分移動 ⟹ 以 `encoding=11` 閘住。甲（保留身分，引擎內部另用等價鍵）未取。
**設計**（參考 `q118-ref 5960dce`）：`bn_serial.rs` Thunk 臂現行規則寫 `cv.content_hash().digest`（`cache_id` 備忘在共享的 `Arc` 框上），凍結規則與新旗標 `frames_inline` 照舊整個寫出；`storage.rs` `FRAME_DIGEST_ENCODING = 11`，`put_value`／`put_root`／`put_commit` 對宣告 `<11` 的倉包 `with_frames_inline`，讀依序試現行、框整個寫出、隱藏面向放 local、紀元一；三個走訪以舊框指標為鍵備忘（`map_frames_once`、`reads_as` 備忘、`RekeyMemo`），舊 `Arc` 留在表裡防指標重用；`migrate` 說明 v0.101.0–v0.118.0。
**驗收數字**（結案建置 tools `dev 0558429`，與參考逐位元組相同）：探針 **6／6**；全樹 **308／2915／0**（參考與交付各三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0 error；變異十個，十個擋下（第一版夾具沒有隱藏面向，兩個被 encoding 9 的後備路徑救回；夾具太小，改寫鍵名的存活——補 `facet.n` 與 r4 後全擋）。預先修訂 50 支（37 顆根、13 處宣告與 migrate 範圍）。探針外〔`acc/q118/outside.py`〕：五種探針沒寫的形狀 2000／8000 欄提交 2.4～2.9 倍、兩次同根；**12 個舊倉夾具上 v0.118.0 與交付寫同一段源碼，離開碼、根、宣告、讀數逐格同**，v0.118.0 照讀交付寫過的副本；`migrate` 後 v0.118.0 具名拒絕；`identify` 跨行程同。
**值得記住的**：(1) **只改身分不夠**——實驗版只改 `0x17`，演化變線性、提交仍中止；三個走訪的 N² 在身分修好之前被它蓋住。不變式底下的機制要一層一層剝，每剝一層重量一次。(2) **舊倉夾具要帶上會分辨新舊規則的形**——沒有隱藏面向，encoding 9 與 10 的規則算出同一個位址，跳過一代的讀被下一代救回，兩個變異存活。(3) **改位址規則，就讓每個舊倉夾具都跑「兩個引擎寫同一段源碼」**——一張表證明「舊倉照舊規則」。(4) **上一張卡的規模判準要逐種值量**：Q-117 沒量函式坐標，平方留到今天。(5) **驗收方的事故**：為了讓 v0.118.0 提交大表把位址上限提到 12 GB，WSL 整個掛掉；上限一律 2～4 GB。
**記帳**：Inbox「N 個欄位的記錄：還沒強制的身分 O(N²)」已結；「同一字面兩邊都寫的 N 欄記錄」順手結掉；「從根上讀大記錄後面的欄位，燃料耗盡」多記展開形；新開「N 個頂層函式坐標，演化約隨 N 平方長」（開卡時另開的三列——讀大記錄燃料、大表燃料答聯集、拒絕理由寫成讀不回來——仍在）。

## Q-119 — 一張答了它沒讀到的東西的表（2026-11-03，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.119.0；`acc/q119/surfaces.py`、`scale.py`；插桩 `q119-prof`〕`dispatch_morphism` 只要「引數 ∧ 模式」不是衝突就收進匹配（D117），視界不是衝突：模式是視界的分支一律被收下、本體當答案——`{ @{ /f 5000 }: 1, @{ 5 }: 2, _: 7 } 5` ⟹ `1`，十一種入口同；提交過的 2000 列的表讀到一半燃料耗盡，之後每一列都被收下，`_.t 2000` ⟹ `0 | 528 | 1656 | 2538 | 3434`。判不出來那一支的效應也被執行。
**依據**：`SPEC_08` §3.2.2 第 1、2 款；`SPEC_04` §6.5；D113。`SPEC_07` §1.1 第 1 步原文「保留所有未產生 `_|_` 的分支」字面上與 §3.2.2 相衝，補款以 §3.2.2 為準。不須裁。偵察把盤點建議的兩列拆成兩件事（用戶裁「拆」）：大記錄那一列是提交以一份共用燃料強制、用完就把 `#blur` 存進根——下一張。
**設計**（參考 `q119-ref 6a7bad2`，只動 `dispatch.rs`）：`undecided_where_it_looks(模式, 交會)`——頂層視界且模式不是 `_`；記錄逐軸逐鍵、只看模式也有的鍵；還沒強制、寫 `_` 的欄位不算有要求——找到就以那個視界回答整張表；`filter_minimal_branches` 的模式對模式交會改 `unify_unmetered`。
**驗收數字**（結案建置 tools `dev 89a866b`，與參考逐位元組相同）：探針 **5／5**；全樹 **309／2920／0**（最終版參考一輪、交付三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0 error；變異九個，七個擋下、兩個存活理由量過（聯集引數在進分派前逐支分配；「誰比較細」不花燃料後只剩深度耗盡走得到）。探針外〔`acc/q119/outside.py`；`acc/q119/scan`〕：v0.119.0 盤點的 40 份掃描在交付上 36 份逐位元組同、4 份只差計時與亂數組；判不出來那一支的效應不再執行；500／1000 支重疊區間 v0.119.0 答錯的聯集、交付答 `499`／`999`；300 支記錄模式配 2000 欄的引數 v0.119.0 答出全部 300 支——**碰巧對**（只讓第 7 列匹配時它照樣答 299 支的聯集），交付答 `#fuel_exhausted`。
**值得記住的**：(1) **同一個症狀底下可以是兩件事**——「大東西讀到燃料耗盡」，插桩量到讀只花 3 單位，視界是提交存進去的；表的根在修了提交那件之後逐位元組不動，錯的聯集是讀時才有。(2) **基線答對的格子要問是不是碰巧**——把判不出來當成「不比較細」「是匹配」，在真值恰好是「全部」時答對；讓真值只是其中一支，基線就露餡。(3) **守衛的界線要畫在坐標上，不畫在值上**：「引數帶視界就跳過」太粗，「模式有要求的坐標上的視界」才是不變式。(4) **寫參考時借錯標籤**（Inbox 列的 D123）——歸類欄引用的 D 編號也要 grep 原文。(5) **全樹跑時不在同一個 target 重建**。
**記帳**：Inbox「2000 列以上的表燃料耗盡時答一串聯集」已結；新開「記錄模式之間判不出誰比較特定」；「一次查表對每一列各付燃料」補記錄引數；「從根上讀大記錄後面的欄位」補 `r: /f 5000` 的線索（下一張）。

## Q-120 — 一個替鄰居付帳的欄位（2026-11-03，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.120.0；`acc/q120/recon*.py`、`evo.py`、`call.py`、`d110.py`、`alias.py`；插桩 `q120-prof-base`／`q120-prof-ref`、取樣器 `q120-samp`〕宇宙為自己的簿記強制一個值時，把那個值的所有格放在一份燃料下：提交投影（`project_for_commit`）4000 欄 667 格、16000 欄 12667 格存成 `#fuel_exhausted`，兩個 2000 欄記錄同一次提交 667 格、分兩次 0；最後一欄 ⊥ 前面 3999 欄不回報；判在不在 HEAD 的交會（不帶 ctx 的 `Ouroboros::unify`）2100 行起答 `Nothing to commit`；判撞不撞（`meet_clash`）4000 欄起收下衝突寫入、修了提交之後把 ⊥ 存進歷史；R-4／D110 的判斷（`made_in_a_call`、`answer_syntax`、`reads_world`、`evolve_field` 兩處、`meet_coordinate` 合取項）4000 欄改存答案；`syntax_of` 在同一 ctx 強制兩次，讀宇宙而費燃料的欄位旁的無關寫入被拒成 `#conflict at h`（`cannot_keep`）。另：`entry_hops` 只進不出、每次 `sub_context` 整份複製——基線燃料用完的格沒做，所以 Q-118 的線性守衛是綠的。
**依據**：`SPEC_10` §2.3.1 D113 款（「它存什麼、讀到什麼，收下或拒絕哪一筆寫入……不隨宇宙裡有多少別的座標……而變」）；補款「宇宙為自己的簿記強制一個值時，每一格各自一份預算」。不須裁。D110 的 `r: /f 5000` 是演化時另一個機制，拆出 Inbox。
**設計**（參考 `q120-ref 922c778`，`lib.rs`、`unify.rs`、`universe.rs` +105／−18）：`CELL_BUDGET` 下 `force_recursive` 每進一格換一份 `fuel_budget`、出來還原；算一個定義時（`force`、`expand_combo_pending`）關掉；實值記錄在旗標下不收整個大小；十處簿記強制改 `force_each_cell`；只管燃料的 `FREE_MEET`（`Ouroboros::unify`、`meet_clash`），`force_recursive` 進門清掉；`entry_hops` 的鍵離開使用中的集合就刪。
**驗收數字**（結案建置 tools `dev abd782f`，與參考逐位元組相同）：探針 **8／8**；全樹 **310／2928／0**（參考一輪、交付三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0 error；變異十五個，十四個擋下、一個存活理由量過（免費交會裡的定義其內部交會也免費——走得到的只有 `meet_coordinate` 的 D110 判斷，量過的格逐格同）。探針外〔`acc/q120/scan`、`costly.py`〕：40 份掃描 36 份逐位元組同，4 份是計時、亂數組與本卡預期的改變（展開 8000 欄由視界改讀 `8000`；2000 個函式欄位的根由照寫入順序改存正準順序、讀數同，小記錄兩版同根同序）；舊倉夾具兩版同；後面的效應欄位執行次數兩版同（一次）；每欄都撞深度視界的 1000 欄記錄提交 0.43 ⟹ 8.96 秒（⊥ 檢查不再跳過，線性）。
**值得記住的**：(1) **一個守衛綠，要問是不是因為工作沒做完才綠**——Q-118 的線性守衛在基線綠，修好就紅（`entry_hops`）。(2) **借用既有旗標前 grep 它所有讀者**——`UNMETERED_MERGE` 也是 D118 的標記，借它關燃料讓 Q-105 r7／r8 紅。(3) **反查的形狀表要對著不變式列**——「讀宇宙的欄位旁邊寫一筆」不在表裡，`syntax_of` 與合取項兩處是找存活變異時才量到的。(4) **修對了，兩格讀數會變差**：判斷錯而碰巧繞過成本模型的格，修好後撞上它（CHANGELOG 已記）。
**〔2026-11-03 更正，Q-121 開卡〕m12 的存活理由是錯的**：`h: { a: (3000 欄 & 3000 欄).k2999 }`（讀起來是燃料視界）之後寫 `h: { a: 7 }`，v0.121.0 拒成 `#conflict at h.a`——`meet_clash` 直接 `force` 那個欄位的定義、`FREE_MEET` 沒清，定義裡使用者的 `&` 免費。當時量的格子沒有「閉合的貴欄位寫在記錄裡」這一形；Q-121 一併修（`force_once` 進門清 `FREE_MEET`）。
**記帳**：Inbox「從根上讀一個大記錄後面的欄位，燃料耗盡」已結；新開「讀了宇宙的定義撞上視界，演化存視界不存配方」「同一個式子的燃料因寫在哪裡而不同」「寫在一個讀數是視界的配方上的值被無聲吸收」；「一次查表對每一列各付燃料」補交會的成本模型。

## Q-121 — 一筆遇上視界的寫入（2026-11-04，**R-2 受理**；裁定 D127、D127 Q3）

**缺陷**：〔量，v0.121.0；`acc/q121/recon.py`、`shapes.py`、`kept.py`〕寫在視界上的值不見（提交答 `already in HEAD`）、寫在值上的視界抹掉值、`h: { a: (3000 欄 & 3000 欄).k2999 }` 之後寫 `h: { a: 7 }` 被拒（Q-120 m12 揭穿）。
**裁定**：D127 乙「兩筆都留」＋第二問「快照留著，寫入並存」（第一問選項沒寫出存定義會讓視界身分隨路徑而變）；Q3 乙「留下的寫入彼此照判」（R-1 驗收量出裁決隨分法而變；甲＝看讀數就收，未取）。
**設計**（結案 `q121-r2ref 8ae0fce`，`unify.rs`、`lib.rs`）：`meet_coordinate_` 一次走訪答 D110 與「讀起來某處是視界嗎」；遇上視界時攤平先前的框（`meet_sides`）、每邊存逐格走完的形、已決定的寫入交成一個值（⊥ 即回 ⊥）、視界與讀宇宙的配方各自一邊、依（非視界，雜湊）排序去重、左摺成 `pending_meet`；`meet_clash` 在框裡有視界時先拿已決定的寫入彼此判；`force_once` 進門清 `FREE_MEET`。
**修補回合**：R-1（同一組寫入不同先後不同根——借了 D118 存形沒抄 Q-092 r9；起因在驗收方）；R-2（裁決隨分法而變＋`@int`／`77777` 兩顆根；R-1 的 r4「三筆全收」默默選了甲；起因在驗收方）。
**驗收數字**（結案建置 tools `dev 4853bba`，引擎碼與參考逐位元組相同）：探針 **8／8**；全樹 **311／2936／0**（參考一輪、交付三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0 error。變異：第一輪 6（5 擋下、1 等價）、R-1 6（全擋下，「只依雜湊排序」第一版碰巧存活、補值對）、R-2 4（2 擋下；「坐標上相撞照存」走不到、「閘門連沒有視界的框也判」等價，各跑全樹 311／2936／0）。探針外：13 種分法、24 種排列、並行注入（D49 fold 報衝突）、燃料 1e6 下裁決不變（`F, 2999, 88888` 兩種燃料都拒）、v0.121.0 打得開新倉。
**值得記住的**：(1) **借了前卡的存形就抄它整組不變式**（第二次犯；grep 那個函式別的呼叫點旁邊做了什麼）。(2) **驗收格子的預期值要找得到給它的那句裁定**——R-1 的 r4 默默選了甲。(3) **排序類變異存活常是資料碰巧排對**（`77777, 88888` 擋不住、`5, 6` 擋得住）。(4) **`python3 - <<EOF < /dev/null` 靜默不改**——改原始碼寫成腳本檔、改完看 diff。
**記帳**：Inbox「寫在一個讀數是視界的坐標上的值被無聲吸收」已結；新開「補與視界互拒」。「讀了宇宙的定義撞上視界，演化存視界不存配方」照舊開著。

## Q-122 — 一個晚到的名字（2026-11-05，**R-1 受理**；不須裁）

**缺陷**：〔量，v0.122.0；`acc/q122/recon.py`、`shapes.py`、`report.py`〕`r: 7`、`r: n + 1` 之後寫 `n: 5` 不論怎麼分都收下、⊥ 進歷史，配方晚到則拒；十五形同；記錄欄位與清單元素讀成 ⊥ 的配方進提交沒有回報（D56）。
**依據**：`SPEC_10` §2.3.1 D110 款「存語法不得讓衝突晚到」、Q-105 款「它做出的相撞在演化時拒」、§2.2.1、D56；pin 的單位是座標（`SPEC_08` §6.2、`SPEC_10` §2.2.3、D58）。
**設計**（結案 `q122-r1ref 116c702`，`universe.rs`、`main.rs`）：`bottoms_as_read` 照提交的方式交會根與工作集（有被釘座標時走 `pin_commit_merge`），走出**讀起來**是 ⊥ 的座標（配方逐格強制、記錄欄位以 `rebind_in` 在交會後的節點讀；效應、開放項、活引用不碰）；`oo evolve` 每個檔前後各讀一次，新的 ⊥ 落在這筆寫入沒寫的座標（或同一筆的兩個欄位寫同一座標）就拒；展開與表的列照它們的規則；提交回報走同一個走訪。
**修補回合**：R-1（參考對每一筆 pin 整筆放行——比照判 pin 自己座標的閘門，自加例外；交付 8.4 自己量到、當成事實記下；起因在驗收方）。
**驗收數字**（結案建置 tools `dev 229e612`，引擎碼與參考逐位元組相同）：探針 **7／7**；全樹 **312／2943／0**（交付三輪；參考一輪 2942／1，advert r5 隨機身分前置條件，單獨 20／20 綠）；conformance **213／213**（空目錄前後 0）；交叉編譯 0 error。變異：第一輪 13（11 擋下、1 等價）、R-1 3（全擋下，「視圖不看 pin」由另一半擋下）。探針外：並行注入四格（`conc2.sh`，v0.122.0 並行欄逐格同）、pin 十二格（`pin2.sh`，與交付前只差經展開、展開來源、箭頭本體帶來的晚到名字三格）。
**值得記住的**：(1) **新關卡只管舊關卡沒管的，但別照抄舊關卡的豁免**——問「這個特權覆蓋得到 ⊥ 落的那個座標嗎」。(2) **交付方量到的繞過路逐條對規格**——同形交付會把參考的洞當事實記下。(3) **循序與並行可以留下位元組相同的成員而規格要兩種處置**：提交分不出時缺的是一個落盤事實，不是閘門。(4) 前卡驗收射程可能與同卡收尾寫進規格的相反，以規格原文為準（Q-105 r7 預先修訂）。
**記帳**：Inbox Q-106 列（配方讀的名字晚到）已結；新開「並行注入做出的晚到 ⊥」「pin 修不了已提交的 ⊥」「pin 路徑鍵抹掉兄弟欄位」。Q-105、Q-108 列（兩次演化以剛進來的形交會）照舊開著。

## Q-123 — 一個說已經在 HEAD 的覆寫（2026-11-05，**受理，零修補回合**；不須裁）

**缺陷**：〔量，v0.123.0；`acc/q123/recon.py`、`widen.sh`〕已提交的 ⊥ 沒有一條保留歷史的路修得了：一般寫入拒（單調，對）、`rollback` 退整段歷史、移動配方讀的名字 ⊥ 不動（根裡存的是 ⊥，O35）、**pin `r: 3` 演化收下而提交答 `already in HEAD`、成員留著**。pin 寬化、少欄位同。
**依據**：D84 (i)「不移動位置」的注入不是提議；pin 的位置是覆寫（`SPEC_08` §6.2、`SPEC_10` §2.2.3、D58）；D33。
**設計**（`q123-ref df3a376`，`universe.rs`、`main.rs`）：`pin_moves`——`pin_commit_merge` 做出提交會存的根，與 HEAD 的根各自照提交的方式觀測（`project_for_commit`、`canonical_bodies`）後比雜湊；`proposals_at` 與 `head_if_it_holds`（已持有答句、等鎖後 C1）對帶 `pin_coords` 的成員用它，其他成員照交會。
**驗收數字**（交付 tools `dev 2bde335`，引擎碼與參考逐位元組相同）：探針 **4／4**（v0.123.0 2／2 紅）；全樹 **313／2947／0**（參考一輪、交付三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0。變異六個、四個擋下，兩個存活（`head_if_it_holds` 照交會、與未觀測的根比）一起套上全樹與 conformance 同參考。探針外九格（`acc/q123acc/out.sh`）。
**值得記住的**：(1) **換「已持有」的判準時兩邊照提交的方式觀測再比**——直接比雜湊會把寫成字面的同值當提議（第一版參考做出同根空提交）。(2) **「寫相同內容」的另一半要含只差寫法的格**——路徑鍵 `h.k: 5` 的同值 pin 由已持有改成落地並抹掉 `h.r`，探針八形一格都沒有它（Q-113 R-2 的教訓沒在開卡時逐條過）。
**記帳**：Inbox「pin 修不了已提交的 ⊥」已結；「pin 路徑鍵把兄弟欄位抹掉」補本版射程。

## Q-124 — 一個抹掉鄰居的覆寫（2026-11-06，**受理，兩個修補回合**；D128 甲）

**缺陷**：〔量，v0.123.0 加 Q-123；`acc/q124/cells.sh`〕pin 的單位是頂層欄位：`h: { k: 5, r: 6 }` 之後 pin `h.k: 7` ⟹ `{ k: 7 }`；兩層、清單、兩次 pin、一個 pin 檔裡的路徑鍵同抹。
**依據**：D128（甲，pin 只覆寫它寫到的葉）、`SPEC_10` §2.2.3、§2.2.1、`SYNTAX_03` §2 #1、#3；D58、D84、D86、D127（Q-123）。
**設計**（`q124-ref` → `q124-r1ref 61abb0d`；`universe.rs`、`main.rs`）：`pin_leaves` 讀出 pin 寫到的葉；`overwrite_leaves` 只寫那些葉、遇 ⊥ 的祖先不寫；`apply_absorbs` 以葉從被吸收的成員拿掉；`record_of`／`strip_value` 認工作集存下的每一種記錄形（開放記錄、以寫法存著的字面、兩個字面的 `Meet`、D118 框），拿掉的欄位從同字面的閉包框裡也拿掉（每框切一次）；`load_staged` 先吸收再判已持有，`run_commit` 鎖前讀到的成員也先吸收（C1）；pin 工作階段的 `restamp` 只就地刷新成員自己的 thunk 效應。
**回合**：第一輪（`dfbfdf6`＝參考 `42d782d`）不受理——已持有判在吸收前（`x: 2` 再 `x: 1` 落地 `2`，v0.80.0 起）、`restamp` 把旁邊成員的欄位帶進 pin、存成交會配方的座標整個被丟、拿掉的欄位從字面框回來、⊥ 被葉蓋掉。R-1（`2331311`＝`f7fabbc`）不受理——等鎖後 C1 判未吸收的成員，輸家答 `consumed`。R-2（`059e8ef`＝`61abb0d`）受理。**三輪起因都在驗收方**（參考與交付同形同漏）。
**驗收數字**（交付 tools `dev 059e8ef`，引擎碼與參考逐位元組相同）：探針 **13／13**（`dfbfdf6` 8 綠 4 紅於 r7–r10；`2331311` 12 綠 1 紅於 r11）；全樹 **314／2960／0**（參考一輪、交付三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0。變異：R-1 12 個擋 7、R-2 3 個擋 2；存活者一起套上全樹與 conformance 同參考。探針外：`acc/q124acc/run1.sh`–`run15.sh`、`race.sh`、`race2.sh`。
**值得記住的**：(1) **兩組借來的不變式要量相遇的格**（已持有×吸收）。(2) **改粒度要 grep 寫入之後誰改寫成員**（`restamp`）。(3) **存形要走全**（Q-092 `Meet`、D118 框——Q-105 R-1 的教訓第二次犯）。(4) **必答題裡點名的已知呼叫者，發卡前自己配對照量**（R1-Q1 → R-2）。(5) 參考五版裡一版在 2000 欄吸收上提交記憶體爆掉（共用字面框逐 thunk 複製）——成本要量在參考上。
**記帳**：Inbox「pin 路徑鍵把兄弟欄位抹掉」已結；新開「兩筆寫入交會於讀名字的記錄再 pin」「寫回同一個 IO 函式也移動 HEAD」「pin 檔改寫名字讀到舊 IO 綁定」「pin 檔寫記錄兩次後一般寫入被拒」；擴充「配方一層深與字面不同根」「帶展開的記錄是葉」。

## Q-125 — 一個寫完之前就做的觀測（2026-11-09，**受理，六個修補回合**；不須裁）

**缺陷**：〔量，v0.124.0；`acc/q125/cells.sh`、`probe2.sh`–`probe5.sh`〕觀測效應的欄位在演化時當場存答案，用寫到那一行時看得到的綁定：一般寫入讀後面才寫或收窄的名字存聯集或內建本身（效應 0 次）、pin 檔讀舊 IO 綁定、`append_file` 寫進舊路徑、`_.` 只讀 HEAD；`oo run`、`oo test`、`repl` 同。修補回合裡量出更寬：經宇宙裡已有的定義到達（輔助函式、工廠、表與記錄與清單、存下的引用、`~`／`/`／`@`／`%` 軸的函式），錯的順序演化 2、提交後 4、`eval` 後 5 次，兩顆根。
**依據**：`SYNTAX_03` §2 #1（寫入是集合）、D110／D46 ②（觀測格存答案，時點仍在演化）、`SPEC_10` §2.3.1、`SPEC_03` 同時性；Q-124 §2.2.3「同一筆 pin 寫入的欄位與順序無關」。
**設計**（`q125-ref` → `q125-r6ref 79ae964`；`main.rs`、`universe.rs`、`eval.rs`、`lib.rs`）：`Universe::observe_last`——會觀測且經任何讀到達這筆寫入所寫名字的欄位排在其餘之後；每個名字一個深度集合（效應離呼叫幾層，`eval::reads_at` 給層數與引數數，`d + max(x − a, 0)`），在這筆寫入、工作集、HEAD 的五個軸上算到不動點，存下的引用照路徑讀；等待者之間以強連通分量排序。evolve、run、test、repl 共用；`EvalContext.observing` 讓觀測欄位裡的 `_.n` 讀工作集。
**回合**：第一輪（`0699356`＝`deacfaf`）判「誰等」用寫入之前的宇宙；R-1（`3fa8086`＝`e201751`）宇宙裡已有的輔助函式不經過；R-2（`99d6f5d`＝`329eaa4`）呼叫回傳函式一律當答案；R-3（`b2f119c`＝`f16eec5`）兩個布林近似「效應離呼叫幾層」；R-4（`4bff20c`＝`c1459f6`）記錄、清單、元組不是鍵的函式；R-5（`4dcf195`＝`a1a13de`）HEAD 只走 data 軸、存下的引用被吞；R-6（`4c059fb`＝`8108b6d`）受理。**七輪起因都在驗收方**：每輪交付與參考逐位元組相同，洞都是參考的洞。
**驗收數字**（交付 tools `dev 4c059fb`，`crates/` 與參考逐位元組相同）：探針 **15／15**（R-5 交付 14 綠 1 紅，r13 十五格紅十四）；全樹 **315／2975／0**（參考一輪、交付三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0。變異七輪共 52 個、擋 49 個；存活三個（R-4「引數只數第一個」、R-5「路徑段不算引數」、R-6「引用的路徑段不算引數」）都只讓欄位多等，各自套上全樹與 conformance 同參考。探針外 `acc/q125/acc1.sh`–`acc28.sh`；acc20–27 交付與參考逐檔相同，acc28 十二格（指向非 data 軸的引用、包在 HEAD 容器與箭頭本體裡的引用、引用到這筆才寫的名字）兩種順序同根、演化一次。
**值得記住的**：(1) **「用修好之後的宇宙判」本身就是一次讀**，判「誰等」要用寫完之後的宇宙（R-1）。(2) **為擋成本加的「X 一律當 Y」捷徑，量它錯的那一邊**（R-3）。(3) **布林近似數量就量超過它上限的格**（R-4）。(4) **「X 是函式」先 eval 每種能被套用的值**（R-5）。(5) **「存下的值」列出 enum 每個變體×容器每個軸逐一判，同拼法兩軸是碰撞格**（R-6；存形沒走全第三次）。
**記帳**：Inbox「pin 檔改寫一個名字，同檔讀它的欄位讀到舊的 IO 綁定」已結；本卡新開「跨演化的觀測」「pin 換掉 IO 之後根照帶 `#io`」「`=` 把效應算進比較」「互相引用的函式的效應標記取決於先後」「記錄的惰性欄位提交時做兩次」「四千長的引用鏈 stack overflow」「存下的多段引用被呼叫答 ⊥」「提交對經引用的呼叫印 `#conflict` 後成功」。

## Q-126 — 一個是兩個值的名字（2026-11-15，**受理，八個修補回合**；裁定 D129 乙）

**缺陷**：〔量，v0.125.0；`acc/q126/recon1.sh`–`recon6.sh`〕(1) 歷史存配方、之後每讀一次做一次——靜態 `predict_effect` 看不穿箭頭本體、元組引數、別名、`~%List./map`、聯集成員、展開、cocoon、巢狀，提交後 3–10 次；(2) 一個名字兩個值——`q: { a: ~%Math./random (), b: [a, a], e: a = a }` 提交後 `_.q.e` 是 `#false`，單次 `oo eval` 同；(3) 簿記做效應（判 ⊥、判存配方還是答案、讀宇宙的探測）；`t 1` 寫兩次只做一次（force memo 以無位置語法收 `#io` 答案）；(4) 讀惰性欄位的定義與那個欄位兩個值（D129）。
**依據**：`SPEC_10` §2.3.1（判準是有效的 `%effect`，O61）、`SPEC_08` §4.2.4、`SPEC_04` §6、`SPEC_06`（`a = a`）、D109；D129 乙（用戶 2026-11-09）。結卡寫進 `SPEC_10` §2.3.1 新款。
**設計**（`q126-ref` → `q126-r8ref d77d487`；`lib.rs`、`unify.rs`、`universe.rs`、`value.rs`、`main.rs`）：有活動效應的內建執行即記一筆（`EFFECTS_RUN`），簿記處包在 `bookkeeping` 裡、其間這類內建答 `_`；共享表 `OBSERVED`：寫下的節點的一個欄位做了效應、或答案裝著記錄（`holds_a_record`），同一次觀測的讀者讀那個答案（節點以 `node_id`，讀回的框記下屬於哪個節點）；在輸入底下得到的結構，只有讀它可能讀到讀者的 `$`（`reads_its_readers_input`，沿名字走、不設上限）才屬於那次施用；force memo 不收做過效應的答案與裝著記錄的答案，條目記「算它時讀過 `$` 沒有」（`read_dollar`），命中照實記；`unify_memo` 以兩邊交會的節點為鍵的一部分，沒有節點卻裝著節點的值（清單、聯集，任何深度）重算；函式的閉包讀它的節點的視圖，正在讀的節點再出現時留空框，一個節點的視圖讀一次（`VIEWS_READ`）；D129：`oo evolve` 時讀記錄的定義先不做效應地試算，強制到會做效應的節點欄位就留成配方。
**回合**（交付＝參考）：第一輪（`f01f627`＝`d94b85d`）名字指著的記錄、呼叫造出的記錄不算一個名字；R-1（`1c8cea9`＝`8b8243f`）共享表收記錄後同一名字在兩個輸入下值退步；R-2（`a2dfdcd`＝`2a39abe`）表也是函式；R-3（`435d6eb`＝`e66ef99`）以內容為鍵的快取讓兩次呼叫寫法相同再交會成一筆（`unify_memo`）、`%closure`；R-4（`a14c445`＝`52f4f35`）互相讀的函式沒有盡頭（耗盡記憶體）、清單交會；R-5（`9325076`＝`d4dd7c8`）裝著記錄的聯集被當成一筆（自 R-1 參考起）；R-6（`6895983`＝`95f5dca`）本體裡讀記錄每次施用一筆（自 R-2 參考起）、`holds_a_node` 只看 8 層；R-7（`833dbe1`＝`b97a242`）走訪 10 萬步就照舊、memo 命中一律算讀了 `$`（自 R-2 參考起）；R-8（`6356ae9`＝`d77d487`）受理。**八次不受理，起因都在驗收方**：九次交付的引擎原始碼都與參考逐位元組相同（R-5 交付另補一格探針），第六輪起下一輪的洞交付方自己在回報裡量到或指名。
**驗收數字**（交付 tools `dev 6356ae9`，`crates/` 與參考逐位元組相同）：探針 **14／14**（R-7 交付 13 綠 1 紅；v0.125.0 1 綠 13 紅）；全樹 **316／2989／0**（參考一輪、交付三輪）；conformance **213／213**（空目錄前後 0）；交叉編譯 0。變異（R-5 起）：R-5 15 個擋 8（存活七個合成一版全樹與 conformance 同參考）、R-6 4 擋 3、R-7 9 擋 8（n9 寫了走不到）、R-8 3 擋 2（步數上限那個探針外分得出來，1.1 GB 不放探針）。探針外 `acc/q126acc/acc1.sh`–`acc49.sh`、`cost6.sh`–`cost10.sh`。
**值得記住的**：(1) **「X 是記錄」的射程寫「裝著 X 的值」**，對 `Value` 每個變體各配「寫兩次」與「一個名字讀兩次」（R-6）。(2) **「答案屬於輸入」量值的每種形 × 誰先讀兩個順序**（R-7）。(3) **參考裡不放「做不到就照舊」的出口**；射程寫「任何深度」就 grep 每個上限配剛好超過的格（R-7、R-8）。(4) **改一個判斷 grep 它讀的計數器的每個寫入者**（R-8）。(5) **以節點為身分就 grep 所有以內容為鍵的快取**（R-4）。(6) 讓走訪把框接回值就量循環與「N 個同節點互讀」取三個 N（R-5，參考第一版 N³、耗盡記憶體）。
**記帳**：Inbox「記錄經名字在兩次施用裡讀」「一個效應被做幾次由求值路徑決定」已結；「記錄的惰性欄位做效應」解一半（`k: [q]` 仍 2 次）、「頂層別名指向巢狀記錄」箭頭形已解（直接寫的仍 2 次）、「頂層別名 `s: r`」讀數更新仍在；本卡新開「交會後記錄的函式讀到另一個值」「印出 N 個聯集欄位超線性」「map 做出 N 筆記錄燃料用盡後超線性」等。

## Q-128 — 一個先被讀才寫下的名字（2026-11-16，**受理，一個修補回合**；不須裁）

**缺陷**：〔量，v0.126.0；`acc/q128/cost.sh`、`fwd.sh`；插桩 `q128-dbg`〕`k{i}: p + i`、`p` 寫在最後，N=500／2000 演化 3.83／45.20 秒（`p` 在前 0.57／2.11）；記錄、清單、local 坐標讀它，兩個檔、兩次 `evolve` 同；每個坐標讀自己稍後才寫的名字 N=500 11.82 秒。成因：Q-117 只在「新值讀的名字都已經在」且「工作集裡沒東西讀這個新名字」時就地落地，其餘走完整交會加全部重新蓋章。R-1 另量到：經 `_.` 讀名字的坐標不在讀取集（`free_bare_names` 只收 `Bare`／`Parent`），名字後到時不重新蓋它，讀者先寫與名字先寫兩顆根，`OO_Q117_SHADOW` panic——v0.126.0 同，Q-117 捷徑本來的洞。
**依據**：寫入的成本由寫入的大小界定（Q-116／Q-117）；一筆寫入的欄位是集合（`SYNTAX_03` §2 #1）。不改規格文字。
**設計**（`q128-ref 3c13839` → `q128-r1ref 8f3bf23`；只動 `universe.rs`）：工作集的索引記每個名字的讀者；名字後到時只重新蓋讀它的坐標，非坐標軸上的讀者照舊走完整交會；差量裡有 `_` 時新放行的落地照舊走完整交會；讀者的新標記在 context 放開工作集之後才寫回（否則 `Arc::make_mut` 每個名字整份複製）。R-1：讀取集另收 `_.` 錨點路徑的第一段，不經記錄自有欄位與箭頭參數的綁定。
**回合**（交付＝參考）：第一輪（`6e33c38`＝`3c13839`）`_.` 讀者不是讀者；R-1（`b1c9491`＝`8f3bf23`）受理。
**驗收數字**（交付 tools `dev b1c9491`，`universe.rs` 與參考逐位元組相同）：探針 **4／4**（v0.126.0 2 綠 2 紅：r1 錯 8／9、r3 錯 15／30）；全樹 **317／2993／0**；conformance **213／213**（空目錄前後 0）；交叉編譯 0；`OO_Q117_SHADOW` 全樹 0 個 panic（就地落地 91817 次，紅的只有計時格）。成本 N=2000／8000：名字寫在最後 2.22／9.77 秒、記錄 5.75／23.30、各讀自己的名字 4.54／21.22、兩個檔 3.75／19.72。變異：第一輪十個擋九（存活一個：讀自己新名字的值也就地落地，shadow 全樹 0 次不同，理由在工單 §7），R-1 七個擋七。探針外另量：第一輪 52 格、第二輪 108 格。
**值得記住的**：(1) **「讀它的X」對 `PathAnchor` 每個變體與 `$` 各造一格比裸名**；借「讀了哪些名字」的函式先看它收哪些錨點（第一輪）。(2) **存活變異先插桩看它的分支有沒有生效**，條件用讀回的形判（R-1：鍵是 `FieldKey::Path` 不是 `Named`）。(3) **規模格要到幾千、標記格要在同一行程看第二跳**（參考期：500 對 2000 看不到 `Arc::make_mut` 整份複製；`load_staged` 每個行程重蓋）。(4) **讀者拿到標記是兩個機制**：誰是讀者（索引）與給什麼標記（`predict_effect`）；兩序兩顆根而 shadow 不 panic ⟹ 是後者（第二輪）。
**記帳**：Inbox「前向讀取每格 O(工作集)」已結；本卡新開「配方鏈每個讀者重走一遍」「`_.~p` 讀 local 名字」；交給 Q-127：標記一次只傳一跳（清單、記錄的多跳讀者）、`predict_effect` 不認得 `\`、比較、元組、展開等。

## Q-129 — 一個只走了一跳的標記（2026-11-17，**受理，一個修補回合**；不須裁）

**缺陷**：〔量，v0.127.0；`acc/q129/recon.sh`、`pins.sh`、`revroots.sh`〕讀者隔三跳以上（記錄隔兩跳以上），同一組欄位不同順序存出不同的根；四跳清單鏈三種順序三顆根。成因〔讀碼，修法驗證〕：(1) `restamp` 與 Q-128 的就地落地對讀者各跑一次 `refresh_thunk_effects`，`predict_effect` 讀的是那個值重新蓋章前的標記，一次一跳（兩跳看起來對，是提交行程載入時又蓋一跳）；(2) 記錄自己的標記（`ComboVal.effect`）重新蓋章時從不更新。
**依據**：一筆寫入的欄位是集合（`SYNTAX_03` §2 #1）；Q-128 M2「後到的名字把標記給讀它的坐標」——讀者的讀者也是讀者。不改規格文字。
**設計**（`q129-ref c96dbfc` → `4082fd9`；只動 `universe.rs`）：兩條路都沿讀者傳到底——受影響的讀者（讀了標記有變的值，一路下去）先清成純的，再一輪一輪只加不減，每一輪讀上一輪留下的工作集；沒有輪數上限（標記只從純的往上長）。就地落地經 Q-128 的索引找讀者，碰到非坐標的讀者改走整份。記錄自己的標記：原來有而欄位當時沒帶的留下，欄位帶過而現在不帶的拿掉，欄位現在帶的加上；繭不動。
**回合**（交付＝參考）：第一輪（`565839f`＝`c96dbfc`）記錄的標記只升不降，pin 之後五個記錄形存不出純的根（四形 v0.127.0 是對的）；R-1（`f235b0e`＝`4082fd9`）受理。
**驗收數字**（交付 tools `dev f235b0e`，`universe.rs` 與參考逐位元組相同）：探針 **5／5**（v0.127.0 3 綠 2 紅：r1 錯 46／68、r4 錯 9／37）；Q-128 探針 r2 預先修訂三格（v0.127.0 錯 4／21）；全樹 **318／2998／0**；conformance **213／213**（空目錄前後 0）；交叉編譯 0；`OO_Q117_SHADOW` 全樹 0 次不同（開卡參考 100951 次就地落地；R-1 由交付方報 100390 次，驗收方未重跑）。成本與 v0.127.0 同一帶（`cost.sh` 八形 2000／8000 差 5% 內）；IO 鏈 N=200 演化 0.47 秒（v0.127.0 6.39，原因未查）。變異：開卡十個擋八（繭也併標記由既有繭測試與 L2-84 擋；「只比 thunk 標記」存活，理由在工單 §7），R-1 四個（兩個 r4 擋、一個 L2-104 擋、「繭也升降」存活，走不到的理由沒寫出來）。探針外另量：第一輪 pin 十八形 × 五種寫法，第二輪八形 × 五種寫法 × 三個建置。
**值得記住的**：(1) **釘一顆根之前先量同一組欄位的另一個順序**（Q-128 r2 釘了缺陷的根）。(2) **只在某個量下降時才有作用的步驟，要有讓它下降的格子，而且每一種會被重蓋的量各一格**（開卡補了 thunk 的 pin 格，沒補記錄的，第一輪就漏在那裡）。(3) **參考加了一種新的被維護的量（記錄的標記），就列出它每一個寫入者**（R1-Q1 交付方列了十類；驗收方開卡時沒列）。
**記帳**：WORK_QUEUE「互相引用的函式」那一列裡「清單與記錄的多跳讀者」已結，函式 `a`／`b` 對調仍兩顆根（重量不變）；本卡新開 Inbox 三列：已提交的讀者不被後到的名字重蓋、互讀的坐標、pin 之後根不等於一開始就寫純的。沒證明的兩點在工單 §11.1（共用標記位元時整個拿掉；繭）。

## Q-130 — 一個付了整個工作集的視界（2026-11-18，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.128.0；`acc/q130/chain.sh`、`blur.sh`〕每一個落地成視界的坐標付一次整個工作集，演化隨 N 平方長（`k_i: h + i` N=500／1000／2000 9.53／34.60／142.02 秒）。鏈長過深度上限、名字先寫時每一節存成視界，同樣。成因〔讀碼，修法驗證〕：Q-117 的就地落地（`fast_value`）不收 `Value::Blur`，每一個視界走完整交會再重新蓋章。
**依據**：寫入的成本由寫入的大小界定（Q-116／Q-117／Q-128）；視界是快照（D127）。不改規格文字。
**設計**（`q130-ref 0c5c98c`；三行）：視界算可以就地落地的值。兩個前提：坐標原本是空的（既有判斷），視界的讀數不因之後到的坐標而變（`collect_bare_reads`、`root_reads` 不走進 `Blur`，它不登記成讀者）。HEAD 上已有的值不在捷徑裡，提交照舊交會。
**驗收數字**（交付 tools `dev 2716035`，`universe.rs` 與參考逐位元組相同）：探針 **3／3**（v0.128.0 1 綠 2 紅：r1 錯 5／5、r2 錯 5／30）；全樹 **319／3001／0**；conformance **213／213**（空目錄前後 0）；交叉編譯 0；`OO_Q117_SHADOW` 全樹 0 次不同（參考 101418 次就地落地；交付方報 108152 次，驗收方未重跑交付的）。Q-128 八形 2000／8000 與 v0.128.0 同一帶。變異四個（都是放寬「可以就地落地」）：⊥、全部、`_` 由 r2 擋；「收引用」存活——空坐標上交會原樣留下引用，與交會相同，不是缺陷。
**值得記住的**：(1) **探針改了就重新校準基線**：開卡寫 r2 錯 4／30，是補三格之前量的，交付方量到 5／30。(2) **全樹的數字要在探針放進樹之後跑**（開卡寫 318／2998，少了本探針）。(3) **參考的註解也是參考**：`fast_value` 的說明仍寫視界不收，交付照抄；驗收提交改掉。(4) 修了「名字先寫」的超線性，Q-127 草稿的純鏈 N=2000 兩序從約 125 秒降到約 3 秒——卡住 Q-127 的那一項解開。
**記帳**：WORK_QUEUE「配方鏈每個讀者重走一遍」超線性的一半已結，剩「每個讀者各走一次配方」（線性）。開卡新開 Inbox 兩列：清單裝著一筆裡面有效應的記錄、提交時效應做兩次；讀者先寫撞上 HEAD 的衝突到提交才報。

## Q-127 — 一筆寫完才觀測的寫入（2026-11-18，**R-1 受理**；不須裁）

**缺陷**：〔量，v0.129.0；`acc/q127c/pred.sh`、`pinroot.sh`、`cnt2.sh`、`two.sh`〕演化逐欄當場求值，誰觀測、讀到什麼、帶什麼標記，由 `predict_effect`（D110 的 `derived_read`）與 Q-125 的靜態排序事先判。預測失準的那一邊語義就錯：
*   讀者套預測不到的運算子時，兩序兩顆根；
*   名字先寫再 pin，根不是寫純的根；
*   讀者先寫的純鏈每個讀者重走配方（N=2000 34 秒對 3 秒）；
*   清單裝帶效應的記錄，效應做兩次；
*   讀者先寫撞上 HEAD 的衝突到提交才報；
*   `[p % 2]` 存配方。
**依據**：一筆寫入的欄位是集合（`SYNTAX_03` §2 #1）；觀測效應的格存它觀測到的（D110、D46 ②），演化仍然觀測。能記錄就不預測。不改規格文字。
**設計**（`q127-ref5` `0233dcc`；在 v0.129.0 之上 22 個提交，引擎四檔）：
*   一筆寫入先關掉效應試寫，反覆到落地順序定案：每一趟讀上一趟的整筆寫入；沒有欄位讀到比它晚落地的名字，就算定案。
*   讀取記在 `WORK_READS`，讀到的標記記在 `SEEN_LABEL`（只算定義自己那一層）。
*   直接碰到效應的格，在一個觀測框裡觀測一次，留答案；經惰性欄位碰到的留給提交（D129）。
*   cocoon 凝固自己的欄位不算讀惰性坐標（`SOLIDIFYING`）；答案要裡外都沒有標記才算純的（`label_inside`）。
*   `run`／`test`／`repl` 照定案的順序落地。
*   刪掉 Q-125 那條預測路徑的八個函式。
**驗收**：
*   第一輪（交付 `b988fc3`）不受理。開 `OO_Q117_SHADOW` 時 conformance 206／213：試寫跳過重新蓋章；`there` 把這筆寫入的名字算成已在，繞過 Q-117「delta 裡有 `_`」的守門。`oo evolve` 會收下試寫，所以這份不一致會存進 session。
*   R-1（交付 `e2af390`，`universe.rs` 與參考逐位元組相同）受理：
    *   探針 **9／9**（v0.129.0 3 綠 6 紅）；
    *   全樹 **320／3010／0**；conformance **213／213**；交叉 0；
    *   開 shadow 全樹與 conformance 0 次 panic。
*   變異八個：擋下七個；「`run`／`test`／`repl` 照原始順序落地」存活（必答 Q5：這條路的形狀，不是證明）。
**值得記住的**：
1.  **紅線是累積的**：工單 §4 要從上一張整段抄過來。本卡漏抄 Q-129／Q-130 的 shadow 紅線，參考也沒量，是交付方量到的。
2.  **預先修訂也可能釘缺陷**：Q-128 g1「session 留著 `t: _`」釘的是被繞過的守門存下的東西，R-1 撤回。Q-129 r4 另一半三格當初釘的是 pin 之後的根，本卡改正。
3.  **成本格的紅極要有餘量**：r4 只量 `oo run` 時，v0.129.0 是 3.2 到 4 倍對 3 倍門檻，交付方機器上翻綠；加量 `oo evolve`（10 倍）。
4.  **找不到 v0.129.0 會錯的「靜態看不到的到達」**（二十形），那一格只能當守衛。
**記帳**：
*   Inbox 結兩列：清單裝帶效應的記錄效應做兩次；讀者先寫撞上 HEAD 的衝突到提交才報。
*   「pin 之後的根」那一列：`+` 的鏈結了；記錄有自己帶 `#io` 的欄位那一形兩序同根，但仍不是純的根。

## Q-131 — 一個繞回自己的觀測（2026-11-19，**第一輪受理**；不須裁）

**缺陷**：〔量，v0.130.0 對 v0.129.0；`acc/q131/recon.py`、`recon2.py`、`cnt.sh`〕Q-127 讓碰到效應的格對整筆寫入觀測一次。這一格的配方經過環又讀回自己時，問題出在三處：
*   **清單環，效應做兩次**（v0.130.0 回歸）：`a: [E, a]`、`a: [E, b]`／`b: [a]` 演化後 `a.log` 2 位元組，存 `[#true, [#true, ⊥]]`。觀測 `a` 時，從整筆寫入裡把自己的配方又求值一次。
*   **清單環，不同順序不同根**（兩版都錯）：截在哪一層，取決於誰先觀測。十形裡九形有 2 到 4 顆根。
*   **記錄環，提交永遠被拒**（兩版都錯）：環上有 IO 欄位，演化收下；每次提交先把效應做了，再以 `#stack_overflow` 拒存。

**依據**：
*   `SPEC_12` §1.1 第 2 款、§2.2：環上有非純引用的跳，就是 `⊥ #divergent`。純的 `a: [a]` 存 `[⊥ #divergent]`。
*   `SPEC_12` §3.2：記錄是惰性的。
*   D110、D46 ②：效應格存答案。
*   D129：惰性欄位在提交時觀測。
*   不改規格文字。

**設計**（`q131-ref` `bd4ac3c`；`46362c6` 之上五個提交，引擎兩檔 `lib.rs`、`universe.rs`）：
*   觀測一格時，它自己、以及同一強連通分量裡自己式子就有效應的格，在工作集裡讀成 `⊥ #divergent`。
*   自己的與別格的效應，用試寫時 `other_recipe` 計數分開，名字與路徑第一段都算。這個分別只用來排順序、決定截點；挑選照 Q-127。
*   找環用一趟 Tarjan。
*   提交時，`project_for_commit` 記下每筆記錄在根上的家（`HOMES`）。`force_recursive_metered` 在投影堆疊或強制路徑（`FORCING`）上再碰到同一節點，就存根錨的家的配方。

**驗收**（交付 `f700dff`，引擎兩檔與參考逐位元組相同；受理 `51f22aa`）：
*   探針 **5／5**（v0.130.0 1 綠 4 紅：r1 21／21、r2 15／17、r3 4／7、r4 18／54）。
*   全樹 **321／3015／0**；conformance **213／213**；交叉 0。
*   成本和 v0.130.0 同一帶。
*   探針外十形，每種順序：一顆根、效應一次、提交 rc 0（v0.130.0 五形 2 到 4 顆根）。
*   變異七個，擋下六個。「截點指正在投影的位置、不指家」存活：讀數相同、根不同（必答 Q3）。

**值得記住的**：
1.  **每一條紅線都要在探針進樹之後、在上一版也量**：開卡寫「shadow 全樹 0 panic」，那一輪是在探針進樹之前跑的。r4 一進樹，v0.130.0 就 panic（`settle_labels` 讓閉包幀留舊標記，v0.128.0 起）。是交付方量到的。
2.  **回歸出在上一張卡的射程縫裡**：Q-127 r5 沒有一形是環。
3.  **參考第一版把「只因讀別格才碰到效應」用來決定挑不挑**：Q-127 r7、r2、Q-125 r12、L2-83 紅了才改。分類只決定順序與截點。

**記帳**：
*   Inbox 結「互讀的坐標」。
*   新開「環上的標記收斂，閉包幀裡留下舊標記」（shadow 紅，v0.128.0 起）。

## Q-132 — 一個留在閉包裡的標記（2026-11-20，**第二輪受理**；不須裁）

**缺陷**：〔量，v0.131.0 對 v0.127.0；`acc/q132/recon.py`、`fn.py`、`dump.sh`、`pindump.sh`、`acc/q132/acc/*.py`〕標記應該是在最後的工作集裡建一次這個值會得到的標記（Q-128 M2、Q-129）。有四處不是：
*   **thunk 帶的快照**：清、抬、重算三種處理，只在 thunk 自己的標記不純或有變時才走進快照。函式連快照一起存進根，所以先寫函式、後寫它讀的名字，根和一筆寫完不同；pin 成純的，快照裡的 IO 欄位被清成純（v0.127.0 起）。
*   **記錄自己的標記**：重算時只收 `data`、`local`，建構時收五軸。
*   **穿過新名字的環**：Q-128 就地落地等讀者收斂完才把新鍵加進讀者索引，新值自己沒被收斂。開 `OO_Q117_SHADOW` 會 panic（v0.128.0 起）。
*   **函式寫成值**（R-1）：不在記錄欄位裡的函式字面值，建成 `closed` 的記錄、函式體存 `%code`。三種處理遇到 `closed` 不重算，讀者索引也不讀 `%code`（v0.127.0 起）。

**依據**：Q-128 M2、Q-129、Q-129 M5、`SYNTAX_03` §2 #1。不改規格文字。

**設計**（`q132-r1ref` `189c095`；只動 `universe.rs`）：
*   三種處理一律走進快照，有變才換新的 Arc；記錄的標記收五軸。
*   新鍵先進讀者索引，再收斂讀者。
*   一次處理裡共用的快照只走一次（Arc 位址記憶，否則 N²）。
*   簽章不看進快照。
*   `relabel_function`：在 `closed` 的函式值上，從每條規則的 `%code` 重新預測；`collect_bare_reads`、`root_reads` 讀 `Value::Code`。

**驗收**：
*   第一輪（交付 `911f8f2`，與參考 `118e50e` 逐位元組相同）：不受理，開 R-1。探針外量到「函式寫成值」那一族，射程只把函式放在記錄欄位裡。
*   第二輪（交付 `4b7ab8c`，與 `189c095` 逐位元組相同；受理 `93d8ebd`）：
    *   探針 **7／7**。v0.131.0 是 2 綠 5 紅（r1 53／80、r2 7／24、r3 12／21、r4 21／165、r5 12／18；g1、g2 綠）；第一輪交付是 5 綠 2 紅（r4、r5）。
    *   全樹 **322／3022／0**；conformance **213／213**；交叉 0。
    *   開 shadow 全樹 0 panic，紅的只有六個計時格；shadow conformance 213／213。
    *   成本和 v0.131.0 同一帶。
    *   變異：第一輪七個擋下六個，「記憶不分三種處理」等價存活；R-1 七個擋下七個。
    *   探針外另量：交付上全對，不對的只有工單 §6 列的。

**值得記住的**：
1.  **不變式講「某種值」時，grep 它的每一個建構點**：工單只把函式放在記錄欄位裡（thunk），漏了函式寫成值那一整族。
2.  **格子的摘要行要涵蓋每一欄**：摘要只看根數，shadow panic 被報成 OK。
3.  **先量再問裁定**：一度以為 `eval` 和 `predict_effect` 對函式字面值的分歧要裁，原型量完才知道分歧不在這條路上。

**記帳**：
*   Inbox 結「環上的標記收斂，閉包幀裡留下舊標記」、「pin 之後的根」（剩下的 (2)、(4)）。
*   新開七列：函式裡的環提交 abort；讀兄弟的欄位在記錄環上演化被殺；N 個函式欄位的記錄演化平方；施用得到的函式先寫存配方；元組裡的函式值；IO 鏈 N=2000 提交記憶體配置失敗（v0.128.0 起）；展開寫法拿不到成員的效應。
*   既有列「pin 把一個 IO 的值換成純的之後，根照帶 `#io`」補量。
*   **切版前盤點量到、工單沒寫的一筆**〔`acc/rel132/sp.py`〕：頂層記錄展開帶效應成員的模組（`{ ...~%Math }`、`{ ...~%Env }`、`{ ...~%Time }`），一筆寫完的標記從 `#pure` 變成 `#nondet`／`#io`，根移動。這是記錄收五軸的結果：成員落在規則軸。直接寫的 `{ /get: ~%Env./get }` 兩版都是 `#io`（`SPEC_08` §4.2.1），所以這是把一種拼法改到對的答案，不須裁。展開寫法在巢狀、清單、一次性求值裡兩版仍是 `#pure`，新開 Inbox。工單 §2 說「一筆寫完的根不動」，對這一族是錯的——**驗收方的錯**：記錄收五軸時沒有量展開。

## Q-133 — 一個留著答案、其實讀得回來的讀者（2026-11-21，**第一輪受理**；裁定 D131）

**缺陷**：〔量，`acc/q133/recon.py`、`rebuild.sh`、`dbg/rss.py`〕IO 鏈 `k_i: [k_{i+1}]`、`k_N: ~%Env.get p` 的提交峰值記憶體，N=2000 在 v0.127.0 是 116 MB，v0.128.0 到 v0.132.0 是 6 GB（3 GB 上限下中止）。v0.128.0 起鏈上每一格都存一份撞到深度上限、128 層的答案，記憶體裡每一層同時約有十份深複本（`Value` 728 位元組）。

**裁定 D131（乙）**：只因讀了別格才碰到效應的格存配方；自己做效應的格才存答案。這是 D46 判準（「重不重算得回來」）照字面的適用。甲（語義不動、只省記憶體裡的複本）未取：N=2000 仍要 1 GB 以上。

**設計**（`q133-ref` `5e92eaa`；`eval.rs` +48、`lib.rs` +11）：
*   `own_effect` 預測一格自己的效應：讀根上坐標、不在這格快照裡、又不是 `~%` 的名字算純的。
*   在 thunk 的快照裡解到的名字（自己記錄裡的兄弟）照算：快照裡的兄弟是配方，重讀會再做效應。
*   呼叫與管線裡照常預測（參數可能被施用）；原地施用的箭頭字面值看函式體。
*   提交投影裡，帶效應標記而自己的效應是純的 thunk，存配方。

**驗收**（交付 `86ef6c8`，與 `5e92eaa` 逐位元組相同；受理 `bc1b0eb`）：
*   探針 **3／3**。v0.132.0 是 1 綠 2 紅（r1 6／6 提交中止、r2 26／98 存了答案）。
*   全樹 **323／3025／0**；conformance **213／213**；交叉 0；身分紅線與 v0.132.0 逐行相同。
*   開 shadow 全樹 0 panic，紅的只有六個計時格；兩極都是探針在樹裡跑的。
*   成本：IO 鏈提交峰值 N=250／1000／2000 為 36／53／75 MB（v0.132.0 621／2941／6034 MB）；Q-125 IO 鏈 N=500 提交 0.17 秒（20.38）；其餘同一帶。
*   變異四個擋下三個；「原地施用的箭頭不看函式體」是等價變異（Q-127 在演化時就觀測這種格，插樁跑全樹一次都沒走到）。
*   探針外另量十三格對；把 IO 坐標交給純函式的格仍存答案（比 D131 窄，安全那一側）。

**值得記住的**：
1.  **按語法判斷誰「只是讀」會漏掉快照**：參考第一版讓讀兄弟欄位的格也存配方，Q-126 五支紅——快照裡的兄弟是配方，不是存下的答案。對的分法是「名字解到哪裡」，不是「式子長什麼樣」。
2.  **在錯的方向補洞**：s2、s3 讓標記處理在快照裡預測，是替 s1 的錯補洞；s4 之後變異證明它們沒有可觀察的後果，拿掉，問題改記 Inbox。
3.  **子行程輸出不走管線**：記錄鏈的根印出來 68 KB，塞住管線，被誤判成不返回。
4.  **無界的形用 3 GB 上限**：偵察時 WSL 當機一次，當時正跑 8 GB 上限的環形（原因未查）。
5.  **已提交的坐標不能改寫**（`#conflict`），所以存配方的讀者底下的值不會被換掉——D131 安全的那一半理由，驗收時才量。

**記帳**：
*   Inbox 結「IO 鏈 N=2000 提交時記憶體配置失敗」。
*   新開三列：名字遮蔽時標記算錯；把 IO 坐標交給純的函式存答案；呼叫串起來的 IO 鏈演化變慢（v0.131.0 起）。
*   「函式裡的環」IO 那一形順手結掉（切版前量：四種順序與分組都提交、同根）；剩下 `b` 純的那一形（演化吃滿記憶體，v0.127.0 就有）。「讀兄弟的欄位在記錄環上」補量。

## Q-134 — 一條鏈，每個名字走一次（2026-11-22，**第一輪受理**；不須裁）

**缺陷**：〔量，`acc/q134/recon.py`、`where.py`、`dbg/stages.py`、`dbg/sampler.py`；v0.127.0 到 v0.133.0 標籤建置〕`id: (x -> [x])`、`k_i: id k_{i+1}`：純的 N=100 演化 v0.127.0 15 秒、v0.130.0 起 30 秒，N=250 逾 60 秒；末端是效應的 N=100 22 秒、N=250 逾 300 秒。同一條鏈直接 `oo eval` 1.1 秒。
*   **成因 A**：演化分四段（試寫、`observe_write`、`late_bottom`、settled 路徑上輸入相同的第二次 `late_bottom`），每一段每一格都把它讀的鏈從頭走一次——強制的備忘錄在演化時整個關掉（`staged_ok`）。
*   **成因 B1**：`settle_pending` 在巢狀值的每一層先複製整個記錄當快照，只有待交會的欄位才用得到。
*   **B（不在本卡）**：值沒有結構共享，參考上剩下的時間 55% 在 `ComboVal::clone`。

**範圍**：用戶 2026-11-21 選「A＋B1」；B 開 Inbox。

**設計**（`q134-ref-b`：s1 `7d806e2`、s2 `f534b44`、s3' `173d710`；`lib.rs` +205、`unify.rs`、`universe.rs`、`eval.rs`、`main.rs`）：
*   s1：`settle_pending` 只在有待交會的欄位時才取快照。
*   s2：settled、沒有根層展開時，`late_bottom` 只算一次。
*   s3'：演化時，暫存裡一個公開坐標在一次觀測裡存一個值。鍵含世界紀元（宇宙被還原、`relabel`、採用試寫、交會或展開時遞增）、`lookahead`、求值模式、策略、燃料上限。相依只記暫存裡沒有的讀（新坐標落地時丟掉讀過它的）。撞到環、撞上視界、做了效應、讀了 `$` 的不存；命中照扣燃料、要求當下深度加上那一趟的跨度仍在上限內、重放讀到的名字與略過的效應。

**驗收**（交付 `5c8174a`，與 `173d710` 逐位元組相同；受理 `2a733b8`）：
*   探針 **3／3**。v0.133.0 是 1 綠 2 紅（r1 6／6、r2 2／2 都逾時）。
*   全樹 **324／3028／0**；conformance **213／213**；交叉 0；身分紅線與 v0.133.0 逐行相同。
*   開 shadow 全樹 0 panic，紅的只有六個計時格；兩極都是探針在樹裡跑的。
*   成本（演化秒數，新／v0.133.0）：純的 N=100 3.2／29.1、N=250 7.0／逾 60；IO 末端 N=100 0.9／22.5。
*   變異九個擋下六個；「交會時不清空」等價；「新坐標落地不失效」「鍵不含模式」會換值（插樁 63／8007 次）但沒有一個結果變，原因未查，兩項檢查留著。
*   探針外另量 162 格（六種讀法 × 三種值 × 六種順序；HEAD、標準根、讀不到；深度上限 40 的視界邊緣逐一）：與 v0.133.0 逐行相同。

**值得記住的**：
1.  **「回歸」要先量增長**：建議開卡時只量了 N=250 一格就說「v0.131.0 起的回歸」；純的那一形 v0.127.0 就超線性。
2.  **猜成因先取樣**：第一次猜閉包幀的雜湊，量下去是 0；WSL 沒有 perf，行程內取樣（frame pointer＋SIGPROF＋addr2line）指出 `settle_pending` 的快照。
3.  **快取的相依只記「工作集外的讀」**：參考第一版把表達式備忘錄在演化時也打開（鍵不含暫存，Q-127 r6、Q-124 r10 紅），再一版以全部讀到的名字為相依（遞移，每筆 O(N)，Q-133 r1 變慢）且沒擋環——九支紅。
4.  **讀數的格子讀名字，不讀 `_`**：`oo eval -- _` 是 Top；Q-133 探針 r2 那一格因此恆真（Inbox）。
5.  **存活變異先插樁看會不會換值**：兩個存活變異會換值卻沒有一個結果變——檢查留在保守那側，記原因未查。

**記帳**：
*   Inbox 結「配方鏈每個讀者重走一遍」（N=2000 2.2 秒）、「呼叫串起來的 IO 鏈演化變慢」與「經呼叫造結構的鏈，一次求值約 N^2.5」（剩下的併入 B 與提交那一段）。
*   新開四列：值沒有結構共享（B）；呼叫造記錄的鏈提交在 2 GB 下中止；提交那一段也每格重走；Q-133 探針 r2 讀的是 Top。

## Q-135 — 一筆繞回自己的記錄（2026-11-23，**R-1 第一輪受理**；裁定 D132）

**缺陷**：〔量，`acc/q135/recon.py`、`bisect.sh`；v0.119.0 到 v0.134.0 標籤建置〕`a: { e: x, x: a }`：`oo eval` 與提交 v0.121.0 起、演化 v0.123.0 起不返回。成因不在環，在同一個值有兩條路回到自己：簿記走訪每一格一份燃料（Q-120），每條路各算一格，2^256。

**第一次交付**（`a39d048`＝參考 `d6c3dcf`）：兩趟走訪共用「正在走的 thunk」。探針 3／3，但驗收方 800 格（`acc/q135/acc/grid.py`）：每一筆都有兩條路的環仍是路數（走完彈出，第二條路重走），**錯在參考**，不受理。記下走完的 thunk 就線性，但找 ⊥ 那一趟報的是路徑——環閉合在舊 ⊥ 上會冒新路徑，繞回來算不算新座標是語義，交用戶。

**裁定**：D132（乙，按格）；同日第二問，提交清單每個 ⊥ 一次。**射程**（甲）：演化與找 ⊥ 那一趟；提交投影等值共享。

**設計**（`q135-r1-ref` `07caf7b`，`lib.rs` +25／−6、`universe.rs` +408／−58）：`force_cell` 強制一格只到頂；`CellGraph` 以格為節點，讀名字的格連到它讀的格（內容雜湊，其次拼法照詞法範圍；呼叫造的記錄只按雜湊）；字面值已放進別格的值，按語法認出是讀名字；`BottomsRead` 每個 ⊥ 一個 u32 陣列（往它的下一格），`each_fresh` 依序走新的「格、⊥」對，`coordinate_within` 只組到寫入座標更深處。帶上下文、效應不純、帶自由 `$` 的 thunk 不強制。

**驗收**（交付 `627555a`，除 `docs` 與 `5f3280d` 逐位元組相同；受理 `6d6a9b9`）：
*   探針 **5／5**（r3、r4 為 R-1 新增）。v0.134.0 r1–r4 紅、g1 綠；第一次交付 r3 錯 8／10、r4 錯 2／7。
*   全樹 **325／3033／0**（三輪）；conformance **213／213**；Windows 0；身分紅線與 v0.134.0 逐行相同；shadow 只紅六個計時格。
*   變異六個全擋（mE「讀 IO 名字的 thunk 也強制」由樹擋：Q-131／Q-133／Q-134 紅三支）。
*   成本：見 CHANGELOG。

**值得記住的**：
1.  **探針的形要對著不變式列舉**：r2 的環只有一筆有兩條路，參考第一版過了閘門；每一筆都有兩條路才露出路數。
2.  **把「走完」記成鍵，鍵就是語義**：thunk 鍵把 `n4.w0`、`n4.w1` 當一格（v2）；記錄的雜湊在根上與重建時不同（u1）；清單字面值提早展開讓同一格雜湊每次不同（u3）。
3.  **修速度會搬到空間**：每對存完整座標是 N³ 時間與記憶體（u5–u8）；用戶問「是不是在繞圈子」，答案是同時量時間與峰值。
4.  **效應那條規則是承重的**：讓讀 IO 名字的 thunk 也強制，樹紅三支、IO 鏈 1000 不返回（u10）。
5.  **自己報的數字也要回頭對**：驗收方 R-1 的記帳（WORK_QUEUE）與回報寫「與 v0.134.0 判定不同五格、參考四種順序都收」，交付方的 Q4 表與重比 `grid.v.out` 都是三格。

**記帳**：
*   Inbox 結「函式裡的環，提交 abort」「讀兄弟的欄位在記錄環上，演化被殺」。
*   「值沒有結構共享」補一格（提交每筆兩條路的環）。
*   新開四列：簿記走訪的擋環各自為政；路上有效應的環前半先提交，根隨先後而變；經呼叫的格演化每格約 90 ms；清單字面值求值時展開到深度上限。

## Q-136 — 呼叫造出的格（2026-11-24，**第一輪受理**；不須裁）

**缺陷**（兩件，都是 Q-135 R-1 參考引進、帶到 v0.135.0）：
*   **找 ⊥ 那一趟付呼叫的求值**：呼叫鏈 N=250 演化 v0.134.0 6.7、v0.135.0 18.8 秒；IO 末端逾 120。二分在 R-1 參考 u2。三件疊在一起：呼叫造出的值雜湊已在圖裡卻另成格（N 乘深度）；這一趟的 `EvalContext` 沒有備忘錄，每格強制從頭求值；`apply_morphism_dispatch` 為內建函式強制參數的每個具名欄位，經呼叫兩條路的環每格展開整個環。
*   **晚到的 ⊥ 在呼叫造出的記錄裡被收下、提交不回報**：R-1 參考跳過帶上下文的 thunk。v0.135.0 盤點量到第一件；第二件是做 Q-136 參考時手量到的。

**範圍**（用戶 2026-11-23「Ok」）：演化時找 ⊥ 那一趟；第二件併入（同一趟、同一個參考）。

**設計**（`q136-ref`：`605ee92` 引擎、`0805b26` 探針；`lib.rs` +69／−1、`universe.rs` +14／−5）：r1 呼叫造出的值裡認框雜湊、連過去；r2 只活在這一趟的 thunk 存放（Q-134 座標快取的規則）；r5 這一趟裡帶 `%rules` 的函式不強制參數欄位（r3 第一版改到一般求值，內嵌記錄欄位的效應 1 → 0 位元組，捨棄）；r4 不再跳過帶上下文的 thunk。

**驗收**（交付 `5b8f48c`，與 `0805b26` 逐位元組相同；受理 `070736a`）：
*   探針 **4／4**。v0.135.0 r1、r2、r3 紅、g1 綠；v0.134.0 r1、r3、g1 紅、r2 綠（座標即 v0.134.0 的）。
*   全樹 **326／3037／0**；conformance **213／213**；Windows 0；身分紅線同 v0.135.0；shadow 只紅六個計時格。
*   Q-135 的 800 格與 v0.135.0 根、讀數、判定逐格相同（`calll` 六格座標）；本卡 416 格（`acc/q136/grid136.py`）與 v0.135.0 的差別只有四類（漏擋、漏報、副本重印、座標），與 v0.134.0 判定凡 v0.134.0 返回的格全同。
*   變異八個擋下五個；mE（存撞過環的）、mF（不查深度跨度）、mG（存撞視界的）存活：兩張格子 0 格變，插樁命中重算再比各約 2.7 萬次 0 次不同，原因未證，三道檢查留著。
*   成本：見 CHANGELOG。

**值得記住的**：
1.  **受理前重量最近幾張卡結掉的成本列，對上一版**：Q-135 R-1 交付回報的 Q-134 探針 120 秒（上一版 72）就是訊號，沒對；探針的限時只擋不返回。
2.  **跳過一種值就是少看一種格**：每一條跳過規則配一格「被跳過的那種值裡有 ⊥」。
3.  **改了一般求值的步驟，量效應次數，不只量根**：r3 第一版閘門、身分、800 格全綠，效應少做一次。
4.  **一個機制有幾個入口，射程就列幾個**：工單只寫演化，提交那一側照樣付 N 乘深度（`I-318`），驗收時重量才看到。
5.  **迴圈裡的暫存目錄用絕對路徑、建不成就停**：一支比對腳本在家目錄的 `~/.oo` 裡提交了一個宇宙（用戶確認後已刪）。

**記帳**：
*   Inbox 結 `I-050`（經呼叫的格每格約 90 ms）。
*   新開 `I-052`（一般求值裡強制參數欄位）、`I-318`（提交時那一趟付 N 乘深度）。
*   `meta/WORK_QUEUE.md` 2026-11-24 封存與編號（`meta/work_queue_archive/`，收弧 3e）。

## Q-137 — 答案在原處讀（2026-11-24，**第一輪受理**；不須裁）

**缺陷**：`I-318` 記的「提交時找 ⊥ 那一趟付 N 乘深度」。成因原先寫的是「讀回來認不出是呼叫造的」，那是推測（沒標原因未查）；偵察量下來是：呼叫的參數做了效應，答案存下（D131），N 節的鏈存下 N²／2 筆記錄，找 ⊥ 那一趟對每一筆付整棵子樹的複製（`force_cell(v.clone())`、`rebind_in` 的欄位複製、`solid_combo_expansion_cost` 推進清單時複製每個值），N³。而且不只那次提交：之後每一次演化、提交都付（N=100 之後寫 `x: 1` 演化 13.9 秒，v0.134.0 2.1），第一次演化也在一般求值裡付同一支掃描（9.2 秒）。

**範圍**（用戶 2026-11-24「開」）：找 ⊥ 那一趟的三個入口（演化前、演化後、提交）與一般求值裡呼叫那支掃描的三處。

**設計**（`q137-ref`：`d7a16a6` 引擎、`709d9e1` 探針、`b0c8f61` 收緊 r1；`lib.rs` +19／−13、`universe.rs` +15／−6）：掃描在原處看；這一趟裡算好的記錄不經強制直接讀；不是 thunk 的欄位借用。這一趟 5.4 秒 → 47 毫秒。

**驗收**（交付 `ba5c19d`，兩個引擎檔與 `d7a16a6` 同一個 blob；受理 `290af24`）：
*   探針 **3／3**。v0.136.0 r1 三步、r2 紅，g1 綠；v0.134.0 r1 提交那一步、r2、g1（Q-136 的副本重印）紅。
*   全樹 **327／3040／0**；conformance **213／213**；Windows 0；身分紅線同 v0.136.0；shadow 只紅六個計時格。
*   832 格（Q-136 的 416 格，加上每筆記錄帶 `~%Env.get` 的同一組）、Q-135 的 800 格，與 v0.136.0 逐格相同。v0.136.0 盤點腳本重跑，讀數相同，計時差三成以上的 13 處全部變快。
*   變異六個擋下五個；r1 之後演化的上限起初 4 秒，放回複製的三個變異都存活，收到 2.5 秒（參考 1.7、v0.134.0 2.1）。mE（這一趟從不強制記錄）存活：兩張格子 0 格變、spread 六格相同，原因未證，守衛留著。
*   成本：見 CHANGELOG。

**值得記住的**：
1.  **寫進 Inbox 的成因要標「原因未查」或附量測**：`I-318` 寫的成因是推測，開卡偵察時才推翻。
2.  **成本列要量「之後的下一步」**：Q-136 驗收只量了存下答案的那次提交；每次都付的是之後的演化與提交。
3.  **探針上限對著變異收**：4 秒擋不住放回複製的三個變異；上限要先跑變異再定。
4.  **工單末尾預開交付回報那一節**（§8 模板）：這張漏了，交付方自己補標題。
5.  **CHANGELOG 的斷言要對每一種形量**：v0.136.0「每個 ⊥ 一次」只量了配方形。

**記帳**：
*   Inbox 結 `I-318`。
*   新開 `I-319`（存下的答案裡的 ⊥ 逐份印，待裁）。

## Q-138 — 提交每格算一次（2026-11-25，**第一輪受理**；不須裁）

**缺陷**：`I-044` 提交那一側。列上記的成因是「值沒有結構共享」；偵察量下來是提交投影裡的兩件事：
*   **記錄從第二條路再到就再算一遍（2^L）**：投影為了看預測為純的定義做不做效應（Q-126、D131），強制到底；記錄不在 `FORCING` 路徑上就再展開。每筆兩條路的環提交 L=16 37.9 秒、L=64 中止。只強制一層的反事實讓環線性，但兩張格子裡帶效應的 56 格從存答案變存配方——強制到底是為了看效應，不能拿掉。
*   **投影時沒有座標快取（N²，記憶體 N³）**：Q-134 的快取只在 `staged && memo_enabled`（演化）時開。呼叫造記錄的鏈 N=100 提交 2.4 GB 被拒。

**範圍**（用戶 2026-11-24「ok 開這張」）：提交投影的兩個入口（`Universe::commit`、pin 的合併）。

**設計**（`q138-ref`：`34d5b4f` 引擎、`2b3e438` 探針、`9bfe23e` g1 加兩個分兩半提交的形；`lib.rs` +27／−4）：`PROJECTING_ROOT` 在頂層投影時開座標快取，開始、結束各清 `COORDS`；`MET_IN_FIELD` 記一欄裡強制過的節點，再到就讀成 `HOMES` 裡的家；做了效應（`effects_run` 動了）才在外層再強制一次，存那個值。

**驗收**（交付 `21c02c4`，`lib.rs` 與 `34d5b4f` 同一個 blob，探針與 `9bfe23e` 相同；受理 `69843de`）：
*   探針 **3／3**，跑兩次。v0.137.0 r1、r2 紅（三形 `CRASHED`；r2 rc 1），g1 綠；v0.134.0 三支都紅。
*   全樹 **328／3043／0**；conformance **213／213**；Windows 0；身分紅線同 v0.137.0；shadow 只紅六個計時格。Q-134／135／136／137 探針綠。
*   832 格、800 格與參考、與 v0.137.0 逐格相同。IO 鏈 N=250 演化與 v0.137.0 交替各兩輪 52.36／53.29 對 54.34／51.96 秒：參考量時的 70.95 是雜訊。
*   變異七個擋下五個。mE、mF（座標快取開始、結束的清除各拿掉一道；mEF 兩道一起）存活：全樹、兩張格子都不變，`Universe::commit` 開頭的 `clear_force_memo` 蓋過它們。工單標「本項無探針」，清除留著。
*   成本：見 CHANGELOG。

**值得記住的**：
1.  **Inbox 寫的成因也要開卡前量**：`I-044` 的「沒有結構共享」是 Q-134 的取樣推出來的；提交那一側實際是兩件別的事。
2.  **g1 要有分兩半提交的形**：探針第一版 g1 全是一次提交的形，擋不住 mA（拿掉「做了效應才再強制」）；兩張格子擋下 21＋3 格，全是先寫一半、提交、再寫另一半。
3.  **交付方沒跑的格子驗收方要跑**：這次交付回報寫明 832／800 格沒跑。

**記帳**：
*   Inbox `I-044` 留著，記上 Q-138 的結果（提交那一側結掉，共享那一半仍在）。
*   新開 `I-320`（讀已提交的環展開到深度上限，開卡時已寫進表）。

## Q-139 — 寫下的效應做一次（2026-11-25，**第一輪受理**；不須裁）

**缺陷**：v0.138.0 盤點 `I-016` 的 pin 那一格（pin 提交 4 個位元組，v0.137.0 2）。偵察量下來是三件：
*   **提交把一個效應做兩次（v0.138.0 的回歸，不只 pin）**：Q-138 先問一欄做不做效應，做了就再強制一次存值，第二次又做；函式施用裡的效應不經名字讀取，`OBSERVED` 沒有它的鍵。
*   **判「已持有」做效應（v0.123.0 起）**：`pin_moves` 照提交的方式觀測兩個根，每次載入工作集都判 ⟹ pin 演化之後每一次 `oo status` 寫檔。
*   **pin 那個入口 2^L**：`pin_moves` 的第二次投影讀到第一次在 `OBSERVED` 留下的記錄。經呼叫的環 L=8 `status` 8.6 秒、L=16 逾 60。Q-138 只量了提交那個入口。

**範圍**（用戶 2026-11-25「開」）：兌現 Q-126（效應只由觀測做）與 D131（做了效應的存答案——一次）。

**設計**（`q139-ref`：`1cb4bb8` 引擎、`6be35a3`／`c5e1b51` 探針；`lib.rs` +58／−3、`universe.rs` +13／−1）：提交問效應時記一本這一欄的效應帳（內建、引數雜湊、答案），存值那次讀帳；`pin_moves` 在簿記裡投影，略過了效應就當提議，`JUDGING` 時沒略過效應的記錄照記；頂層投影開始時 `forget_kept_records`。第一版（`13a4cd0`，問的那一次整個放進簿記）讓經呼叫的環提交回到 2^L；讓簿記也記錄則 Q-126 `r9-stored-beside` 讀成 `_`——不用。

**驗收**（交付 `fcc1334`，引擎與 `1cb4bb8` 無差異，探針與 `9960d03` 相同；受理 `f95727f`）：
*   探針 **3／3**，跑兩次。v0.138.0 r1 13／16、r2 3／5 紅，g1 綠；v0.137.0 r1 8／16、r2 紅，g1 綠。
*   全樹 **329／3046／0**（交付方三輪）；conformance **213／213**；Windows 0；身分紅線同 v0.138.0；shadow 只紅六個計時格。Q-126、Q-134–Q-138 探針綠。
*   832 格、800 格與參考、與 v0.138.0 逐格相同；效應格子與參考逐行相同。pin 旁經呼叫的環 L=64 `status` 0.41、pin 提交 0.54 秒。`held.sh` 三形同 v0.138.0。
*   變異五個擋下四個。mF（略過了效應仍比兩個根）存活：兩邊在那一葉本來就不同。工單標「本項無探針」，判斷留著。
*   交付方 §8.3 兩處更正成立：`pin_moves` 的呼叫者是 `proposals_at`（`load_staged`）與 `head_if_it_holds`（提交路徑）；v0.138.0 校準那一格是後寫五形兩次、三形一次。

**值得記住的**：
1.  **效應次數每個入口都要量**：Q-138 只量了一次寫下的提交；pin、`status`、`g` 後寫各是一個入口（已寫進量測紀律）。
2.  **「讀到存下的答案」要對每一種效應的來源量**：函式施用裡的效應不經名字讀取，名字層的記憶擋不住它。
3.  **簿記與記錄的保留是兩件事**：把整個「問」放進簿記會一併丟掉記錄，環又回到 2^L；所以分成效應帳（只管效應）與 `JUDGING`（只在 pin 的判斷保留記錄）。

**記帳**：
*   Inbox `I-016` 留著（觀測時機仍要裁），記上 pin 那一格結掉。
*   新開 `I-322`（開卡時已寫進表）。

## Q-140 — 讀回的欄位是一個值（2026-11-26，**第一輪受理**；不須裁）

**缺陷**：v0.139.0 盤點 `I-322`（讀者先提交、`g` 後寫，讀者各做一次效應，v0.122.0 起）。偵察（插樁 `acc/q140/dbg1.py`、`dbg2.py`）：HEAD 的根從倉裡讀回，頂層欄位的 thunk 閉包是空的、強制時沒有 `lexical_frame`；Q-126 的 `OBSERVED` 以節點為鍵，認不到；`COORDS` 不記做了效應的值。列上原寫的「讀回的框是副本」猜錯了——是根本沒有框。

**範圍**（用戶 2026-11-25「開」）：兌現 `SPEC_10` §2.3.1 Q-126 款第 2 條。`I-021`（同一個巢狀記錄兩個身分）成因不同，不併。

**設計**（`q140-ref` `abe1b93`；`lib.rs` +6）：`force_once` 取鍵的框時，thunk 沒有 `lexical_frame`、閉包空、不帶呼叫輸入，而且 `PROJECTING_ROOT` 開著，就以 `ctx.root` 當它的節點；之後照 Q-126 原路記與讀。第六版：r2（記錄也記，「唯一的框就是根」）清單鏈 N=1000 22–25 秒；r3（每個根一張「每種寫法幾欄」的表）Q-129 r3 紅；r4 只在投影裡；r5 改成只認放上根框的那一欄；r6 拿掉表與「恰好一欄」的檢查（變異證明沒有作用）。

**驗收**（交付 `03fbb17`，`docs/` 以外的樹與 `abe1b93` 相同；受理 `f68a241`）：
*   探針 **4／4**，跑兩次。v0.139.0 r1 20／22、v0.138.0 21／22 紅，r2、r3、g1 綠。
*   全樹 **330／3050／0**；conformance **213／213**；Windows 0；身分紅線同 v0.139.0；shadow 只紅六個計時格。Q-126、Q-134–Q-139 探針綠。
*   832 格、800 格與參考、與 v0.139.0 逐格相同；效應格子與參考逐行相同。清單鏈 N=1000 提交 7.7 秒（v0.139.0 16.9）。
*   變異五個擋下兩個（mA 不給鍵、mB 不記記錄）。mC（演化也以根當鍵）、mD（帶呼叫輸入）、mE（閉包不空）存活：工單標「本項無探針」，三道條件留著。
*   工單 §7 的 v0.139.0 11.23 秒（Q-129 那一形）重現不了，交替三輪兩邊都是 8.3–8.6；交付方 §8.3 的行號更正（5782）成立。

**值得記住的**：
1.  **「認不出」先問有沒有鍵，再問鍵對不對**：開卡前的猜測是「框是副本、以指標認不出」；插樁一看，讀回的根欄位根本沒有框。
2.  **參考的每一道條件都要變異**：r5 的計數表與一欄檢查看起來是在保護正確性，變異證明兩者都沒有作用；拿掉之後少一張每個根要重建的表。
3.  **對照組的數字也要交替重量**：工單寫的 v0.139.0 11.23 秒是單一樣本，讓「本卡讓 Q-129 那一形變快」看起來成立。

**記帳**：
*   Inbox `I-322`、`I-321` 結；`I-023` 重量後結（`acc/rel140/rows.sh`：三形 v0.139.0 起已是 1、`random` 版存進歷史 `#true`）。
*   `I-021` 留著，記上重量。

## Q-141 — 提交只記必須是一個值的（2026-11-27，**第一輪受理**；不須裁）

**缺陷**：v0.140.0 盤點 `I-323`（清單鏈的提交記憶體隨鏈長線性長大；N=4000 在 3 GB 下被拒，v0.139.0 存得下）。v0.140.0 的回歸，D132。Q-140 驗收量了清單鏈的秒數，沒量記憶體——驗收方漏的，盤點才發現。

**偵察**（插樁 `acc/q141/dbg1.py`、`dbg2.py`；反事實 `acc/q140/m6/oo-mA`、`oo-mB`）：提交投影時根上每一欄給出的清單都記進 `OBSERVED`，`written` 與 `syntax` 各一份；第 i 節是展開到深度上限的整條清單（2(N−i)+1 個節點，封頂 257），沒有 thunk。成因兩半都是既有的：`I-051`（元素當下算）、`I-044`（不共享結構）。反事實證明 v0.140.0 的清單鏈加速就是靠記住每一節：快與大是同一件事。

**設計**（`q141-ref` `b9b987a`／`aa19bb9`；`lib.rs` +24／−1）：`force_once` 在 Q-140 把根放進框時設 `on_root`；記錄的條件在 `on_root` 時多要求 `holds_a_thunk`（值裡任何一層有 `Thunk` 或 `Ref`；走記錄六軸、union 成員、range 界）。r1 把條件放在所有框：Q-134 r2 燃料耗盡（`oo eval` 裡 120 層的清單交給函式 600 次，要記住那個值）——只放在根那一條。

**驗收**（交付 `e86ba5e`，`docs/` 以外的樹與 `aa19bb9` 相同；受理 `a1c3ee1`）：
*   探針 **3／3**，跑兩次。v0.140.0 只紅 r1（記憶體 ×2.93）；v0.139.0 只紅 r2（效應次數 14／14）。
*   全樹 **331／3053／0**；conformance **213／213**；Windows 0；身分紅線同 v0.140.0；shadow 只紅六個計時格。Q-126、Q-129、Q-134–Q-140 探針綠。
*   832 格、800 格、效應格子與 v0.140.0 逐格相同。清單鏈 N=1000 提交 17.9 秒、114 MB（v0.139.0 16.5、114；v0.140.0 7.7、732）；N=4000 80.2 秒、181 MB。
*   變異五個擋下四個；mD（`Ref` 不算）存活，本項無探針。
*   交付漏了必答 Q3 的 `oo eval`；驗收方補量（`acc/q141/acc/evalm.sh`）：三支相同。

**值得記住的**：
1.  **驗收量成本要量兩軸**：Q-140 驗收只量了秒數，記憶體的回歸跟著版本推出去。秒數變快而原因未查，先量記憶體——快常常是用空間換的。
2.  **「原因未查」的增量要當可疑**：v0.140.0 CHANGELOG 寫了清單鏈變快、原因未查；那個原因就是這張卡的缺陷。
3.  **全面套用一個條件前，先找誰依賴舊行為**：r1 的條件放到所有框，Q-134 r2 就紅；把它限在本卡碰的那一條路。

**記帳**：
*   Inbox `I-323` 結。`I-044`、`I-051` 記上本卡的量測。

## Q-142 — 寫在記錄裡的記錄是一個節點（2026-11-27，**第一輪受理**；不須裁）

**缺陷**：`I-021`（v0.125.0 起；Q-126、Q-140 都量到、都不併）。一次寫下 `q: { r: { a: g "x" } }`、`k: q.r.a`，提交做 2 次效應，違反 `SPEC_10` §2.3.1 Q-126 款第 2 條。同一族 2 或 3；讀者寫在第二次演化時一層也是 2；`random` 版存下 `#false`。

**偵察**（插樁 `acc/q142/dbg1.py`–`dbg10.py`；形 `shapes.sh`、`shapes2.sh`、`cand.sh`、`split.sh`、`union.sh`、`late.sh`）：演化把 `k` 存成 `a` 的配方本身，閉包 `[q 的框, r 的框]`（D129）。讀回時 `q` 的框有讀回的記錄認領（`own_its_frames`）；`r` 的框沒有——存下的 `q` 裡 `r` 還是配方，這個框只有指標身分（`frame_node` 不是節點）。提交走訪 `k` 時 `a` 在那個框做一次；走訪 `q` 時 `seal_defining_scope` 算出新的 `r`（另一個節點），再做一次。函式形的 thunk 濾掉沒有節點的框，連鍵都沒有；第二次演化時連 `q` 的框都是另一份。v0.141.0 盤點的建議寫「走訪時 `q.r` 以指標為身分、路徑造出節點身分」——方向反了：以指標為身分的是讀者閉包裡的那個框。

**設計**（`q142-ref`：`4e15f5a` → `41f5963` → `e329541` → `b6605d0`；`lib.rs` +247／−0）：`force_once` 開頭，`PROJECTING_ROOT` 開著、而且 thunk 閉包裡有沒有節點的框時，呼叫 `read_in_written_records`（不內聯）。根那一步：第一個框沒有節點，根上恰好一筆逐欄讀起來是它的記錄，換成那筆的框。巢狀那一步：第 i 個框沒有節點、第 i−1 個是節點 P，P 的欄位裡恰好一處寫成記錄字面值（欄位本身或清單、元組元素）、逐欄讀起來是它（名字去掉 `~@%` 前綴、式子去掉位置），經 `force_once` 讀那一欄（Q-126 記著，再讀同一筆），值裡恰好一筆讀起來是它的記錄，換成那筆自己的框。不只一處就不認。每個框的答案記在 `WRITTEN_IN`（弱參考），`forget_kept_records` 時清。四版：
*   r1 比記錄的印出（帶 `;; %effect`）、只認 `Named` 鍵、不去私有前綴、不看清單元素——逐一被形量出來，改成逐欄比、兩種鍵、去前綴、往式子裡數元素；第二次演化仍 2，加根那一步。
*   r2 每次讀都比文字：表格 1000 列提交 9.6 秒（v0.141.0 0.8），兩支表格探針紅 → r3 每個框只算一次。
*   r3 每次觀測都做：`oo eval` 呼叫造記錄的鏈 N=100 142 → 213 MB、參考鏈 2000 的演化寫入堆疊溢位 → r4 只在投影根時、先便宜地問、判斷移到不內聯的函式、快取持弱參考。

**校準與變異**：v0.141.0 r1 19／25、r2 5／7 錯，守衛格與 g1 綠；參考兩次 3／3。變異十二個擋下六個（mA–mC、mE、mI、mJ）。mF、mG、mK、mL、mKL 插樁量過碰不到（30 次讀那一欄，讀者都沒有詞法框、值裡恰好一筆；每次 `forget_kept_records` 時快取是空的），工單標「本項無探針」；mM（每次觀測都做）由盤點守。

**驗收**（交付 `61cd8ed`，`docs/` 以外的樹與 `b6605d0` 相同；受理 `06bf0f1`）：
*   探針 **3／3**，跑兩次；Q-126、Q-129、Q-134–Q-141 與每欄帶記錄、表格兩支探針綠。
*   全樹 **332／3056／0**；conformance **213／213**；Windows 0；身分紅線同 v0.141.0；shadow 只紅六個計時格。832 格、800 格、`eg.py` 與 v0.141.0 逐格相同。
*   r3 量出回歸的格與表格回到 v0.141.0；`cand141.py` 讀數只差 `I-021` 那一格（2 → 1）與 `I-320` 的截斷，`mcmp.py`、`tcmp.py` 0 行。
*   交付方 §8.3 指出 IO 鏈 N=2000 那一列每次不同：那一列印提交位址（帶時間），工單的比對剝掉了它卻沒寫。驗收方改量根位址：兩支各兩次，四次都是 v0.140.0 起的同一個值。

**值得記住的**：
1.  **參考也要過盤點**：r2、r3 在探針上都綠，回歸是全樹與整套盤點抓到的——每次讀都做的比對，在表格與 `oo eval` 上乘出來。參考的成本跟交付的成本是同一件事，先量完再寫工單。
2.  **比對剝掉什麼要寫在工單裡**：驗收方的比對剝掉提交位址，工單只寫了結論；交付方照字面比，多出一行。身分軸量根位址，盤點那一格下一版改印根位址。
3.  **偵察的建議要在開卡時重量**：盤點寫的成因方向反了；開卡前在最新建置插樁，才看到是讀者閉包裡的框沒有節點。
4.  **存活變異先插樁再判**：五個存活變異量過碰不到，才標「本項無探針」；保守的一側語義仍對（不認就是 v0.141.0 的行為）。

**記帳**：
*   Inbox `I-021` 結。`I-324` 新開（開卡時），記上本卡的量測。

## Q-143 — 讀兩筆相同記錄之一的讀者，讀的是那一筆（2026-11-28，**第一輪受理**；不須裁）

**缺陷**：`I-324`（Q-142 開卡時量到）。`q: { r1: { a: g "x" }, r2: { a: g "x" } }`、`k: q.r1.a`，提交做 3 次效應（應 2），違反 `SPEC_10` §2.3.1 Q-126 款第 2、3 條；`random` 版 `e: k = q.r1.a` 存下 `#false`。驗收時另量到一筆呼叫造的記錄加讀者也是 2（應 1）。

**偵察**（`acc/q143b/store.sh`、`rnd.sh`、`un.sh`、`pure.sh`、`rec.sh`）：存下的樣子不一致。頂層別名 `k: a` 存語法（D131）；`k: q.r1.a` 演化時求路徑走到記錄的欄位，回傳那一欄的惰性 thunk，D129 那一支沒觸發，`k` 就成了 `g "x"` 本身，提交存答案 `#true`。兩筆相同時 Q-142 不認領，`k` 自己做一次。上一節說要先問「存下的格式」——不用另定：照 D131 存語法，讀者自己說了它讀的是哪一欄。

**設計**（`q143-ref`：`6a8784d` 引擎 → `d8013a8` 探針與五支 g1 修訂 → `1160be8` 探針加 union 一形；`universe.rs` +28／−1）：`DEFER_LAZY` 開著（只有 `oo evolve`）、定義的式子不是記錄字面值、值是或含有效應不純的 thunk（`holds_an_effect_recipe`：`Combo` 六軸、`Union` 成員往下走）時，換成這個定義自己的 thunk（式子、`ctx.scopes`、`context_value`、`predict_effect`）。四版：
*   p1、p2 不限演化：`oo eval` 的 `{ ...{ w: IO }, q: 1 }.q` 多了 `#io` 標記，既有的 g5 紅 → 只看 `DEFER_LAZY`。
*   p3 排除試寫（`quiet`）與預設答案：修正全部落空——試寫的答案就是正式寫入的預設答案 → p4 只留 `DEFER_LAZY`。

**校準與變異**：v0.142.0 r1 14／21、r2 3／5、g1 3／14 錯，守衛格綠；參考三支都綠。全樹只紅五支 g1 的 13 格根位址（讀數、次數不變），在工單提交裡修訂。變異七個擋下五個（mA–mD、mF；mF 起初存活，補了「函式回傳 union」那一形）。mE（純的也算）量過六形等價，本項無探針；mG（拿掉 Q-142 的認領）存活 → `I-325`。

**驗收**（交付 `2b866de`，`crates` tree 與 `1160be8` 相同；受理 `1e16751`）：
*   探針 **3／3**，跑兩次；Q-126、`a_name_spread_in`（g5）、Q-138–Q-142（五支修訂過的 g1）與每欄帶記錄、表格、鏈、答案四支探針綠。
*   全樹 **333／3059／0**；conformance **213／213**；Windows 0；身分紅線同 v0.142.0；shadow 只紅六個計時格。832 格、800 格與 v0.142.0 逐格相同；`eg.py` 只差預期的一格根。
*   `cand142.py` 讀數只差 `I-324` 那幾格與 W1 兩格的根，`mcmp.py`、`tcmp.py` 0 行；記錄鏈 N=250 同一帶。
*   Q4：Q-142 的認領對呼叫造的記錄仍會進入，但 mG 在七個呼叫造記錄的形上與交付的次數、根都相同（`acc/q143b/acc/q4.out`）。
*   工單漏了「一筆呼叫造的記錄加讀者」（v0.142.0 2，交付 1）：驗收方在 r1 補一格，兩極重新校準（交付 3／3；v0.142.0 r1 15／22）。

**值得記住的**：
1.  **試寫的答案就是正式寫入的預設**：p3 以為排除試寫只是省事，結果整個修正落空。改演化的存法時，試寫與正式寫入是同一條路。
2.  **「要不要另定格式」先看既有裁定給了哪一種**：上一節以為要問甲／乙；D131 已經說了存語法，讀者的語法就是它讀哪一欄的記錄。
3.  **探針的對照組也要列舉產生式**：工單列了「兩筆呼叫造的」卻漏了「一筆呼叫造的」，而那一形在上一版也是錯的；Q4 量 mG 時才順手看到。

**記帳**：
*   Inbox `I-324` 結。`I-325` 仍開（碰得到、拿掉不變）。`I-177` 又一個實例（交付方全樹第一輪）。

## Q-144 — 記錄裡的箭頭讀的是記錄存下的（2026-11-29，**第一輪受理**；不須裁）

**缺陷**：`I-059` 剩下的一形（Q-126 R-2 驗收旁量，v0.125.0 起）。`q: { a: g "x", t: (y -> a) }` 從歷史每施用一次 `_.q.t` 重做 `a` 的效應，`random` 版 `[_.q.t 1 = _.q.a, _.q.t 1 = _.q.t 2]` 是 `[#false, #false]`；之後的交會 `h: { k: 5 }` 被拒（`#conflict at h`）。違反 D120（讀節點名字的箭頭存在節點的框裡，「與同一個節點裡讀名字的欄位（`r: k`）同」）與 D46 ②。

**偵察**（`acc/q144/store.sh`、`dump.sh`、`fam.sh`、`fam2.sh`、`odd.sh`、`spread.sh`）：提交投影記錄（`project_for_commit` 的 `Value::Combo` 那一支）把 D120 箭頭原樣存下，效應欄位存答案；箭頭閉包裡寫下時的框仍是配方。讀回時 `own_its_frames` 以 `reads_as` 比框與記錄，`same_written` 判不同，框不成為節點。兩層存成帶 `%closure` 快照的態射，頂層不走節點框，所以都對。列上原寫的「把答案放進讀回的框會 `#caid_mismatch`，要在寫入端解」——寫入端就是投影那一步。

**設計**（`q144-ref`：`4dd479f` 引擎 → `ac4f336` 探針；`lib.rs` +4、`value.rs` +61）：六軸投影完之後呼叫 `frames_take_answers(&mut new_c, &node)`：記錄裡有箭頭 thunk 才進去；每個箭頭的閉包，跳過交會框，對 `reads_as` 投影前記錄的框，把「框裡是 thunk、記錄存的不是 thunk、效應不純」的欄位換成記錄存的值；同一個框只算一次。

**校準與變異**：v0.143.0 r1 11／19、r2 4／5、g1 3／9 錯，對照格綠；參考三支都綠。變異六個擋下四個：mA（整個拿掉）、mB（純的也換，Q-126 r10 與 g1 純根紅）、mD（只換資料軸）、mE（只看資料軸上的箭頭）。mC（每個框都換）、mF（只換第一個框）存活，插樁量過探針、相關探針與全樹 0 次觸發，本項無探針。

**驗收**（交付 `76e8d4e`，`crates` tree `5d86aa3` 與 `ac4f336` 相同；受理 tools `dev` `9904e0e`）：
*   探針 **3／3**，跑兩次；D120 兩支、Q-126（r10）、`a_name_spread_in`（g5）、Q-139–Q-143 綠。
*   全樹 **334／3062／0**（交付方三輪）；conformance **213／213**；Windows 0；身分紅線同 v0.143.0；shadow 只紅六個計時格。832 格、800 格、`eg.py` 與 v0.143.0 逐格相同。
*   `cand143.py` 讀數只差 `I-320` 截斷，`mcmp.py` 0 行；`tcmp.py` 慢的一格（`recipes 2000`，純的記錄、修補一進去就返回）交替重量三輪是雜訊（`acc/q144/acc/rcp.out`）。
*   Q4：拿掉修補、在 `universe.rs:1998`（Q-092「印不回去」）插記，`h: { k: 5 }` 打到兩次、路徑 `h`、訊息 `cannot keep the meet …`，與交付方的答案相同（`acc/q144/acc/q4.out`）。

**值得記住的**：
1.  **「要在寫入端解」的寫入端，是把值存進根之前的最後一步**：列上記的「放進讀回的框會 `#caid_mismatch`」不是設計障礙，是位置不對；投影時框與記錄一起定形，讀回就認得。
2.  **拒收也是同一個缺陷的症狀**：「之後的交會被拒」看起來像另一張卡；成因是框印回去仍是配方，Q-092 的檢查照實拒了。修好讀回，拒收自己消失。
3.  **「同一個框只算一次」與「只換讀起來是這筆記錄的框」是窄的一側**：兩個變異量不到差別，條件留窄的，在已知留白裡寫明。

**記帳**：
*   Inbox `I-059` 結。旁量新開 `I-326`、`I-327`；`I-029` 補一筆。

## Q-145 — 展開裡寫一次的效應做一次（2026-11-30，**第一輪受理**；不須裁）

**缺陷**：`I-326`（Q-144 偵察旁量，2026-11-28；v0.142.0 起量過都是）。`q: { ...{ a: g "x" }, m: a }` 提交做 `a` 的效應兩次；讀者是兄弟、箭頭、清單、別名，來源是具名記錄、呼叫造的，展開巢狀、持有者巢狀，都多做一次；函式本體裡施用一次也加倍。違反 `SPEC_10` §2.3.1 Q-126 款第 2 條（一次觀測裡，一個寫下的欄位是一個值），第 1 條把展開列在效應藏得到的地方。

**是不是甲／乙**：同節另一款「展開進記錄的字面仍是它自己的節點」管名字在哪裡解析，不把一個寫下的欄位說成兩格——有展開與沒展開的同一筆記錄同根，`random` 版兩版都只讀到一個值。D111、D112、D109、D131 沒有另開例外。不須裁。

**偵察**（`acc/q145/fam.sh`、`fam2.sh` 共 48 形，`odd.sh`、`dump.sh`；插樁與堆疊 `trace.py`、`bt.py`、`tr3.py`）：`force_once` 的 `OBSERVED` 表以 `frame_node` 為鍵；查的時候看兩個框（找到名字的框、寫下的框），記的時候只記第一個。提交走訪持有者時先強制兄弟 `m`，答案記在持有者底下；再直接強制 `q.a` 時沒有找到名字的框，只看來源的框，查不到。不展開時兩個框是同一個節點。

**設計**（`q145-ref`：`189d3c4` p1 → `cfca21e` p4 → `645314b` 探針 → `86ee5a4` 註解位置；`lib.rs` +30／−11）：記在查它的每個框底下，同一個節點只記一次；屬於某一次施用的答案（`of`）只留第一個框；帶輸入的 thunk 只在 `field_carries_an_input`（寫下的框裡那一欄就是這個式子、自己也帶輸入）時記到寫下的框。p1 全記：開放項模板的框被每次施用共用，Q-126 r7、r12 紅；p2 排除 `of` 仍從帶輸入的 thunk 漏；p3 帶輸入的一律不記，呼叫造的來源、函式本體兩形又錯。

**校準與變異**：v0.144.0 r1 18／29、g1 5／7 錯（只差位元組），對照格與 r2 綠（r2 三格是 `random` 守衛）；參考三支都綠。變異七個擋下三個：mA（整個拿掉）、mC（不排除帶輸入的 thunk，Q-126 r7、r12 紅）、mD（帶輸入的一律不記）。mB、mE、mF 插樁量過探針、偵察形與全樹 0 次觸發，本項無探針；mG（同一個答案記兩次）等價。

**驗收**（交付 `2a9c51d`，`crates` tree `703d64a` 與 `86ee5a4` 相同；受理 tools `dev` `94c892c`）：
*   探針 **3／3**，跑兩次；Q-144、Q-126（r7、r12）、`a_name_spread_in`（g5）、Q-143、Q-142、D120 兩支綠。偵察 48 形讀數與參考相同。
*   全樹 **335／3065／0**（交付方三輪）；conformance **213／213**；Windows 0；身分紅線同 v0.144.0；shadow 只紅六個計時格。832 格、800 格、`eg.py` 與 v0.144.0 逐格相同。
*   `cand144.py` 讀數只差 `I-326` 三格（2 → 1，根不動）、`random` 根與 `I-320` 截斷，`mcmp.py` 0 行；`tcmp.py` 一格是 `I-018` 中止前的時間（交付 1.20、v0.144.0 0.75、參考 1.35 秒，原因未查）。

**值得記住的**：
1.  **查兩個框、記一個框，是同一張表兩端不對稱**：讀端早就知道「找到名字的地方」與「寫下的地方」可以不同；寫端只記一處，只有兩處真的分開（展開）時才露出來。
2.  **「每個框都記」碰上共用的框就是跨施用洩漏**：開放項的模板框不屬於任何一次施用。判準不是「帶不帶輸入」，是「寫下的框是不是這次施用自己造的」——p2、p3 各錯一半，p4 才是不變式。
3.  **根不動、次數動**：多做的那一次不改存下的答案，所以根線抓不到；只有位元組（效應次數）抓得到，探針 g1 才以位元組為準。

**記帳**：
*   Inbox `I-326` 結。`I-019` 補一筆（開卡時）。

## Q-146 — 之後寫進記錄的讀者收下（2026-11-30，**第一輪受理**；D134 甲）

**缺陷**：`I-019`。`q: { a: g "x" }` 提交後，任何讀宇宙的之後寫入都被拒（`#conflict at q`）：讀效應兄弟、純兄弟、根上的名字（`z`、`_.z`、`<<z>>`）、`_.q.a`；點號寫、記錄兩層、清單裡的記錄、展開帶進來、呼叫造的記錄、經別名、第三筆讀第二筆；同一個檔寫兩筆。違反 `SPEC_10` §2.3.1 Q-092 款（任何書寫先後、跨不跨提交，讀數與根相同）與 D118 甲、Q-105。

**是不是甲／乙**：讀數由已寫的款定死；存法有一處真的兩可——之後寫的 `m: a` 讀到的兄弟已是倉裡的答案，照 D131 主款的理由存配方（p5）就會與寫成一筆、同檔兩筆不同根（pin 之後讀 7 對 `#true`）。**D134（用戶裁甲）**：讀自己記錄裡兄弟欄位的格存答案，不論兄弟是配方還是倉裡已存的答案。

**偵察**（`acc/q146/fam.sh`、`fam2.sh`、`ctl.sh`、`far.sh`、`pin.sh`、`moved.sh`、`again.sh`；插樁 `site*.py`、`st.py`）：拒在 `universe.rs:2000`（Q-092 R-2，與 Q-144 同處），訊息出自 `unify.rs` 的 `cannot_keep`：倉裡的 `q` 存著 `#true ;; %effect: #io`，標記是註解層，讀回來雜湊不同，`answer_syntax` 判「印不回去」。Q-092 款只列帶呼叫框的兩種拒收情形，這不是。讀者那一側讀到效應答案時，`same_reading` 比框也把標記一起比。

**設計**（`q146-ref`：`91a8314` p1 → `08a676b` p2 → `ed719e5` p5 → `6c25ffd` p6 → `a6780b5` p7 → `229e6eb`、`868f37d` 探針；`unify.rs` +43／−5、`lib.rs` +17／−1、`value.rs` +14）：
*   `meet_coordinate_`：答案寫不回語法時，若是記錄且 `!made_in_a_call`，留著（`held`），與讀宇宙的記錄側（或還以字面存著的清單、記錄，先建成值）照記錄交會；不是記錄的一側照舊拒。
*   `same_reading` 的框用 `to_nlang_unmarked`（印時略去 `%effect` 層）。
*   `project_for_commit_at`：交會後的節點（`merged_from` 非空）裡，純標記、非箭頭、讀自己節點的 thunk，讀到帶效應標記的答案就存答案（D134）。
*   p1 把印不回去的答案當值留在 `pending_meet`：提交把整個交會強制成答案，`m: z` 凍在 5（`moved.sh`）。p3 照語法去重無效。p4／p5 改成記錄交會，讀兄弟存配方，分組不同就不同根——D134 裁的那一處。p6 照裁定存答案，p7 補清單字面。

**校準與變異**：v0.145.0 r1 18／25、r2 2／2、g1 16／24 錯，r3（帶呼叫框的五形仍拒）與對照格綠；參考 4／4 兩次。八個變異全部擋下：mA（一律拒）、mC（框連標記比）、mD（拿掉 D134 段）、mE（不看讀數的效應標記）、mG（不建清單字面）由本探針擋；mH（不排除箭頭）由 Q-144 探針擋；mB（帶呼叫框的也收）原本存活，插樁後補 r3（v0.93.0 的倉）擋下；mF（不限交會後的節點）由全樹既有一格擋下。

**驗收**（交付 `5cf1d23`，`crates` tree `ea06c54` 與 `868f37d` 相同；受理 tools `dev` `e797a36`）：
*   探針 **4／4**，跑兩次；Q-092、視界旁寫入、D120 兩支、Q-144、Q-145、Q-126、展開探針綠；偵察對 p7 只差 `random` 的根。
*   全樹 **336／3069／0**（參考閘門與交付方三輪）；conformance **213／213**；Windows 0；身分紅線同 v0.145.0；shadow 只紅六個計時格。832 格、800 格、`eg.py` 與 v0.145.0 逐格相同；`cand145.py` `mcmp.py`、`tcmp.py` 0 行。
*   探針外另量（`acc/q146/acc/x1.sh`–`x4.sh`）：混合讀者 `m: [a, z]`、只差標記的同值、經比較或經呼叫的讀者，分組不同仍同根。之後在既有記錄加一個效應欄位：v0.145.0 無聲 ⊥，交付讀到答案、同根，效應 2 次（補進 `I-328`）；無聲 ⊥ 是 p2 拿掉的（原型逐一量）。之後寫入帶一個效應、又讀宇宙：兩版都拒，純的記錄也拒（新開 `I-332`）。

**值得記住的**：
1.  **註解層進了雜湊比較，就是「印不回去」**：標記是答案的一部分（存著、讀得到），卻不是語法的一部分；拿印出的字串判「同不同」時兩者混在一起。拒收、讀者那一側、以及 v0.145.0 加效應欄位的無聲 ⊥，是同一種混淆的三處。
2.  **讀數定死了，存法仍可能兩可**：三種分組讀數都對，根卻可以不同（p5）——「同一組寫入一個根」要量根，不只量讀數；這一處是裁定（D134），不是修補。
3.  **交付與參考同形時，在探針外按不變式列舉另量**：加效應欄位的讀數變化與 `I-332` 都不在探針裡，是驗收時按「分組不同、同根同讀數」挑格子才看到的。

**記帳**：
*   Inbox `I-019` 結。開卡新開 `I-328`–`I-331`；驗收新開 `I-332`、補 `I-328`。

## Q-147 — 交會到的效應做一次；宇宙的簿記不做效應（2026-12-01，**R-1 受理**；D135 甲）

**缺陷**：`I-328`、`I-332`。兩筆寫入在帶效應欄位的座標上交會時，演化的相撞檢查（`evolve_field` 的 `read_here`）把兩側強制成完整答案，效應照做；提交是另一個行程，又做一次。帶效應又讀宇宙的之後寫入先做效應、再在 Q-092 R-2 的出口被拒。違反 `SPEC_10` §2.3.1 Q-126 款第 1 條（簿記不觀測）與 Q-120 補款（判撞不撞是簿記）；D129 乙已裁工作集惰性。

**被蓋住的**：檢查做過效應，次數才看起來對。只把檢查改成簿記（p1），工作集的交會就吃掉效應配方：`unify_internal` 在簿記裡把效應 thunk 強制成 `_`，`_ & #true` 是 `#true`——`k: g "x"`、`k: #true` 同檔效應永遠不做、`k: 5` 無聲蓋過。

**甲／乙**：D110 款要演化以兩邊的答案判相撞，效應欄位的答案演化時沒有。**D135（用戶裁甲）**：只有效應才知道的相撞演化照收，提交觀測一次、撞到 ⊥ 照 §8 回報座標；不靠效應讀得出的照舊在演化拒。

**設計**（`q147-ref`：`d823b58` p1–p4 → `5a82417` 探針 → `0c3e108` p5–p6 → `dba3877` 清單守衛 → `d76c926` p7–p10 → `1033db0` 探針 r5；`unify.rs`、`universe.rs`）：
*   `read_here` 包進 `crate::bookkeeping`。
*   `meet_coordinate_`：帶還沒觀測的效應配方的一側建得成記錄（記錄值、沒有框的記錄字面；清單字面只在純的時候建）就照記錄交會（Q-105、與 Q-146 的 `held` 同路）；建不成的效應 thunk 回 `pending_meet`。
*   宇宙合併（`UNMETERED_MERGE`）：標籤是效應的 thunk 回 `pending_meet`；其他 thunk 在簿記裡 `force_collapsed`，`EFFECTS_SKIPPED` 有變就回 `pending_meet`（記錄，不預測）。
*   交會裡的判斷都包進簿記：`reads_world_or_horizon_full`（帶效應配方的一側回原值）、`reads_world`、`syntax_of`、`made_in_a_call`、`answer_syntax`、合取項試算、D118 在交會後節點上的欄位檢查（效應讀成 `Top`，造不出 ⊥）。

**第一輪不受理（起因在驗收方）**：交付 `47294a8` 與第一版參考 `dba3877` 逐位元組相同、探針全綠；驗收方照不變式在探針外列舉效應欄位的寫法，量到就地呼叫內建、就地施用的 lambda、自己記錄裡的方法、清單或記錄裡的內建同檔交會時演化仍做效應（就地呼叫內建遇上它的答案，v0.146.0 1 次、交付 2 次），撞值時演化做效應後拒。插樁：`meet_coordinate_` 判讀不讀宇宙的 `force_each_cell`、D118 的欄位檢查不在簿記裡；合併只看靜態標籤，就地施用的 lambda 預測成純的。探針只用了閉包一種寫法。R-1 射程：宇宙交會裡每一個判斷都不做效應（整類）；配方做不做效應靠記錄。探針加 r5（11 格）。另：開卡時工單寫「`cand146` `tcmp` 0 行」錯了（驗收方那一輪 2 行），交替重量同一帶。

**校準與變異**：v0.146.0 六支全紅（r1 11／17、r2 2／6、r3 3／3、r4 6／7、g1 8／20、r5 11／11），對照格綠；第一次交付 r5 錯 10／11。第一版變異 mA、mE、mF、mH 擋下、mG 存活（插樁：41 次中 40 次 p4 接得住）；R-1 變異 mI、mK、mM 擋下，mJ、mL、mN、mO、mP 存活——收窄插樁後全樹與偵察各形 0 次，本項無探針。

**驗收**（R-1 交付 `aaed698`，`crates` 樹 `8762e18` 與 `1033db0` 相同；受理 tools `dev` `af9e7a1`）：
*   探針 **6／6**，跑兩次；Q-146、Q-145、Q-144、Q-126、Q-092、視界旁的寫入、D120 兩支、展開探針綠；偵察與驗收各形（`fam`、`i332`、`rcp2`、`x5`–`x14`）對參考 0 行不同。
*   全樹 **337／3075／0**；conformance **213／213**；Windows 0；身分紅線同 v0.146.0；shadow 只紅六個計時格。832 格、800 格、`eg.py` 與 v0.146.0 逐格相同；`cand146.py` `mcmp.py`、`tcmp.py` 0 行。
*   交付方全樹紅過一次的 Q-129 r3（8.5 倍，過線 0.7 秒）：交替三輪全綠；那一形單獨量交付 4.7–5.5 倍、v0.146.0 5.2–5.9 倍——是全樹並行的負載。

**值得記住的**：
1.  **修一個判斷點不是修一類**：註解寫著「判斷是簿記」的地方有七八處，工單只包了出事的那一處；其餘幾處要換一種寫法的效應才走得到。整類的不變式要逐處陳述（R1-Q1）。
2.  **靜態的效應標籤是預測**：就地施用的 lambda 預測成純的。合併時改看簿記裡有沒有效應被跳過——記錄，不預測；預測失準時保守那側（存待決交會）語義也對。
3.  **裁定說「效應欄位」時，枚舉文法裡能產生它的每一種寫法**：探針只寫閉包，參考與交付一起漏；第一輪是驗收方在探針外按寫法列舉才量到。

**記帳**：
*   Inbox `I-328`、`I-332` 結。開卡新開 `I-333`、`I-334`；`I-069` 重量相同、仍開。

## Q-148 — 兩筆寫法相同的施用是兩次，不論怎麼分組（2026-12-02，**受理**；沒有新裁定）

**缺陷**：`I-333`。兩筆寫法相同的效應記錄在一次觀測裡被當成同一個值：同檔兩次、一句 `&`、呼叫造的、清單裡、兩層、點號、分次演化、`oo eval`，v0.147.0 都是 1 次。違反 `SPEC_10` §2.3.1 Q-126 款第 3 條（兩次施用是兩次，D109）與 Q-092、Q-105 款（任何分組同讀數同根）；D51：兩次演化是兩個注入。另有 D135 的缺口：之後寫的內建效應遇上已存的答案，`meet_clash` 的交會、它的 settle、`save_staged` 判位置都不是簿記，演化做了效應再拒（Q-147 只修了經閉包的那條）。

**用戶裁範圍**：整類一張卡（標記漏報的寫法在內）。**代價**（開卡時明說）：提交前把同一個帶效應的檔重跑一次 `oo evolve`，提交時就做兩次。

**設計**（`q148-ref`：`f957867` 原型 p1–p27 → `0be0b7a` 精簡；`unify.rs` +149／−9、`universe.rs` +7／−4、`lib.rs` +7、`injections.rs` +4／−1）：
*   `two_writes`：一對施用寫在兩個已知、不同的位置，而且會做效應——先看 `holds_an_effect_recipe`；標記沒說，就在簿記下強制一次，`EFFECTS_SKIPPED` 增加就是。`unify_internal` 強制前、強制後兩個「位址相同就回傳一邊」的早退，遇上這樣的一對不回傳；同框的兩個配方做成 `e1 & e2`，否則是待決交會。
*   D118 `same_field_of_`：會做效應的配對要同一個位置；純的配對照舊只看文字與框（讀回來的位置不可靠）。
*   成員：演化落地時（`LANDING`）不靠語法吸收；折疊時（`FOLDING`）同一個施用出現在兩份成員裡，是後寫的成員帶過來的；`holds_field_` 認得 `e1 & e2` 的部分。
*   D135 之後寫：`meet_clash` 設 `JUDGING_WRITE`，交會走宇宙合併；settle 與 `injection_positions_equal` 在簿記下做。

**走過的路**：只看標記漏掉箭頭就地施用、自己記錄的方法、`oo eval`；`same_field_of` 一律要求同一個位置弄壞純的 D118 形（10 個測試）；兩個方向都吸收，三次演化做 4 次；`FREE_MEET` 太廣，弄壞 `a_name_that_was_two_values` r11；每個展開都預測來源的效應，弄壞 Q-145 探針三格（撤回，列為缺口）；折疊時依位置判，一筆演化後再演化讀者做 2 次（探針 r2 抓到，改 `FOLDING`）。

**校準與變異**：v0.147.0：r1 錯 15／27、r1 random 2／2、r2 8／10、r3 4／5、r4 5／7；對照格、一筆寫入格、g1、r3 拒絕組兩極都綠。精簡後 13 個變異擋下 11 個；mL（settle 提前返回）、mO（座標這一層另做兩筆）存活，建出來在全部格子上與參考逐格相同，本項無探針。第一輪另有七個存活，都是沒有作用的程式碼，精簡時拿掉。

**驗收**（交付 `02d4b23`：四個引擎檔與 `0be0b7a` 逐位元組相同，探針沒動；受理 tools `dev` `f2db155`）：
*   探針 **7／7**，跑兩次；全樹 **341 個目標、3082 通過、0 失敗**；conformance **213／213**；Windows 0；身分紅線、IO 根同 v0.147.0；`cand147` `mcmp`、`tcmp` 0 行；偵察各形對參考 0 行不同。
*   工單的「346 個目標」是驗收方計數的錯（`^test result` 連測試名稱 `result_*` 一起算），交付方指出。
*   交付方全樹第二輪紅一格（`r8_a_table_is_a_function_too`）：`random` 對 1000 取餘，那格要兩次抽取不同，約千分之一假紅；新開 `I-336`。

**值得記住的**：
1.  **「位址相同」不等於「同一筆」**：hash-consing 讓兩筆寫法相同的施用共用一個位址，早退就把兩筆合成一筆。要分的是「寫在兩處」，位址分不出來；讀回來的位置也不可靠（相對於各自的原文），所以只對會做效應的配對要求位置。
2.  **工作集的成員帶著前面的寫入**：「已經含著」在落地時與折疊時意思相反——落地時新寫入不該被吸掉，折疊時後寫的成員帶過來的不是第二筆。同一個判斷用在兩處，要兩個旗子。
3.  **自己的計數腳本也是儀器**：`^test result` 會比對到測試名稱；交付方對著日誌重數才看出來。

**記帳**：
*   Inbox `I-333` 結。開卡新開 `I-335`；驗收新開 `I-336`。`I-334`、`I-069` 重量相同、仍開。

## Q-149 — 再寫一次歷史已存的值，就是那個值（2026-12-02，**受理**；沒有新裁定）

**缺陷**：`I-335`、`I-014`。帶效應的值提交之後再寫一次，v0.148.0 是新提交、HEAD 與根都動；函式之後施用一次做兩次（分支的兩個本體各套一次）。記錄裡的方法、表、讀兄弟的閉包、清單裡的函式、讀環境的函式都一樣；純函式是 `already in HEAD`。違反 D110（兩個寫法相同的函式是同一個函式）、`SPEC_10` §2.3.1 Q-126 款第 2 條（一筆寫下的欄位一次觀測做一次）、Q-092、Q-105 款（任何分組同根）。

**成因**（量，插樁 `acc/q149/dbg1.py`、`dbg2.py`）：存檔時 `for_cas_storage` 把不純的 combo 的效應寫成 `%effect` 欄位（O61）；`get_root` 解碼後欄位留在值上。新寫的同一個值只在 `EffectTag` 上帶效應。`content_hash` 兩邊不同，`unify_internal` 不早退，走進合併；`join_rule_cocoons` 以本體當時的 `content_digest` 為鍵，兩個本體都留下。純函式沒有這個欄位，所以本來就認得出。

**用戶裁範圍**：同一個檔裡記錄中的函式寫兩次、閉包框數不同的那件分開，新開 `I-338`。

**設計**（`q149-ref`：`855dcf2` 原型 p1、p4、p5 → `5b5814a` 精簡；`unify.rs` +24、`dispatch.rs` +9／−9）：
*   `one_stored_value`：`unify_internal` 強制之後、`two_applications` 之後，兩邊位址不同、都是 combo、頂層 `%effect` 欄位恰好一邊有、而且不都是純的，才比兩邊 `for_cas_storage` 的 `content_digest`；相同就是同一個值，回傳帶欄位（存著）的那一邊，讀數因此照舊。
*   `body_key`：`join_rule_cocoons` 與 `canonical_bodies` 的本體鍵用存下的身分。

**走過的路**：只改本體的鍵（p1），次數對了但 HEAD 仍動；解碼時拿掉欄位（p2），位址驗證 `#caid_mismatch`；位址驗證之後拿掉欄位（p3），顯式寫的 `{ %effect: #io, v: 1 }` 不再被認出、再寫一筆連標記都丟——存檔分不出欄位是寫下的還是傳染的；只在強制之前判（p4），記錄的欄位在強制前是配方，記錄裡的方法仍是新提交。

**校準與變異**：v0.148.0：r1 錯 10／15、r2 5／9、r3 2／3、g1 9／25；標「as v0.148.0」的對照格兩極都綠。精簡後 8 個變異擋下 5 個；mI（只把 join 的鍵改回）、mF、mG（兩個成本前置條件）存活，本項無探針。第一輪存活的 mB（強制之前那一處）多餘，精簡時拿掉。

**驗收**（交付 `fe145d4`：兩個引擎檔與 `5b5814a` 逐位元組相同，探針沒動；受理 tools `dev` `68e11b4`）：
*   探針 **4／4**，跑兩次；全樹 **342 個目標、3086 通過、0 失敗**；conformance **213／213**；Windows 0；身分紅線、IO 根同 v0.148.0；`cand148` `mcmp`、`tcmp` 0 行；偵察各形對參考 0 行不同。
*   交付方 `tcmp` 有一行（`table 4000` 演化 1.88 秒）：驗收方那一輪 1.33 秒、v0.148.0 1.35 秒，單次雜訊。

**值得記住的**：
1.  **存檔的拼法與執行期的表示要在交會認成同一個**：O61 讓「效應」在歷史裡是欄位、在執行期是標記；兩個表示都對，錯在交會只比位址。拿掉欄位的修法都會弄壞顯式寫的 `%effect`——存檔分不出欄位的來歷，所以判斷要在「一邊有、一邊沒有」時才做，並回傳存著的那一邊。
2.  **記錄的欄位在強制前是配方**：歷史存的是答案，判「同一個值」要在強制之後。

**記帳**：
*   Inbox `I-335`、`I-014` 結。開卡新開 `I-338`。

## Q-150 — 沒有值需要的認領，拿掉（2026-12-02，**受理**；不須裁）

**起因**：`I-325`（Q-143 變異 mG：拿掉 Q-142 的認領，沒有一支探針紅）。用戶先要量（「換換口味」），量完說開一張小卡拿掉。

**量**（`acc/q325`，`q140-ref` detach 在 v0.149.0）：
*   插樁在每次進入 `read_in_written_records` 時比較前後值的 `content_hash`：全樹 82971 次、`cand149` 38882 次，全是 `same`、`changed` 0。第一輪插樁分兩次寫入，並行時行被交錯（3334 行對不上），改成一次寫完整行重跑；第一輪的記錄檔被自己腳本的 `rm -f` 刪掉。
*   只拿掉呼叫：`cand149` 讀數、`mcmp`、`tcmp`、conformance、紅線、IO 根同 v0.149.0；全樹紅一支並發競態探針 r3，兩邊各重跑 30 次都綠，另開 `I-339`。

**設計**（`q150-ref` `ee8f9d4`，v0.149.0 之上；`lib.rs` −247）：拿掉呼叫、`read_in_written_records`、快取 `WRITTEN_IN`（含 `forget_kept_records` 清它的那一行）、`WrittenIn`、`written_in`、`found_written_in`、`closes_over_a_frame_with_no_node`、`holds_node`、`written_fields`、`frame_fields`、`literals_reading_as`、`field_written_as`、`records_reading_as`、`own_frame`。拿掉的行與 Q-142 `61cd8ed` 加的行，作為多重集合相同。`PROJECTING_ROOT` 留著。

**沒有探針**：行為不變。受理＝全樹、conformance、紅線、IO 根、`cand149`、四十份掃描與 v0.149.0 逐行相同，編譯警告同一組。

**驗收**（交付 `0d351cd`：`lib.rs` 與 `ee8f9d4` 逐位元組相同；受理 tools `dev` `9408816`）：全樹 **342／3086／0**；警告 21 條同 v0.149.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand149` `mcmp`、`tcmp` 0 行、讀數同；四十份掃描只差 `q117` 的亂數根。交付方第一輪全樹紅一支同儕測試 r13（`#peer_closed`），驗收方重跑 30 次都綠，另開 `I-340`。

**值得記住的**：
1.  **「碰得到」不等於「承重」**：Q-143 驗收量到認領仍會進入，就沒拿掉。這次多量一件事——進去之後值有沒有變——才分得出來。
2.  **並行寫插樁記錄要一次寫完整行**：`writeln!` 對未緩衝的檔可能分兩次 `write`，並行的行程會把行交錯，把 `changed` 藏進壞行裡。

**記帳**：
*   Inbox `I-325` 結。新開 `I-339`（量測時）、`I-340`（驗收時）。

## Q-151 — 展開寫兩次，就是寫兩次（2026-12-03，**受理**；沒有新裁定）

**起因**：`I-337`（Q-148 參考未達，v0.148.0 盤點開列）；v0.150.0 盤點建議，用戶「開」。

**偵察**（`acc/q151` `s1.sh`–`s3.sh`，v0.150.0 標籤建置）：展開寫兩次或三次，任何分組都只做 1 次；一句 `&`、一個記錄裡兩個展開、內建就地呼叫的展開、沒有展開的記錄是 2；提交後再寫 `Nothing to commit`。

**成因**（插樁 `dbg1*.py`、`dbg4.py`）：
1.  `two_writes`（Q-148）在交會自己的脈絡裡強制沒有閉包的頂層配方；演化時那個脈絡的根是空的（每一次 `root_keys=0`），`g` 讀 `_`，簿記沒有記到跳過的效應。
2.  判成兩筆之後，`meet_coordinate_` 只在標記說有效應時走 Q-147（建成記錄、逐欄交會）；展開的標記是純的（預測不看穿展開），兩筆按印出來的形去重。
3.  提交後再寫：`proposals_at`（D84 i）與提交的交會同樣讀不到 `g`，答案被 HEAD 存的吸收。

**不能改標記**：Q-148 的 p26c（預測看穿展開）在 v0.150.0 重建量過：函式本體的展開變 0 次、一個記錄裡兩個展開變 1 次、讀數的根變了。

**設計**（`q151-ref` `7f1de48`，v0.150.0 之上；+79／−17）：`WriteSeat`（根與工作集兩個 `Arc`）只在判斷整筆寫入的交會期間持有——演化的慢路徑落地、`proposals_at`、提交的交會、`injections::fold`；`write_context()` 從座位造脈絡；`two_writes` 在其中強制；`meet_coordinate_` 標記說、或在寫入裡建成的記錄有效應配方、或位址相同而探測記錄到效應，就走 Q-147，建的時候展開落地。

**成本的坑**：原型 p1 在整個欄位寫入期間持有脈絡的複本，工作集的 `Arc` 多一個擁有者，Q-117 快路徑每次 `Arc::make_mut` 都整份複製工作集：N²，三支成本探針慢 10–16 倍。二分（`p1split.py`）量到是「持有」不是「使用」。

**校準**：v0.150.0 r1 錯 19／25、r2 1／12；r3、g1 兩極都綠（g1 守根）。**變異**：第一輪 12 個擋下 8 個；mI（成員折疊）存活是因為折疊順序由成員 id 決定、不固定，探針只跑一次——改成三次演化跑四次；mH、mJ、mL 在三組格子上與參考逐格相同，精簡時拿掉。精簡後 9／9。

**驗收**（交付 `3cc2236`：引擎與 `7f1de48` 逐位元組相同；受理 tools `dev` `03bc4d6`）：探針 5 次 5／5；全樹 **343／3090／0**；警告 21 條同 v0.150.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand150` `mcmp`、`tcmp` 0 行，讀數只差 `I-337` 那格；格子 `s1`–`s3` 與參考相同，Q-117 shadow 同；四十份掃描只差 `q117` 的亂數根。交付方第二輪全樹紅一支 `advert_persistence` r5，是既有的 `I-215`／`I-252`。

**值得記住的**：
1.  **持有一份複本就是一個擁有者**：`Arc::make_mut` 的就地快路徑，只要別處多拿一份 `Arc`，就默默變成整份複製。判斷所需的宇宙只在交會期間持有。
2.  **順序不固定的路，探針要跑多次**：只跑一次的探針讓「少一處折疊」的變異大約一半時間存活。
3.  **偵察順手量到的另一件事另開列**（寫四次以上只做三次，`I-341`）：同 Q-149 分出 `I-338` 的先例。

**記帳**：
*   Inbox `I-337` 結。新開 `I-341`（開卡時）。

## Q-152 — 一筆記錄寫四次，就做四次（2026-12-03，**受理**；沒有新裁定）

**起因**：`I-341`（Q-151 偵察旁量，開卡時新開）；v0.151.0 盤點建議，用戶「開」。

**偵察**（`acc/q152` `s1.sh`–`s8.sh`，v0.151.0 標籤建置，v0.150.0 同）：沒有展開的記錄同一個檔或分次演化寫 n ≥ 4 次做 3 次，各種寫法同；呼叫造的、清單裡的記錄寫三、四次做 2 次；提交後一個檔再寫三筆 `#conflict at q`；提交過 `x` 再寫 `yy`、`zzz` 被拒；交錯的 `x, yy, x` 等少做重複的那筆。一句 `&` 寫四個是 4。交錯的寫入與本卡同一條不變式、同一個函式，併進本卡。

**成因**（插樁 `dbg1.py`–`dbg5.py`）：
1.  Q-148 的 `two_applications` 把寫在兩處、寫法相同的兩筆施用存成一個式子 `e1 & e2`；第三筆位址不同，留成待決交會 `~l & ~r`（參數不同的第二筆也是：每筆記錄有自己的框）。
2.  落地第四筆時，`merge_axis` 的 `holds_field_` 按 `content_hash` 比對待決交會的一邊，第四筆被當成已經握著的吸收。呼叫造的、清單裡的在第三筆就被吸收。
3.  留下來的兩邊存起來相同（注入不存位置），對觀測（`force_once` 的 Q-126 記憶，按節點與語法）是一個欄位，做一次：2 ＋ 1 ＝ 3。交錯的重複同理。
4.  提交後再寫三筆：`refresh_thunk_effects` 用 `predict_effect("~l & ~r")` 重蓋待決交會的標記，是純的；`bottoms_as_read` 照純的強制，與 HEAD 存的答案交會成遲到的 ⊥。

**設計**（`q152-ref` `85089c7`，v0.151.0 之上；+44／−2）：標記取預測與兩邊的聯集；落地時（`LANDING`）新寫進來、沒有脈絡、不是純的施用不被吸收；`unify_internal` 宇宙自己的合併在留待決交會之前呼叫 `more_applications`：兩筆 `Thunk{context: None}` 框是同一個（`ptr_eq`、`content_hash` 相同、或兩邊 `node_id != 0`，D118）時合成 `Meet(e1, e2)`，閉包取左邊、標記取聯集。呼叫的輸入框不合。

**走過的路**：p1（只修標記與落地：呼叫造的、清單、提交後對了；沒有展開的仍 3）；p2（只合寫法相同的）；p3（框必須相同：`x, yy, x` 仍 3，兩筆記錄的框只差在被交會的那個欄位）；p4、p5（座標的交會也合、D118 那條路不去重：格子不變）；變異 mF（框完全不看）修好所有交錯形，但同一個名字展開四次做 3 次——呼叫的輸入框必須分開；p7 放寬到寫入的節點；p8 精簡。

**校準**：v0.151.0 r1 錯 42／53、r2 1／9；r3、g1 兩極都綠（g1 守根）。**變異**：p8 上 5／5 擋下（標記、落地、合併、框完全不看、寫入的節點不算同一個框）；較早原型上存活而與參考逐格相同的 7 個，精簡時拿掉。

**驗收**（交付 `ed9029f`：引擎與 `85089c7` 逐位元組相同；受理 tools `dev` `8f525b6`）：探針 5 次 5／5；全樹 **344／3094／0**；警告 21 條同 v0.151.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand151` `mcmp`、`tcmp` 0 行，讀數只差 `I-341` 五格；格子 `s1`–`s8` 與參考相同，Q-117 shadow 同；四十份掃描只差 `q117` 的亂數根。交付方 `tcmp` 一行（`list 40000` 演化 1.34s → 1.91s）驗收方沒有重現（1.36s、1.34s、1.33s），原因未查。

**值得記住的**：
1.  **「已經握著」按位址判，就會把又一筆相同的寫入當成同一筆**：寫入的身分是寫的地方，不是內容；存起來相同的兩邊，對觀測也是一個欄位，所以要在合併時就把它們收成一個式子，讓觀測各做一次。
2.  **框的同一性分兩種**：寫入的節點（D118，交會後在交會後的節點讀名字）算同一個框；呼叫的輸入不算——放寬過頭，同一個名字展開四次會變三次。
3.  **重蓋標記不能只信預測**：預測讀不到 `~l & ~r` 的兩邊，保守側（純）在這裡是錯的那側（Rice：能記錄就不預測）。

**記帳**：
*   Inbox `I-341` 結。新開 `I-342`、`I-343`（開卡時）。

## Q-153 — 展開一個記錄，就是把那個記錄寫在那裡（2026-12-04，**受理**；沒有新裁定）

**起因**：`I-343`（Q-152 偵察旁量，開卡時新開）；v0.152.0 盤點建議，用戶「開」。

**偵察**（`acc/q153` `s1.sh`–`s5.sh`，v0.150.0、v0.151.0、v0.152.0 三個標籤建置）：展開呼叫造的記錄，`x, yy` 兩筆提交 0、讀 `_`；寫三、四次停在兩次；提交後再寫 `Nothing to commit`。展開名字裡的記錄，`r` 的效應又做（兩次、四次、與兄弟／另一個名字／呼叫展開交會、路徑、字面記錄、根上 `...r`）。`{ ...(f r) }` 與別的寫入交會，演化時做了效應。**多數形 v0.150.0 對**，Q-151 起壞，Q-152 又壞一形；`I-343` 列原寫「v0.150.0 同」是錯的（只在 v0.151.0 上量過），開卡時更正。同一條不變式「`q: { ...e }` 就是 `q: e`」，射程放寬到名字的展開與演化。

**成因**（插樁 `dbg1.py`–`dbg14.py`）：
1.  展開的配方存進工作集時標記是純的；同一座標兩筆走 Q-151 的 `meet_coordinate_`，在寫入的宇宙裡建成記錄，欄位是帶著呼叫輸入的施用（`context: Some`）；`unify_internal` 宇宙自己的合併只把 `context: None` 的效應施用留成待決交會，這兩筆被當簿記強制，答 `_`，欄位丟掉。
2.  建 `{ ...r }` 時把 `r` 自己的施用抄進持有者；存進注入、讀回來，框不是 `r` 的寫入節點，Q-126 的觀測記憶認不出，再做。
3.  寫法相同的第三筆落地時被「已經握著同一欄」吸收（Q-152 的落地保護只認 `context: None`）。
4.  Q-151 的兩處建記錄不是簿記：建 `{ ...(f r) }` 時呼叫 `f`、強制參數的欄位（`I-052`），效應在演化時做了。

**設計**（`q153-ref` `73706a6`，v0.152.0 之上；+54／−8）：合併與落地保護不看 `context`；兩處建記錄包在 `crate::bookkeeping`；`expand_combo_pending_inner` 在來源寫成裸路徑時呼叫 `readers_of_a_name`，帶效應、鍵不是 `%` `/` `@` `~` 開頭的資料欄位換成 `Thunk{expr: Path(p + k), context: None}`（D112 的讀法），記錄裡、根上都一樣。

**走過的路**：p1（delta 也在寫入的宇宙裡交會：一格不變）；p2（只放寬合併：名字展開更多做 4 → 6）；p3（加讀法：名字展開回到 v0.150.0）；p4（同輸入合成一個式子：不必要，拿掉）；p5（落地保護）；p6（簿記：演化不再做）；p7 精簡；變異 mRw（讀法不限寫入的宇宙）存活而且讓根上 `...r` 變對 → p8 拿掉限制。

**校準**：v0.152.0 r1 錯 19／28、r2 12／17、r3 4／5、g1 1／11；標「as v0.152.0」的格兩極都綠。**變異**：參考上 7／7 擋下（合併、讀法、讀法只在寫入的宇宙、讀法只給一段的名字、落地、兩處簿記各一）。

**驗收**（交付 `8dfecab`：引擎與 `73706a6` 逐位元組相同；受理 tools `dev` `b262cee`）：探針 5 次 5／5；全樹 **345／3098／0**；警告 21 條同 v0.152.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand152` `mcmp` 0 行、`tcmp` 1 行（`horizon readers` 基線雜訊，參考的驗收關同一行），讀數只差 `I-343` 三格；格子 `s1`–`s5` 與參考相同，Q-117 shadow 同；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **開卡前在前兩、三版上量**：`I-343` 被當成老毛病，其實是前兩張卡弄壞的；兩張卡的探針與盤點都沒有這些形。只在上一版量，回歸就看不見。
2.  **展開一個名字是讀，不是抄**：把 `r` 的施用抄進持有者，存起來就失去了節點的身分，觀測只能再做；攤進來的是讀法 `r.a`，身分留在 `r`。
3.  **「只認 `context: None`」是同一個漏洞出現兩次**（合併、落地）：Q-147、Q-152 都只想到不帶輸入的施用；呼叫造的欄位帶輸入，就從兩處都漏掉。

**記帳**：
*   Inbox `I-343` 結。新開 `I-344`、`I-345`（開卡時）。

## Q-154 — 一筆欄位再讀一次，就是那一次（2026-12-04，**受理**；沒有新裁定）

**起因**：`I-344`（Q-153 偵察旁量）；v0.153.0 盤點建議，用戶「開」。

**偵察**（`acc/q154` `s1.sh`–`s5.sh`，v0.150.0–v0.153.0 四個標籤建置並行）：呼叫展開之後再寫讀者，v0.150.0 做 1 次，v0.151.0 起 2 次——回歸；亂數欄位 `_.q.a = _.q.m` v0.150.0 為真，v0.151.0 起為假。同一處兩筆施用交會之後再讀，兩邊各再做一次（`x, yy` 6、`mk2` 18、`q`、`p` 各一筆 4）：同一條不變式、同一處修法，射程放寬。`I-344` 列上 `{ ...(f r) }` 那一半插樁後是另一件事，拆為 `I-346`。

**成因**（插樁 `dbg1.py`–`dbg7.py`）：
1.  Q-151 在寫入的宇宙裡建成記錄存進注入；欄位 `a` 是帶呼叫輸入的 `g s`（`context: Some`），閉包框是那次呼叫造的記錄 `{ a }`，讀回來不是寫入的節點（`own_its_frames` 只給讀起來就是持有者 `{ a, m }` 的框節點）。
2.  `force_once` 對帶輸入的施用只推節點框；提交投影（`project_for_commit_at` 的欄位迴圈 → `force_each_cell`）強制 `q.a` 時框是空的，做了效應沒記下。
3.  讀者 `m: a` 在 `q` 的框（寫入節點）上找到同一個施用，記憶沒有，再做一次；亂數就是兩個值。
4.  待決交會 `~l & ~r` 的框是交會的框，同理。

**設計**（`q154-ref` `10b94a2`，v0.153.0 之上；+51／−1）：thread-local `FIELD_OF`（持有者、欄位的式子）；提交投影強制一筆寫入記錄的欄位，而那個欄位 `kept_on_no_node`（帶輸入、閉包框不是交會框也沒有節點；或待決交會）時設上；`force_once` 對 `kept_on_no_node` 而式子等於那個欄位的施用，推持有者為框。

**走過的路**：p1（帶輸入的欄位握著它的框：讀回來的 span 不同，比不到）；p1b（不看 span：讀者對了，但讀回來的框位址就是內容，兩筆寫法相同的合成一筆，`x` 兩次 2 → 1，拿掉）；p2（只在 `force_recursive`：一格）；p3（提交投影、按式子比對）；p4（加待決交會）；精簡拿掉遞迴走訪那一處（mW 存活、格子逐格相同）與框數條件（mA 存活、插樁框數都是 0）。

**校準**：v0.153.0 r1 錯 17／26、r2 10／18、r3 3／5；標「as v0.153.0」的格兩極都綠。**變異**：參考上 4／4 擋下（提交投影不設持有者、待決交會不算、帶輸入的不算、持有者給碰到的任何施用）；最後一個第一輪存活，插樁後補 K 組格（記錄自己有寫法相同的欄位）擋下。

**驗收**（交付 `cbe47ff`：`lib.rs` 與 `10b94a2` 同一個 blob；受理 tools `dev` `b0a11c1`）：探針 5 次 5／5；全樹 **346／3101／0**；警告 21 條同 v0.153.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand153` 與 v0.153.0 同時跑，`mcmp`、`tcmp` 0 行，讀數只差 `I-344` 一格；格子 `s1`–`s5` 與參考相同，Q-117 shadow 同；四十份掃描只差 `q117` 的亂數根。驗收關與驗收的量測流第一次並行（新主機不是 WSL）。交付方的 `cand153` 兩邊先後跑，不是工單要的同時跑（`tcmp` 仍 0 行）。

**值得記住的**：
1.  **存起來的施用，身分要跟著持有者走**：Q-153 把名字的展開改成讀法，身分留在名字；這裡呼叫造的欄位沒有名字可讀，身分只能是持有它的那筆記錄的節點。
2.  **「框位址就是內容」會把寫法相同的兩筆合成一筆**：p1b 用欄位自己的框當身分，讀者各形都對，卻弄壞 D109。按持有者的節點加式子才分得開。
3.  **存活變異先插樁再決定加格子或刪程式碼**：mW、mA 插樁看到確實沒作用，刪；mE 插樁看到有作用、只是格子看不到，補格子。

**記帳**：
*   Inbox `I-344` 結。新開 `I-346`（開卡時）。

## Q-155 — 一個名字的記錄經函式交回，展開它就是讀它（2026-12-04，**受理**；沒有新裁定）

**起因**：`I-346`（Q-154 偵察時從 `I-344` 拆出）；v0.154.0 盤點建議，用戶「開」。

**偵察**（`acc/q155` `s1.sh`–`s3.sh`，v0.150.0–v0.154.0 五個標籤建置並行）：`{ ...(f r) }` 與兄弟交會、寫兩次、之後讀者，v0.150.0 都是 1，v0.151.0 起多做（v0.151.0、v0.152.0 演化時就做；v0.153.0 起提交 2–4）——回歸；亂數 `_.q.a = _.r.a` v0.150.0 為真，v0.154.0 為假。交回名字記錄的式子不只 `(x -> x)`：展開或巡參數的函式、名字的欄位、本體寫名字的函式、lambda、別名、清單元素、與記錄交會——同一條不變式，射程放寬。根上展開呼叫（各版皆然）新開 `I-347`；呼叫造的記錄交給函式再展開（每版多一次）看起來是 `I-052`，原因未查。

**成因**（插樁 `dbg1.py`、`dbg2.py`）：
1.  Q-151 在寫入的宇宙裡建同一座標的兩筆寫入；`f r` 在那裡交回 `r` 那筆記錄（每次求值都是新的一筆），展開進來的 `a` 是 `r.a` 那個施用的複本，存起來讀回去不是任何節點的欄位。
2.  提交時 `r` 自己的 `a` 在 `r` 的節點上做一次，`q.a` 的複本認不出，再做一次；亂數是兩個值。
3.  Q-153 的 `readers_of_a_name` 只在來源寫成名字時換成讀法：它認的是語法，不是值。

**設計**（`q155-ref` `46241f3`、`11cbf37`，v0.154.0 之上；+226／−11）：名字讀到的記錄帶著那個名字（`ComboVal.read_as`：路徑與框；不是身分）——路徑求值得到記錄時、名字讀到的配方強制成記錄時（配方表 `RECIPE_READ_AS`）標上，先標的留著；巡路延伸；交會時一個欄位是握著它的那些名字的。展開時帶效應的欄位換成名字的讀法（兩個名字的換成兩個讀法的待決交會）；來源寫成名字而不是本地綁的，照 Q-153（根不變）。

**走過的路**：p1（只標記錄：`p.r` 讀到的是配方、參數標成自己、`...x` 的語法蓋過標記）；p2（配方表、標記優先：`{ ...r }` 根變了）；p3（巡路；同名用展開的框）；p4、p5（交會：一邊、兩邊都是名字）；p6（拿掉 `force_once` 為名字的配方標記：變異存活、格子連根相同、插樁九形沒有一次標到還沒標的記錄）。

**校準**：v0.154.0 r1 錯 20／29、r2 7／10、r3 3／5；標「as v0.154.0」的格兩極都綠。**變異**：最終參考上 9／9 擋下；「標記總是蓋過寫下的名字」探針綠，只由格子的根擋下（探針不比根）。

**驗收**（交付 `9f447c2`：四個引擎檔與 `11cbf37` 逐一同一個 blob；受理 tools `dev` `d91834f`）：探針 5 次 5／5；全樹 **347／3104／0**；警告 21 條同 v0.154.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand154` 與 v0.154.0 同時跑，`mcmp`、`tcmp` 0 行，讀數只差 `I-346` 一族五格；格子 `s1`–`s3` 與參考相同（只差亂數根），Q-117 shadow 同；四十份掃描只差 `q117` 的亂數根。交付方的 `cand154` 兩邊同時跑，§8 與工單沒有不符之處。

**值得記住的**：
1.  **開卡前在前幾版上量，不只上一版**：v0.154.0 盤點只看到 `{ ...(f r) }` 一格；在 v0.150.0 上量才知道是回歸、而且射程是「任何交回名字記錄的式子」。
2.  **語法認不出的，讓值帶著**：Q-153 從語法認名字，值經過函式就丟了；標記跟著值走，不是身分、不比較相等，才不會把寫法相同的兩個名字合成一筆。
3.  **只動根的變異，探針擋不住**：mW 讓既有形的根偏離，探針全綠；守衛要連根比的格子。
4.  **沒查的話不要寫成成因**：工單初稿把 H 族寫成 `I-052`、把 v0.150.0 的 2 寫成兩個錯抵消，都沒查證；更正為「看起來是……原因未查」。

**記帳**：
*   Inbox `I-346` 結。新開 `I-347`（開卡時）；`I-052` 加註 H 族（原因未查）。

## Q-155 更正（2026-12-04，v0.155.0 盤點時發現）

Q-155 偵察的兩組格把 `r: mk "x"` 放在檔頭（`$R`），規格欄卻沒算 `r` 自己的一個位元組：`s1.sh` H1–H3（`{ ...(f (mk "x")) }`，標 1、2、3，應是 2、3、4）與 `s2.sh` W4（根上 `...(mk "x")`，標 1，應是 2）。據此寫下的兩句是錯的：
1.  「呼叫造的記錄交給函式再展開，每版多做一次，看起來是 `I-052`」：檔裡沒有 `r` 時（`acc/q155/s4.sh` X 組）v0.154.0、v0.155.0 都對；v0.150.0 寫兩次少一次。這一族沒有缺陷。
2.  「根上 `...(mk "x")` 寫一次提交 2」（`I-347` 的前一半）：各版都是 1。`I-347` 改寫為「根上展開函式呼叫的結果，演化時就做」：`...(f (mk "x"))` 演化 1、提交 2（三版相同），`...(f r)` 演化 1、提交 3（v0.155.0 2）。

錯句出現在：工單 §6 與探針檔頭註解（tools `0576600`、`42b62ac`、`4d90778`）、本檔 Q-155 節的偵察與「值得記住的」第 4 條、`CHANGELOG` `[0.155.0-draft.1]` 的已知留白頭兩條、v0.155.0 三個 `top` 提交與標籤訊息的 `Still open:` 頭兩句。已推的不改；`WORK_QUEUE` 的 `I-347` 列與 `I-052` 的加註改寫。CHANGELOG `[Unreleased]` 編輯性記一筆。

**教訓**：標「對照」的格在每一版都錯，先懷疑規格欄，不是引擎。W4 標 `(1, ctl)`，五版都是 2——對照格五版都「錯」本身就是儀器的訊號。格子的檔頭帶著有效應的名字時，規格欄要把它們算進去。

## Q-156 — 根上展開函式交回的記錄，由提交做一次（2026-12-05，**受理**；沒有新裁定）

**起因**：`I-347`（Q-155 偵察旁量新開，v0.155.0 盤點更正後改寫為「根上展開函式呼叫的結果」）；v0.155.0 盤點建議，用戶「開」。

**偵察**（`acc/q156` `s1.sh`–`s3.sh`、`s5.sh`、`s6.sh`，v0.150.0–v0.155.0 六個標籤建置並行；規格欄算進檔頭每個有效應的名字）：根上 `...(f (mk "x"))` 演化 1、提交共 2（規格 0、1），各版皆然——不是回歸；`...(f r)` 同；寫兩次 v0.150.0–v0.154.0 提交 4、v0.155.0 提交 3（規格 2）。直接寫的 `...(mk "x")`、`k: (_ -> mk "x")` 的 `...(k 0)`、記錄裡的展開都對。**偵察時修正的前提**：原以為演化不做任何效應；量 `q: g "x"` 才知道各版都在演化時做 1、提交不重做——自己做效應的格在演化時觀測、存答案（D131）。所以根上 `...(w (g "x"))` 演化 1、總共 1 不是缺陷；第一版原型把它弄成讀 `_`。

**成因**（插樁 `dbg1.py`–`dbg4.py`）：
1.  根上的展開在演化時就要知道它的鍵，`evolve_spread` 當場展開，效應開著；套用 `f` 時 `apply_morphism_dispatch` 為內建函式做參數具名欄位的強制複本（帶規則的函式不讀它），這份複本在演化時做了效應，答案沒有留下；展開落下的欄位是參數自己的配方，提交再做一次。
2.  寫兩次：Q-155 把記錄標成 `f` 的參數 `x`，展開落下的欄位成了呼叫框裡的讀法 `x.a`；兩次呼叫的框內容相同，`unify.rs` 的 `two_applications`／`more_applications` 併成一個框裡的 `x.a & x.a`，只做一次。

**設計**（`q156-ref` `4b27613`，v0.155.0 之上；+27／−1）：根上展開時（`ROOT_SPREAD`）帶規則的函式不做那份複本（同 Q-136 在找 ⊥ 那一趟）；參數（`node_id == 0` 的框綁的名字）不標記錄；展開裡寫的參數沒有標記時，欄位留參數自己的。

**走過的路**：p1（整個根上展開當簿記：寫兩次合成一次、提交後再寫被拒、`...(w (g "x"))` 讀 `_`，拿掉）；p2（參數不標）；p3（展開裡的參數）；p4（不做複本）。

**校準**：v0.155.0 r1 錯 11／17、r2 10／13、r3 7／12；標「as v0.155.0」的格兩極都綠；第一次校準時 `(x -> { a: x.a })` 寫兩次那格被標成對照，提交探針前改正。**變異**：參考上 7 個擋下 4 個；3 個存活（不還原旗標、內建函式也不做複本、任何本地名字都留原欄位），插樁後照留——提交在投影前同一條執行緒重落根上的展開，量過的各形次數與根不變；格子裡根上展開時沒有內建函式拿到帶具名欄位的記錄；沒有標記的本地名字 21 次全是參數。

**驗收**（交付 `4a8e492`：四個引擎檔與 `4b27613` 逐一同一個 blob；受理 tools `dev` `23a3929`）：探針 5 次 5／5；全樹 **348／3107／0**；警告 21 條同 v0.155.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand155` 與 v0.155.0 同時跑，`mcmp`、`tcmp` 0 行，讀數只差 `I-347` 三格；格子五組與 Q-155 的三組與參考相同（只差亂數根），Q-117 shadow 同；四十份掃描只差 `q117` 的亂數根。驗收關那一次成本探針 71.49s（v0.155.0 38s），兩邊同時重跑兩輪都是 43 秒上下，驗收 38.29s、交付方三輪 38.45–38.70s，沒有重現（原因未查）。

**值得記住的**：
1.  **先量最簡單的對照，再定「應該是多少」**：「演化不做效應」不是引擎對每種格的模型；`q: g "x"` 一格就推翻了偵察的前提，也救了 `...(w (g "x"))`。
2.  **標「as 上一版」要兩極都量過再標**：一格對照在上一版其實是錯的，校準才抓到。
3.  **「根不變」也是主張，要量**：工單草稿寫根不變，`roots.py` 量出兩格會變。
4.  **計時尖峰只出現一次時，兩邊同時重跑才下結論**：71.49s 與 `tcmp` 的兩行都是一次性的。

**記帳**：
*   Inbox `I-347` 結。沒有新開的列。

## Q-157 — 清單依值的次序排（2026-12-05 開，2026-12-06 **受理**；裁定 D136）

**起因**：v0.156.0 盤點後用戶擔心效應走廊（Q-130–Q-156）沒有解在痛點上；走廊改走「一頁模型＋oracle 差分」，等額度重置再做（`I-345` 暫停），先做使用者第一天會撞到的問題。偵察（`acc/inv156/rday1.py`–`rday3.py`）找到 `I-096` 的 `/sort` 那一半與 `I-097`。

**偵察**（v0.156.0）：`/sort` 照印出的字串排；`/sort_by` 只認整數比較器（callback 施在一對值上，回負／正整數，其餘當相等），鍵函式、`<=>` 比較器、poset 都原序不動；`/max_by`、`/min_by` 只比數字鍵、其餘 `continue`，字串鍵印未施用的內建。旁量：`3 > 1` 答 `#false`（`I-188`）。

**裁定 D136**（用戶「ok 甲」與兩題，2026-12-05）：見 CHANGELOG。驗收方照既有裁定補兩句：還不是值的照 D119、D121 答 `_`（用戶選項寫「記錄 ⊥」，與 D121 衝突，照 D121，已向用戶揭露）；原因用 `#conflict`（引擎沒有 `#type_mismatch`）。

**設計**（`q157-ref` `bb8694b`，v0.156.0 之上；`list.rs` +88／−53）：`ordered` 與 `order_cmp` 兩個模組層的函式，四個內建共用。

**校準**：v0.156.0 r1 錯 10／15、r2 12／13、r3 6／10，錯的全是目標格；參考 3／3。浮點印法沒有 `.0`，「`[1.0, 1]` 保留原序」分不出，拿掉；「超過 2^53」兩極同，改成對照（擋走 f64 的變異）。**變異**：8 個全擋下；第一版探針「`/sort_by` 不穩定」存活（三筆走插入排序碰巧穩定），加三十筆兩種鍵的格（`79f8642`）後擋下。**釘**：全樹第一次在參考上紅三個既有測試，都是 D136 預定的改變，驗收方改釘（`58df076`）。

**驗收**（交付 `904652d`：`list.rs` 與 `bb8694b` 同一個 blob；受理 tools `dev` `615a271`）：探針 5 次 5／5；全樹 **349／3110／0**；警告 21 條同 v0.156.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand156` 與 v0.156.0 同時跑，`mcmp`、`tcmp` 0 行；四十份掃描只差 `q117` 的亂數根。工單說「鍵函式每個元素施用一次」無探針，驗收方以寫檔計數補量（`acc/q157/q3.py`）：一次。

**值得記住的**：
1.  **寫進規格的每一句都要量過**：裁定寫進 `SPEC_09` 時順手多寫了「空清單答 `_`」，兩極都不是；刪掉（`2487fc4`），另開 `I-349`。
2.  **穩定性要用夠長的輸入擋**：短切片走插入排序，不穩定的排序碰巧穩定；三十筆才分得出。
3.  **印法會吃掉格子的分辨力**：浮點印 `1` 而不是 `1.0`，「數值相等保留原序」在 `/sort` 上看不見，要換成記錄的鍵量。
4.  **工單寫「本項無探針」時，驗收方自己補一個便宜的量**：寫檔計數幾分鐘就得到施用次數。

**記帳**：
*   Inbox `I-097` 結；`I-096` 的 `/sort` 那一半結，型別不對的運算元那一半留著。新開 `I-348`（`SYNTAX_10` 範例的 poset）、`I-349`（空清單的 `/max_by`、`/min_by`）。

## Q-158 — 展開的記錄管道進去，就是它展開成的記錄（2026-12-06 開、**受理**；`I-350`，無新裁定）

**起因**：v0.157.0 盤點的第一天偵察（入門文件的範例照寫照跑，`acc/inv157/rday4.py`–`rday7.py`）：`QUICK_REFERENCE` §7 `ext: { ...(1, 2) } |> { s: $.0 + $.1 }` 寫進檔案讀 `s: _`，`oo eval` 答 `3`。

**偵察**（v0.157.0、v0.119.0 逐格相同，不是回歸）：比 Inbox 列寫的寬——列上那格讀的是自己的鍵 `$.k`，碰巧對；展開之外有鍵、清單元素、兩次管道、讀者、右邊是交會、自己的欄位讀展開進來的兄弟都錯；聯集輸入連 `oo eval` 都錯。分派表的列本體與箭頭拿到展開的記錄本來就對（`s3.py`）。

**設計**（`q158-ref` `a225761`，v0.157.0 之上；`eval.rs` +8）：`pipe_apply` 綁 `$` 之前讓輸入的展開落地。第一版多一個「落地成 ⊥ 就回 ⊥」的早退，量過兩邊同答，不承重，拿掉。

**校準**：v0.157.0 r1 錯 10／10、r2 9／22、r3 3／7，錯的全是目標格；參考 3／3。第一版 r3 兩個同根主張不成立（元組展開對 `{ 0: 1, 1: 2 }`、展開名字對名字，兩極都不同根）、一格讀數寫錯；「展開裡有效應、`$` 讀它」在 v0.157.0 就對，改成對照。**變異**：5 個擋 4；第一版探針存活的兩個（跳過 reseal；只在右邊是字面記錄時落地）加「右邊是交會」「自己的欄位讀展開進來的兄弟」兩格（`1332270`）後擋下；mC（脈絡槽用落地的、綁開放項與合併用未落地的）存活——右邊是名字或欄位時，讀座標被記成讀了宇宙，進倉的是管道的式子，讀的時候才跑，展開還在記憶體裡（交付方 Q4；驗收方未另量）。

**驗收**（交付 `df9184e`：`eval.rs` 與 `a225761` 同一個 blob；受理 tools `dev` `777ab97`）：探針 5 次 5／5；全樹 **350／3113／0**；警告 21 條同 v0.157.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand157` 與 v0.157.0 同時跑，`mcmp`、`tcmp` 0 行；格子與根與驗收關逐行相同；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **Inbox 列的那一格可能碰巧對**：列上「展開之外有鍵就對」讀的是自己的鍵；偵察要換讀展開進來的鍵。
2.  **`oo eval` 與檔案不同答時，先查哪些欄位不進倉**：`#[serde(skip)]` 的 `pending_spreads` 就是「存進倉就不見」的地方。
3.  **memo 鍵用內容雜湊時，雜湊不含的欄位會讓不同的值撞鍵**：聯集兩支在 `oo eval` 裡拿回同一個答案（交付方 Q2 補上的成因）。
4.  **工單寫「沒量」之前先量**：分派表與箭頭的格驗收方原以為沒測，量了才知道兩版都對，Q3 改成問「為什麼本來就對」。

**記帳**：
*   Inbox `I-350` 結。無新開的列。

## Q-159 — 寫進去的 Unit 讀回來是 Unit（2026-12-06 開、**受理**；`I-351`，無新裁定）

**起因**：v0.158.0 盤點的第一天偵察（`acc/inv158/rday10.py`、`rday11.py`）：`q: { u: () }` 提交成功，之後倉每一次讀都 `#caid_mismatch`。

**偵察**（v0.158.0、v0.157.0、v0.150.0、v0.119.0 逐格相同，不是回歸）：比 Inbox 列寫的寬——頂層、清單元素、元組、聯集、引數、閉合記錄裡的 Unit 不壞倉，而是丟成 Top（頂層 `Nothing to commit`）。兩層深、欄位 `() & ()`、函式交回的本來就對。**類別掃描**（`s2.py` 22 種原子、`s3.py` 13 種非原子，各寫進欄位、清單、根讀回）：只有 Unit 壞。

**設計**（`q159-ref` `4ff6ed1`，v0.158.0 之上；`store_codec.rs` +4／−1）：`()` 讀回 Unit 原子。舊倉：欄位 Unit 倉讀得回；當時丟成 Top 的仍是 `_`。

**校準**：v0.158.0 r1 錯 8／8、r2 12／17、r3 3／3，錯的全是目標格；參考 3／3。第一版 r3 兩個「`()` 與 `() & ()` 同根」主張，欄位裡兩極都不同根，拿掉；`x: _` 自己不提交，r3 每一邊加一個兄弟。**變異**：5 個全擋（撤回、Top 也讀成 Unit、帶 `#io`、讀成空記錄、寫的那邊寫 `_`）。

**驗收**（交付 `e3e6beb`：`store_codec.rs` 與 `4ff6ed1` 同一個 blob；受理 tools `dev` `270b727`）：探針 5 次 5／5；全樹 **351／3116／0**；警告 21 條同 v0.158.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand158` 與 v0.158.0 同時跑，`mcmp` 0 行，`tcmp` 1 行（兩邊都溢位的四千長引用鏈，變快）；格子與驗收關逐行相同；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **寫、位址、讀三條路要對同一個值**：寫的那邊（`()`）與位址那邊（`TAG_UNIT`）分開，讀的那邊把兩個值並成一支；`oo eval` 不經過倉，看不到。
2.  **同一個錯有兩張臉**：壞倉（欄位）與靜默丟失（頂層、清單），差在提交前有沒有經過一次讀回；Inbox 列只看到壞倉那張，偵察要把每一個寫的位置都走一遍。
3.  **類別掃描定範圍**：每一種原子、非原子寫進欄位、清單、根讀回——一次就知道只有 Unit，工單射程就不用猜。
4.  **舊倉分兩種**：存下的字對、讀法錯（修讀法就回來）；存下的已是錯的值（回不來）。工單寫明哪些回得來。
5.  **工單寫「原因未查」交付方會補**：為什麼兩層深本來就對（Thunk 不經過這一支），是交付方 Q2 找到的。

**記帳**：
*   Inbox `I-351` 結。無新開的列。

## Q-160 — 一個節點讀得出自己的長度與種類（2026-12-07 開、**受理**；`I-352`，無新裁定）

**起因**：v0.158.0 盤點的第一天偵察（`acc/inv158/rday10.py`）：`SYNTAX_08` §3 照寫的 `<<[1, 2, 3]>>.%len ;; 3` 讀 `_`；`%kind` 時有時無。

**偵察**（v0.159.0、v0.158.0、v0.119.0 等逐格相同，不是回歸）：`%len` 引擎讀時沒有算（交付方 Q1：只有經 `build_list_value` 的內建在建構時存了 `%len`）；`%kind` 只在建構時存。讀欄位找不到就落到開放缺鍵——而同一個函式裡 `%id`、`%effect`、`%super` 本來就是讀時算的。poset 進倉之後 `relations` 不見，只剩帶 rank 的成員。規格兩處說法不一，照位階讀：一般記錄的 `%kind` 照 `SPEC_05` §4、`SPEC_09` §6 是 `#combo`（`SYNTAX_07` §3 的註解寫 `#data`，收尾時改）；清單、元組、Enum 照 `SPEC_03` §4 的指名。

**設計**（`q160-ref` `e5e57e7` ＋ `b90e78b`，v0.159.0 之上；`lib.rs` +79，既有釘 +3／−1）：讀時算、不存——清單與元組最大索引 + 1，字串數字元；`%kind` 照 `SPEC_05` §4 依序推斷，poset 從倉裡讀回時以「每個成員在自己拼法的鍵下帶 rank」認出。

**校準**：v0.159.0 錯 18／22、19／23、11／12，全是目標格；r4（根）兩極都綠；參考 4／4。**變異** 9 個：開卡時擋 8（第一版探針放過的「數鍵代替最大索引 + 1」補格擋下），拼法守衛 mP 存活；受理時找到承重的形（`t: (~P.#a, ~P.#b)` 的坍縮 `%kind`），加一格，9 全擋。

**驗收**（交付 `b8101e5`：`lib.rs`、釘與參考同一個 blob；受理 tools `dev` `f4eda4c`，探針補格 `333f126`，工單自己的錯 `b252f57`）：探針 5 次 5／5；全樹 **352／3120／0**；警告 21 條同 v0.159.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand159` 與 v0.159.0 同時跑，`mcmp` 0 行、`tcmp` 0 行；格子與驗收關逐行相同；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **讀時算的元欄位已經有一族**：`%id`、`%effect`、`%super` 都在 `navigate_segments_unmarked` 當場算；`%len`、`%kind` 照同一種做法就不動根。偵察先看同一個函式裡鄰居怎麼做。
2.  **「讀時算、不存」不等於「根不動」**：把讀數寫進成員的檔案，提交時讀數落地成值，根會換——讀數本來就該從 `_` 變成值。工單寫成「根不動」，交付方指出要收窄。
3.  **工單引規格公式要照抄**：`SPEC_03` §5.5 是 `max(index | Combo[index] != _|_) + 1`，工單寫成「最大索引 + 1」；參考、探針、交付全照這句，`[1, 1 & 2]` 讀 `2`。偵察量到了那一格卻沒拿去對原文，受理後才看到（`I-360`）。
4.  **存活的守衛要找會承重的形，不只問交付方**：交付方解釋了為什麼經路徑的那格不承重（Thunk 走不到鍵的比較）；承重的形是成員已經算好、鍵又不是自己拼法的元組。
5.  **SYNTAX 與 SPEC 衝突照位階**：註解寫 `#data` 的那行是編輯性更正，不是裁定。

**記帳**：
*   Inbox `I-352` 結。開卡時新開 `I-356`–`I-359`；受理時新開 `I-360`（`%len` 數進 ⊥ 元素）、`I-361`（記錄與區間的 `%len`，待裁）。

## Q-161 — 長度停在最後一個站得住的元素（2026-12-07 開、**受理**；`I-360`、`I-356`；D137）

**起因**：Q-160 受理後才看到工單把 `SPEC_03` §5.5 的 `max(index | Combo[index] != _|_) + 1` 寫成「最大索引 + 1」（`I-360`）；用戶「可以開 I-360，看有沒有其他小的或有關聯的可以開同一張」。

**偵察**（v0.160.0，`acc/q161/s1.py`–`s4.py`）：⊥ 在尾巴、全是 ⊥，不論清單怎麼造的都數進 `%len`；寫進去的 `%len` 勝過真的長度，還傳到取元素的內建（`extract_list_items` 用它決定取幾個）；`~%List./len` 數數字鍵，`~%Str./len` 數位元組。兩題：寫入 `%len` 怎麼處理——用戶指 `SPEC_08` §1.1，`SYNTAX_08` §4 #1 列三種合法行為，參考引擎取 (b) 忽略（與 `%id` 一致，引擎選擇，不是裁定）；長度的內建要不要與 `%len` 同義——用戶選同義（**D137**）。順帶量到另開的：`I-362`（寫進去的 `%cause` 照讀）、`I-363`（對內建造的清單寫 `%len` 衝突），`I-357` 擴成結構態兩層以上全讀 `_`。

**設計**（`q161-ref` `ec52f4b` ＋ `3171cf9`，v0.160.0 之上；引擎三個檔 +42／−22，Q-160 探針一格 +3／−1）：讀時從最大的數字鍵往下找第一個不是 ⊥ 的元素；存著的 `%len` 讀時不看、取元素時也不看；`~%List./len` 同 `%len`；`~%Str./len` 數字元。什麼都不寫進值裡，根不動。

**校準**：v0.160.0 錯 11／18、6／10、8／12，全是目標格；r4（根）兩極都綠；參考 4／4。**變異** 9 個擋 8：「還是 Thunk 的元素強制來看」（mF）存活——另找二十二格都分不開；交付方 Q2 說明了為什麼：⊥ 元素進倉就是封好的 ⊥，經路徑、經函式放的是整條清單的 Thunk，坍縮態讀時元素都已算好，結構態那條路整段讀 `_`（`I-359`）。

**驗收**（交付 `6867731`：三個程式檔、Q-160 那一格與參考同一組 blob；受理 tools `dev` `7da3ab9`）：探針 5 次 5／5；全樹 **353／3123／1**——那 1 個是 `I-336` 的 `random` 相撞，同一個檔重跑三次都綠；警告 21 條同 v0.160.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand160` 與 v0.160.0 同時跑，`mcmp` 0 行、`tcmp` 0 行；格子與驗收關只差提交雜湊；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **探針釘住的行為要對過規格才算「本來就對」**：Q-160 探針把寫明的 `%len: 7` 讀 `7` 當對照格釘住，那格違反 `SPEC_08` §1.1。這張卡指名只准改那一格。
2.  **同一個量有幾條讀的路，射程就要把每一條都列進去**：`%len` 有讀節點的路、取元素的內建、`/len` 兩支內建；偵察把四條都量了，參考一次改齊，交付後沒有「還有一條答得不一樣」。
3.  **規格允許幾種行為時，引擎選一種不必問用戶**：`SYNTAX_08` §4 #1 三種都合法，取與 `%id` 一致的 (b)，寫進規格「參考引擎取 (b)」；要問的只有規格沒寫的（D137）。
4.  **「讀時忽略」與「存著」會撞**：內建造的清單存了 `%len`，寫入在演化時就交會衝突，走不到讀時忽略（`I-363`）——同一個寫入兩種結局。
5.  **交付方會找到工單沒看的形**：有洞的清單上 `%len` 與取元素的內建不一致（`I-364`），參考與探針都沒碰。

**記帳**：
*   Inbox `I-360`、`I-356` 結。開卡時新開 `I-362`、`I-363`，`I-357` 擴寫；受理時新開 `I-364`，`I-336` 補一次相撞與規格值域。

## Q-162 — 參照讀它的路徑指的節點（2026-12-07 開、**受理**；`I-357`、`I-359`）

**起因**：v0.161.0 盤點建議的那張；用戶「開」。沒有裁定：`SYNTAX_07` §4 #7 寫明 `<<x>>.field` 與 `x.field` 等價，§2 #4 寫明路徑的結構態是對那個座標的活引用。

**偵察**（v0.161.0，`acc/q162/s1.py`–`s5.py`；v0.160.0、v0.159.0、v0.140.0、v0.119.0 讀數相同——一直都有的缺陷，不是回歸）：讀 `_` 的不只 `I-357`、`I-359` 記下的，還有成員持有參照、參照的參照、寫在檔案裡的讀數、記錄裡與箭頭裡的結構態、混血的欄位、`<<P>>[k]`。**成因**（除錯建置）：`<<P>>` 求值成 `Ref`，欄位那一步 `force` 一次——`force` 對 `Ref` 交回讀到的東西、不往下算；巢狀與式子寫的成員交回的還是配方，在配方上找欄位讀 `_`。量下去不併的：`I-358`（`<<_>>` 讀 `_`）不是缺陷——單獨的 `_` 是 Top，根的參照是 `<<_.>>`；`I-065` 一半在射程（經存下的參照再投影），呼叫那一半在 `force` 裡讓參照一路算到底也照舊，是另一個原因。

**設計**（`q162-ref` `d89638e`，v0.161.0 之上；`lib.rs` +11）：只動導航那一步——輸入是參照、不是保留引號時，`force` 之後還是配方或參照就再 `force`，直到是節點。第一版改在 `force` 裡（fF），讀數逐格相同，但會碰到每一個拿參照的地方；參考取窄的。

**校準**：v0.161.0 錯 9／16、16／23、13／22、1／12，全是目標格；參考 4／4。**變異** 6 個擋 4：mP（保留引號時也追）等價——`force` 對保留引號的參照原樣交回，追只是空轉；mG（不限參照，凡是導航到的配方都追）存活，原因未查，交付方 Q2 也沒量到能分開的形。

**驗收**（交付 `a3bdc3e`：`lib.rs` 與參考同一個 blob；受理 tools `dev` `c1d3eea`）：探針 5 次 5／5；全樹 **354／3128／0**；警告 21 條同 v0.161.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand161` 與 v0.161.0 同時跑，`mcmp` 0 行、`tcmp` 0 行；格子與驗收關只差版本字與 `random` 的根；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **開卡前在好幾版上量**：只比上一版看不出是回歸還是一直都有；這張在 v0.119.0 就一樣，射程就不必問「哪一版弄壞的」。
2.  **看起來同類的列，量了才併**：`I-358` 看起來是同一種讀 `_`，量下去是 Top 讀 Top；`I-065` 看起來整列都是參照的事，量下去一半是導航那一步、一半是呼叫。
3.  **同一個讀數兩種修法時，取碰得最少的**：在 `force` 裡改與在導航那一步改，讀數逐格相同；但改 `force` 會碰到每一個拿參照的地方。兩種都修不好的那一格（呼叫存下的多段參照），就是另一個原因。
4.  **一道上限要在上限兩側量**：參考追 64 次，偵察量了 30 長的鏈就沒再往上；交付方在 64 前後量，驗收方再量坍縮與結構態兩種讀法，才看到 N=66 兩種讀法不等、N≥67 讀 `_ ;; #no_coordinate`（`I-365`）。交付與參考同形，所以兩邊同漏。
5.  **存活的變異如果交付方也分不開，就照實寫原因未查**：mG 兩邊都沒找到承重的形，記著，不硬編一格去擋。

**記帳**：
*   Inbox `I-357`、`I-359` 結；`I-358` 量為不是缺陷，結；`I-065` 只剩呼叫存下的多段參照那一半。受理時新開 `I-365`。

## Q-163 — `random` 抽的值在 [0, 1)（2026-12-07 開、2026-12-08 **受理**；`I-336`）

**起因**：v0.162.0 盤點建議的那張；用戶「開 I-336」。沒有裁定：`SPEC_09` 第 290、349 行寫明 `/random` 產生 [0, 1) 之間的值。

**偵察**（v0.162.0，`acc/q163/s1.py`、`s2.py`；v0.161.0、v0.160.0 讀數相同，寫法從創世提交就沒動過）：`math.random` 答 `u64 % 1000` 的整數；兩千次只有 866 個不同的值。引擎的浮點數本來就能用：印出、運算、`==`、`&`、`/floor`、提交讀回都照常。**位址**：`REAL_03` §6.1 把小數部存成 64 位元，比 2⁻⁶⁴ 細的差別共用位址（`I-205`，O88 待裁）；53 位元除以 2⁵³ 的格點永遠是 2⁻⁶⁴ 的整數倍，所以不必等 O88。量到不併的：`I-089`、`I-069`、預設燃料。

**設計**（`q163-ref` `d03d397`，v0.162.0 之上；`math.rs` +6／−2）：右移 11 位、除以 2⁵³，答 `Float`；`#nondet` 照舊。規格沒寫分佈與解析度，參考取均勻與 2⁻⁵³ 格點，收尾寫進 `SPEC_09`。

**校準**：v0.162.0 r1 錯 6／8、r3 錯 2／11，全是目標格；r2、r4（守衛、對照）綠；參考 4／4。**變異** 7 個擋 5：m64（64 位元除以 2⁶⁴）實際上等價——小數部仍是 2⁻⁶⁴ 的整數倍，只在約 2⁻⁵⁴ 的機率捨入成 `1.0`；mS（24 位元的格）不違反規格——規格沒寫解析度。

**驗收**（交付 `5010133`：`math.rs` 與參考同一個 blob；受理 tools `dev` `c51f318`）：探針 5 次 5／5；全樹 **355／3132／0**；警告 21 條同 v0.162.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand162` 與 v0.162.0 同時跑，`mcmp` 0 行、`tcmp` 1 行（溢位那一格的計時，交付較快）；格子只差抽到的值與根；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **探針的假紅先問規格寫了什麼**：`I-336` 開了一個多月都當成探針的問題（「兩次相同約千分之一」）；查 `SPEC_09` 一行就知道是引擎不照規格。
2.  **換值的型別前先量身分那一層**：答 `Float` 會不會撞上已知的位址碰撞（`I-205`），先查 `REAL_03` §6.1 再定格點；選對格點，待裁的 O88 就不擋這張卡。
3.  **規格沒寫的選擇，探針不釘、收尾寫明**：分佈用四分位釘（mL 擋得下），解析度不釘（mS 存活照留），參考的取法寫進規格「參考引擎取…」。

**記帳**：
*   Inbox `I-336` 結。

## Q-164 — 參照串成的鏈讀到盡頭，參照環是靜止循環（2026-12-08 開、2026-12-08 **受理**；`I-365`，併 `I-065` 的呼叫那一半）

**起因**：v0.163.0 盤點建議的那張；用戶「開 I-365」。沒有裁定：`SYNTAX_07` §4 #7（`<<x>>.f` ≡ `x.f`）、§2 #4（觀測引用看到座標當下的內容）與 `SPEC_12` §1.1（純引用環是 `#static_cycle`，規則 3 層無關）已寫明；`#no_coordinate` 只給開放記錄沒定義的座標。

**偵察**（v0.163.0；v0.162.0 同，環的讀數 v0.161.0 也同，`acc/q164/s1.py`–`s9.py`）：比 `I-365` 記的寬。長鏈讀穿 67 個以上讀 `#no_coordinate`；三跳以上的整段讀印半路上的參照；參照環印出參照、混環讀 `#fuel_exhausted`；兩個呼叫造的記錄裡同拼法的 `<<b>>` 讀成假環。成因：`force` 與導航那一步各自最多追 64 次、都不記走過的參照；`force(Ref)` 只走一步 `force_once`。名字鏈是巢狀的、座標記在 `computing`，所以名字環認得出、太深報 `#max_depth_exceeded`。量到另開的：`I-366`（參照鏈演化超線性）、`I-367`（名字環按裸名記的假環）、`I-368`（`oo eval` 聯集丟一支）；`I-066` 補一筆量測。

**設計**（`q164-ref` `f68793d` → `70c2913`，v0.163.0 之上；`lib.rs` +37／−20）：`chase_refs` 追到讀到的不是參照為止，記著走過的參照（路徑相同、框是同一組 `Arc`），重複就答 `static_cycle_top`；不設上限，每一步 `force_once` 計燃料。`<<P>>` 在 P 存著參照時讀穿，與 `SYNTAX_07` §2 #4 一致；全樹沒有一格釘著舊印法。驗收關量到參考順手讓 `I-065` 的呼叫讀到函式，併進本卡、探針加 r5。第一版在導航那一步也追、每一步另外計費；變異量出兩樣都不承重，第二版拿掉。

**校準**：v0.163.0 r1 錯 17／40、r2 錯 27／48、r3 錯 43／69、r4 錯 1／14、r5 錯 8／10，全是目標格；參考 5／5。**變異** 8 個擋 6：mF（只比路徑、不比框）——不同框的同拼法參照不在同一輪 `seen` 裡相遇；mP（`preserve_refs` 下也追）——`force_recursive` 先交回參照。兩者在量過的形裡都碰不到。

**驗收**（交付 `b135a60`：`lib.rs` 與參考同一個 blob；受理 tools `dev` `617c369`）：探針 5 次 5／5；全樹 **356／3137／0**；警告 21 條同 v0.163.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand163` 與 v0.163.0 同時跑，`mcmp` 0 行、`tcmp` 0 行；格子 s1–s6 與驗收關 0 行差；四十份掃描只差 `q117` 的亂數根。**工單錯了一格**：N=4000 寫讀 `#blur #fuel_exhausted`，那是第一版參考的讀數；定案版讀 `1`，驗收關自己的紀錄裡就有。

**值得記住的**：
1.  **兩條各有上限、都不記走過的路，合起來不是一條有上限的路**：鏈長 65、66、67 三種讀法，來自兩個 64 跳迴圈怎麼疊。修法是記走過的，不是調上限。
2.  **改了參考之後，工單上的讀數要在定案版上重量**：N=4000 那格抄了第一版，交付方抓到。
3.  **認環要認身分，不只認拼法**：參照記「路徑＋框」，名字環還按裸名記（`I-367`），同一條不變式的另一半留給下一張。

**記帳**：
*   Inbox `I-365`、`I-065` 結。

## Q-165 — 名字在另一個框裡是另一個座標（2026-12-08 開、2026-12-09 **受理**；`I-367`）

**起因**：v0.164.0 盤點建議的那張；用戶「開」。沒有裁定：`SPEC_12` §1.1 第 1 條（環是正在觀測的節點路徑已在觀測堆疊上）；v0.164.0 在同一節寫了「同一個引用」是同一條路徑、在同一組框裡解析，名字是同一條不變式的另一半。

**偵察**（v0.164.0；v0.150.0 同，`acc/q165/s1.py`–`s6.py`）：比 `I-367` 記的寬。純跳的假環讀 `#static_cycle`（兩個、三個記錄，內層，欄位的欄位，清單裡的記錄，`oo eval`）；帶變換的假環讀 `#divergent`，提交印 `#divergent at r.x` 並存下 ⊥（運算、同拼法的參數、另一個記錄上的函式）。成因：`force_lexical_name` 把正在強制的名字按拼法記在 `lexical_forcing`。量到另開的：`I-369`（經記錄串的名字鏈提交超線性）。

**設計**（`q165-ref` `341b574`，v0.164.0 之上；`lib.rs` +12／−6）：鍵＝裸名＋找到它的框（框物件的身分）；`lexical_forcing`、`entry_hops`、閒置項的刪除、`cycle_reentry` 同鍵；`cycle_chain` 仍記裸名。修好假的捷徑之後，同拼法的鏈付真鏈的成本：N=200 提交 0.25 秒 → 5.2 秒；在 v0.164.0 上量了各用一個名字的同形（5.4 秒），確認是鏈本來的成本，另開 `I-369`。

**校準**：v0.164.0 r1 錯 16／25、r2 錯 10／10、r3 綠（守衛 25 格）、r4 錯 3／11，全是目標格；參考 4／4。**變異** 5 個擋 3：mE 第一輪存活，插樁量到「讀者在環外的變換」三格，補進 r3 後擋下；mU（名字的重入檢查永遠不中）存活——真環由 `in_flight`（同一個 thunk）或 `computing`（根上的座標）接住，名字的檢查只是先走到；mD（閒置項按拼法刪）存活，讀數與時間同。

**驗收**（交付 `cd56c94`：`lib.rs` 與參考同一個 blob；受理 tools `dev` `14e293b`）：探針 5 次 5／5；全樹 **357／3141／0**；警告 21 條同 v0.164.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand164` 與 v0.164.0 同時跑，`mcmp` 0 行、`tcmp` 0 行；格子 s1–s5 與驗收關 0 行差，s6 與偵察 0 行差；四十份掃描只差 `q117` 的亂數根。驗收方加量：內容相同、外層不同的兩個記錄讀得開（`acc/q165/s7.py`）。

**值得記住的**：
1.  **修好假的捷徑之後，量真鏈的成本**：假環把長鏈截短，看起來便宜；修好之後的時間要和「不撞名的同形」在舊版上比，才分得出是本卡的回歸還是鏈本來的成本。
2.  **身分是框，不是框的內容**：規格寫不變式（同一個節點），不寫機制（指標）。
3.  **存活的變異要問「誰接住了」**：mU 存活不是探針缺格，是另一個機制（`in_flight`）在同一處負責；交付方 Q2 說明了分工。

**記帳**：
*   Inbox `I-367` 結。

## Q-166 — 聯集裡讀參照的一支不吸收別支（2026-12-09 開、2026-12-09 **受理**；`I-368`）

**起因**：v0.165.0 盤點建議的那張；用戶「開」。沒有裁定：`SPEC_01` §2.4.2（`b <= a` 才吸收；未定的值不得吸收已知值）、`SYNTAX_07` §2 #4（觀測引用看到座標當下的內容）；與 D110 同方向。

**偵察**（v0.165.0；v0.150.0、v0.120.0 同，`acc/q166/s1.py`–`s3.py`）：比 `I-368` 記的寬。`oo eval` 裡參照到值、記錄、聯集、型別、清單（含十層深、清單裡的聯集）都吞掉旁邊那支；存下的 `k: a | 5` 在座標寫入前提交，5 被丟掉並存進歷史；參照旁邊的效應那支也丟（效應照做）。成因（插樁）：吸收只把 thunk 當內容未知，參照留著原形當吸收方，探測在讀不到座標的語境裡讀成 `#no_coordinate` 的 Top。

**設計**（`q166-ref` `f521292`，v0.165.0 之上；`eval.rs` +5／−1、`value.rs` +19）：任何深度存著活參照的一支不能當吸收方；讀了之後照值吸收。第一版只排除最外層的參照，清單裡的參照仍錯；插樁後改成任何深度。

**校準**：v0.165.0 r1 錯 16／21、r2 錯 3／8、r3 綠（守衛 16 格）、r4 錯 3／7，全是目標格；參考 4／4。**變異** 5 個全擋（不加規則、只看最外層、不進記錄與清單、不進巢狀聯集、走到 8 層為止）；區間、補、`local` 三支沒有格子碰得到（交付方 Q3：區間與補進聯集前已讀；`local` 讀數看不出差）。

**驗收**（交付 `58c489a`：`eval.rs`、`value.rs` 與參考同 blob；受理 tools `dev` `6e4966b`）：探針 5 次 5／5；全樹 **358／3145／0**；警告 21 條同 v0.165.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand165` 與 v0.165.0 同時跑，`mcmp` 0 行、`tcmp` 0 行，讀數只有 `I-368` 那一列變；格子 s1–s3 與驗收關 0 行差；四十份掃描只差 `q117` 的亂數根。驗收方加量（`acc/q166/s4.py`、`s5.py`）：參照與具體值的 `&` 兩極逐格相同；提交時相遇印假的 `#conflict at k`，是 `I-066`。

**值得記住的**：
1.  **交付方 Q2 追到落地語境是空根**：提交時 `unify` 用 `eval_context`（空根），不是 `write_context`；在那裡讀參照得 `#no_coordinate`。這解釋了「座標還沒寫就提交」會丟一支，也是 `I-066` 的線索。
2.  **試作的參考要在最寬的格上量**：只排除最外層的版本，在清單裡的參照上仍錯；插樁看到探測讀成 `#no_coordinate` 才改成任何深度。
3.  **規格寫不變式**：「還沒讀到的支不吸收」，不寫 `contains_ref`。

**記帳**：
*   Inbox `I-368` 結；`I-066` 補上 Q2 的線索。

## Q-167 — 提交只回報讀者讀到的 ⊥（2026-12-09 開、2026-12-09 **受理**；`I-066`）

**起因**：v0.166.0 盤點建議的那張；用戶「開」。沒有裁定：`SPEC_10` §2.3.1（D56、D110 款、Q-122 款）、`SYNTAX_07` §2 #4。

**偵察**（v0.166.0；v0.150.0、v0.123.0 同，`acc/q167/s1.py`、`s2.py`）：比 `I-066` 記的寬。配方遇上活參照的每一種形，提交都印 `#conflict` 並把它存進提交物件的 `reported_bottoms`（進提交摘要），之後每次提交再印。演化關卡用同一個走訪，假的 ⊥ 在寫入前就在，於是晚到的寫入讓參照配方讀成 ⊥ 照收、存 ⊥——名字、路徑同形早就拒。v0.120.0–v0.122.0 假的不報，真的也漏報，不是對的那一極。成因：`read_bottoms_of` 開著 `preserve_refs`（Q-122 原文「活引用不碰」），提交投影判 ⊥ 時卻會關掉它（D110 註解）。

**設計**（`q167-ref` `4581827`，v0.166.0 之上；`universe.rs` +4／−3）：走訪讀穿參照。

**校準**：v0.166.0 r1 錯 18／21、r2 綠、r3 錯 5／7、r4 錯 1／5，全是目標格；參考 4／4。**變異** 3 個全擋（不改、只修提交、只修演化）。

**驗收**（交付 `1a83a80`：`universe.rs` 與參考同 blob；受理 tools `dev` `8b18d94`）：探針 5 次 4／4；全樹 **359／3149／0**；警告 21 條同 v0.166.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand166` 與 v0.166.0 同時跑，`mcmp` 0 行、`tcmp` 0 行，讀數只有 `I-066` 那幾列變；格子 s1、s2 與驗收關 0 行差；四十份掃描只差 `q117` 的亂數根。驗收方加量（`acc/q167/s6.py`）：`--pin`、展開、清單裡的 `<<_.>>` 交會，假回報都消失，真 ⊥ 照報，根兩極相同。

**值得記住的**：
1.  **一個旗標開在兩處、關在一處**：投影判 ⊥ 時關掉 `preserve_refs`，走訪沒有；D110 的判例早寫「判 ⊥ 須讀讀者讀的東西」。同一個讀數的每個入口要一起查。
2.  **假回報也遮住真的拒絕**：演化關卡比「寫入前後的 ⊥」，假的 ⊥ 在前面就在，新的 ⊥ 就看不見。修回報，同時讓演化多拒一類寫入。
3.  **便宜可能是錯出來的**：v0.166.0 在深度上限外快，是因為假衝突把每格截短（同 Q-165 的模式）。修對之後，參照配方鏈過了上限超線性，交付方 Q4 做不到：走訪的記憶不存撞到上限的讀數，照存會答錯另一個深度。記成 `I-370`。

**記帳**：
*   Inbox `I-066` 結；`I-370`（Q-167 偵察新開）留著，補上 Q4 的卡點。

## Q-168 — 一格寫下的值只算一次，不論經什麼讀到（2026-12-10 開、2026-12-10 **受理**；`I-369`）

**起因**：v0.167.0 盤點建議的那張；用戶「開」。沒有裁定：`SPEC_10` §2.3.1 Q-126 款第 2 條、D132。

**偵察**（v0.167.0；v0.164.0 同，`acc/q168/s1.py`、`s5.py`、`s6.py`，插樁 `dbg_all.diff`）：比 `I-369` 記的寬。路徑、記錄欄位、經記錄串的名字、兄弟、頭是效應的鏈，深度上限以內都是 N²：強制次數 N²，不同的 thunk 只有格數。成因：座標快取（Q-134 演化、Q-138 提交投影）只認裸名字；找 ⊥ 的走訪（Q-136）不收兄弟框與略過效應的格；`made_in_a_call`／`answer_syntax` 在 `eval_context` 裡強制整值不帶快取；格快取只收純的。`I-370`（深度上限外）與 `I-366`（強制次數本就線性）是別的事，不併。

**設計**（`q168-ref` `13358eb`，六個提交，v0.167.0 之上；`lib.rs` +223／−4、`unify.rs` +5／−2）：格快取以 `cell_id`（語法＋解析時的框）加 `placed`（寫下的位置＋所在記錄的節點）為鍵；第一次只記鍵（`CELL_SEEN`），第二次存；已以名字存下的不另存（`NAME_KEPT`）；整值檢查換一份自己的格表（`with_own_cells`）；走訪收兄弟框與略過效應的格，命中時加回略過的次數。

**校準**：v0.167.0 r1 錯 4／7、r2 錯 4／7，全是目標格；守衛 r3、r4 綠；參考 4／4。**變異**：拿掉格快取、只收純的、整值檢查不帶快取、走訪不收兄弟框、走訪不收略過效應的格，5 個擋下；鍵的三道（位置、節點、第一次不存）單拿一道存活、任兩道一起拿被既有效應探針擋；記憶體兩道由 `cand167` 的 `mcmp` 擋。

**驗收**（交付 `313d9ae`：兩個檔與參考同 blob；受理 tools `dev` `5c8b32c`）：探針 5 次 4／4；全樹 **360／3153／0**；警告 21 條同 v0.167.0；conformance **213／213**；Windows 0；紅線、IO 根同；`cand167` 與 v0.167.0 同時跑，`mcmp` 3 行都變小、`tcmp` 6 行都變快，讀數只差雜訊；`s2` 守衛與驗收關只差兩格亂數根；`s5`、`s6` 每種鏈都在界內；四十份掃描只差 `q117` 的亂數根。交付方 §8.3 指出工單行數寫錯（實為 223／4、5／2）。

**值得記住的**：
1.  **一個不變式只兌現了一種讀法**：Q-134、Q-136、Q-138 都是「一格一個值」，只做到裸名字；路徑、欄位、兄弟、整值、效應開頭的鏈各漏一塊。偵察要把每一種讀法都量，不只量 Inbox 記的那一形。
2.  **鍵的幾道守衛會互相遮蔽**：「第一次不存」把位置與節點兩道的缺口藏起來，單拿一道都存活。D109 要由鍵本身守住，不能靠存的時機。
3.  **記憶體是驗收的一軸**：每格第一次就存，記憶體大 35–40%，探針看不到，只有 `cand` 的 `mcmp` 擋得住。

**記帳**：
*   Inbox `I-369` 結。`I-370`、`I-366` 留著。

## Q-169 — 參照落地是一格（2026-12-10 開、2026-12-10 **受理**；`I-366`）

**起因**：v0.168.0 盤點建議的那張；用戶「開」。沒有裁定：Q-117（一個座標的成本是那個座標）、D132、`SYNTAX_07` §2 #4（參照存成它自己）。

**偵察**（v0.168.0，`acc/q169/s1.py`–`s7.py`；堆疊取樣 `gsample.py`，本機 `perf_event_paranoid=4` 擋 perf，改用 gdb 以子行程啟動、外部定時送 SIGINT、取工作執行緒）：比 `I-366` 記的寬，不是鏈的事。值是裸參照的定義每一個都付整個工作集：七種形 1000 個演化 3.2–5.6 秒，常數 0.45 秒；同樣一千個參照寫在兩千個常數之後 24 秒、之前 6 秒。成因：Q-117 的 `fast_value` 不收參照，每一個走完整交會（`unify_universe`、整筆雜湊、`note_session_incoming`、`relabel`／`bump_world`）。就地落地次數：參照定義 41 個只 1 個，其他形 41／41。經 `_.` 讀一次就複製整個根是另一個機制，新開 `I-371`，不併。

**設計**（`q169-ref` `0661121`，v0.168.0 之上；`universe.rs` +5／−1）：`fast_value` 收 `Value::Ref(_)`。第一版只收有段落的參照、並把參照讀的名字登進讀者索引；拆出「不登記」（mR）與「連 `<<_.>>` 也收」（mA）兩個變異，36 格守衛（`s4`、`s7`，含目標晚到、目標是效應）在 `OO_Q117_SHADOW=1` 下都與 v0.168.0 逐格相同、0 次 panic，定案版就是全收、不登記。

**校準**：v0.168.0 r1 錯 7／8（七個參照檔，常數對照不在其中），r2（29 格守衛，每次演化開 shadow）、r3（八種形的根）綠；參考 3／3。**變異**：不收參照（mC）擋 7 格；只收錨在根的參照（mK）擋 1 格；不收 `<<_.>>`（mE）存活——它只動這一形的成本，不動讀數。

**驗收**（交付 `d4cfd78`：`universe.rs` 與參考同 blob；受理 tools `dev` `4f2144c`）：探針 5 次 3／3；全樹 **361／3156／0**；警告 21 條同 v0.168.0；conformance **213／213**，shadow 下也是；Windows 0；紅線、IO 根同；`cand168` 與 v0.168.0 同時跑，`mcmp` 0、`tcmp` 兩行變快，第三行（呼叫鏈 `io [x]` N=250，37 → 52.6 秒）單獨兩極同時重量相同，是負載；讀數只差雜訊；`s4`、`s7` 在 shadow 下與 v0.168.0 逐格相同；四十份掃描只差 `q117` 的亂數根。shadow 下的全樹有 6 支成本探針失敗，v0.168.0 在 shadow 下是同一組——shadow 每次落地多做一次完整交會。

**值得記住的**：
1.  **Inbox 記的形比病窄**：`I-366` 記的是鏈，病在「值是裸參照的定義」。把參照寫在常數之前與之後量一次，就分出成本是工作集的大小、不是鏈長。
2.  **排除清單要逐項重問理由**：Q-117 把參照與 `_`、⊥、錨點、未落地的展開列在同一句；別的幾項各有理由，參照的那條（後寫的名字被先寫的值讀到）對存成它自己的參照不成立。
3.  **差分檢查本身有成本**：開 shadow 的全樹要在上一版上同樣開 shadow 才能分辨失敗是誰的。
4.  **並行量測流越多，`tcmp` 越會冒假慢列**：冒出來的慢列單獨兩極同時重量再判。

**記帳**：
*   Inbox `I-366` 結。新開 `I-371`（經 `_.` 讀一次就複製整個根）。`I-370` 留著。

## Q-170 — 路徑在原處讀（2026-12-10 開、2026-12-11 **受理**；`I-371`）

**起因**：v0.169.0 盤點建議的那張；用戶「開」。沒有裁定：D132 款（判定的成本是寫下的格數）、Q-117 款（寫一個座標的成本是那個座標）。

**偵察**（v0.169.0，`acc/q170/s1.py`；堆疊取樣 `gs.sh`）：比 `I-371` 記的寬，一次讀複製它經過的東西，不只根。三處：錨點（`_.`、`^.`、目前框）先把整個框複製成值；裸名字找到的座標值先複製再 `force_coord`；`predict_effect` 每層、每段各複製一次，重貼標籤與載入 staged 都走它。`r.k` 的複製先以為是 `I-044`，讀 `force_once` 後確認：強制一個沒有待展開展開的實心記錄是恆等（燃料與記憶只認 thunk），所以與錨點同一類，不拆卡。

**設計**（`q170-ref` `1e141b6` ＋ `4e82f99`，v0.169.0 之上；`lib.rs` +249／−24、`eval.rs` +13／−11）：`navigate_in_place` 從借用的記錄走一段路徑，往下只在不是交會節點時借用，走不下去就從停下的地方交給 `navigate_segments_from`；入口 `navigate_frame`（根、`^.`、目前框）與 `bare_record_in_place`；`predict_effect` 借用。差分檢查 `OO_Q170_SHADOW=1`／`=2` 改過兩次：Q-131 的引號、燃料為 1 的計量，兩種都是換順序就翻，所以不比。

**校準**：v0.169.0 r1 錯 8／13（八個目標，五個對照沒錯），r2（59 格守衛，每步開 shadow）、r3（八種檔的根）綠；參考 3／3。**變異**：17 個，擋 9 個（5 成本、4 語義）；存活 8 個先插樁數碰到的次數，依此補 13 格，擋下了 mM（最後一段不 `rebind_to_met`）與 mR（不擋 `%` 段）；剩下 8 個合起來全樹、conformance、守衛格仍綠，參考留著（工單 Q1）。

**驗收**（交付 `028aa65`：`lib.rs`、`eval.rs` 與參考同 blob；受理 tools `dev` `2373e12`）：探針 3 次 3／3；全樹 **362／3159／0**；警告 21 條同 v0.169.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand169` 與 v0.169.0 同時跑，`mcmp` 0、`tcmp` 六行都變快；`s2` 兩種順序、`s3` 與 v0.169.0 逐格相同；四十份掃描只差 `q117` 的亂數根。**探針外另量找到參考的漏**：路過一個還沒算出的記錄（巢狀 `o.r.k_i`、記錄框裡的兄弟）每讀一次仍付它的大小——N=2400 `o.r.k_i` 演化 10.9 秒（`r` 在根上 1.4），框裡的兄弟 N=4000 20 秒。內層的 `r` 是 thunk，在原處讀停在這一段，交給照舊強制：複製 thunk 連同 `Box<Expr>`、`thunk_cycle_id` 每次整段 `to_nlang`、記憶交回副本。工單 §0 寫了這一形，參考沒做到；用戶裁定照受理，另開 `I-372`。

**值得記住的**：
1.  **Inbox 記的形又比病窄**：`I-371` 記的是根，病在「一次讀複製它經過的東西」——錨點、裸名字的座標、標籤看路徑。偵察時把同一個大記錄放在根上、經名字、經 `_.`、經 `^.` 各量一次，三處才都露出來。
2.  **交付與參考同形 ⟹ 兩邊同漏，這次真的漏了**：探針與參考只量了根上的大記錄（已算成實心），巢狀與記錄框裡的（還是 thunk）走另一條路。成本格的大記錄要放在「還沒算出」的位置也量一次。
3.  **差分檢查讀兩次，第二次讀本身可能不同**：Q-131 的引號、燃料都是。判準是兩種順序都翻——翻就是第二次讀的事，不是新讀法的事。
4.  **存活變異先插樁再補格**：數每個存活變異改掉的條件在全樹碰到幾次，0 次的不必補，碰到的才補；這次補的 13 格擋下兩個。

**記帳**：
*   Inbox `I-371` 結。新開 `I-372`（路過一個還沒算出的記錄，每讀一次付它的大小）。`I-370`、`I-044` 留著。

## Q-171 — 路過的記錄不複製（2026-12-11 開、同日 **受理**；`I-372`）

**起因**：Q-170 驗收時在探針外量到，用戶裁定 Q-170 照受理、這一形另開 `I-372`；v0.170.0 盤點建議它；用戶「開」。沒有裁定：D132 款、Q-117 款、Q-170 工單 §0。

**偵察**（v0.170.0，`acc/q171/s6.py`；堆疊取樣 `acc/q170/gs.sh`，分類 `acc/q171/gcls.py`）：四千個讀者，巢狀 `o.r.k_i` 演化 28.1 秒、兩層 52.0、框裡的兄弟 16.4、經 `^.` 19.3；讀者不讀它 0.5–2.0。四份 O(N)：thunk 連同 `Box<Expr>` 複製（約 27%）、`thunk_cycle_id` 每次 `to_nlang`（約 31%）、記憶（`COORDS`、走訪記憶、`OBSERVED`）交回副本（約 16%）、丟掉副本（約 17%）。**反事實**：只做運算式那半（`Arc<Expr>` ＋雜湊快取）巢狀 4000 26.6 → 7.1 秒，只做記錄那半（`CowMap`）18.7 秒，都仍超線性；兩半一起 0.80 秒。按內容（展開、函式、私有、預設、參照、寫兩次）都線性；按位置帶抽取時一形不同——框裡帶效應的兄弟經裸名字讀每次**重新求值**整個記錄（不是複製），開 `I-373`。

**設計**（`q171-ref` `49a32fb` ＋只搬註解的 `9d2bb39`，v0.170.0 之上；9 個檔 +176／−79）：`CowMap(Arc<IndexMap<String, Value>>)` 包八張欄位表——`Clone` 共享、`Deref` 讀、`DerefMut` ＝ `Arc::make_mut`、serde `transparent`；`Value::Thunk` 的運算式 `Arc<Expr>`；`expr_text_digest` 以 `Arc::as_ptr` 為鍵、存 `Weak` 與 `sha256(to_nlang)`，滿 2^18 筆整張清；`thunk_cycle_id` 改餵雜湊（`thunk_cycle:v2`，只當行程內的鍵）；force memo 的 `expr_caid` 值不變、從快取取；`OBSERVED.written` 存 `Arc<Expr>`、先 `Arc::ptr_eq`。

**校準**：v0.170.0 r1 錯 6／10（六個目標，四個對照沒錯），r2（32 格守衛）、r3（六種檔的根）綠；參考 3／3。**變異**：9 個，擋 6 個（四個成本變異各擋 r1 六格；寫進共享表前不複製擋全部 48 格；在共享運算式上就地抹 span 探針看不見、全樹兩支既有探針擋下）；存活 3 個（force memo 鍵每次重印、`OBSERVED` 不先比指標、雜湊快取不驗 `Weak`），前兩個在量的形上沒有差別，第三個是位址重用的保險，參考留著（工單 Q2、Q3）。

**驗收**（交付 `4d530c4`：九個檔與參考逐位元組相同；受理 tools `dev` `6603b9c`）：探針 3 次 3／3；全樹 363／3161／1——失敗的是同儕測試 r13 的 `#peer_unreachable`（`I-340`），單獨 30／30；警告 21 條同 v0.170.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand170` 與 v0.170.0 同時跑，`mcmp` 47 行都變小、`tcmp` 49 行變快（另兩行：上一版中止沒有提交秒數、並行負載）；讀數差只有三格上一版失敗、這版跑完；Q-170 的 `s2`、`s3` 與 v0.169.0 逐格相同；本卡 `s6`、`s9` 與參考逐格同讀；四十份掃描只差 `q117` 的亂數根。

**值得記住的**：
1.  **兩半都要才回到線性**：共享運算式與共享記錄單獨做都只砍常數，因為每讀一次的四份成本裡任一份仍是 O(N)。反事實要把每一半單獨量，才知道「修好了」不是其中一半的功勞。
2.  **大記錄要放在「還沒算出」的位置量**：Q-170 的探針與參考只量了根上的（已算成實心），本卡的成本格放在記錄裡、框裡、兩層。
3.  **帶效應的形另走一條路**：同一個位置表加一個抽取，框裡經裸名字讀就從「複製」變成「重算」——內容與位置要交叉量，不只各自量。
4.  **位址快取的保險要說得出它保的是什麼**：`Weak` 檢查在探針裡永遠碰不到（不會放下那麼多運算式又重配），留著是因為沒有它，位址重用時會交回舊雜湊；工單讓交付方逐條答留或拿。

**記帳**：
*   Inbox `I-372` 結。新開 `I-373`（框裡帶效應的兄弟經裸名字讀，每讀一次重新求值）。`I-044` 加註（記錄共享了；清單與呼叫回傳的記錄仍是一份）；`I-340` 加註（`#peer_unreachable`）。`I-370` 留著。

## Q-172 — 呼叫造的東西不付參數的錢（2026-12-11 開、同日 **受理**；`I-374`）

**起因**：v0.171.0 盤點量到，更正了 Q-171 開卡時歸給 `I-044` 的「呼叫造的記錄仍平方」——參數換成小記錄、回傳同樣大，N=4000 0.19 秒，成本跟著參數；用戶「開」。沒有裁定：D132 款、Q-117 款。

**偵察**（v0.171.0，`acc/q172/s1.py`；堆疊取樣 `acc/q170/gs.sh`）：參數與回傳記錄各四千欄位，呼叫造的記錄演化 14.1 秒、提交 26.1；讀參數、經 `$`、在一層裡、展開參數（提交 46.3）、每個欄位是記錄（52.0）、`|>`、記錄裡的函式、轉交同形；回傳清單不受影響。成因：`Value::Thunk.context` 是 `Option<Box<Value>>`、`EvalContext.context_value` 是 `Option<Value>`——每造一個 thunk `clone().map(Box::new)`、強制時 `(**b).clone()`；`ComboVal` 的 `Clone` 重設 `cache_id`、`cycle_frame_id`，於是 `late_bottom` → `CellGraph::walk` 裡每個欄位 thunk 的 `thunk_cycle_id` 對參數做 `content_hash`（約 66%）、`cycle_frame_digest` 的 context 一臂再算一次（約 34%）。另兩形不同、不併：N 次呼叫各交同一個大參數（`I-375`，兩版都平方）；記錄 `|>` 記錄字面是交會（`I-376`）。

**設計**（`q172-ref` `ff50bc0`，v0.171.0 之上；7 個檔 +30／−31）：thunk 的 context 與 `context_value` 換成 `Option<Arc<Value>>`；套用時包一次（`dispatch.rs`、`eval.rs` 的 `bind_open_terms` 與 `|>`），造 thunk 只複製把手；`effective_context` 先取 thunk 自己的、沒有才取外層的；就地改寫三處走 `Arc::make_mut`（`materialize_effect_fields_in`、`mark_spans_unknown_in`、`hydrate_systems_in_value`），重造三處走 `Arc::unwrap_or_clone`（`solidify_effects`、`purify_effects`、`rekey_value`）；`store_codec` 讀回時包新的 `Arc`；serde `rc` 讓存下的位元組不變。**走過的路**：讓記錄的雜湊跟著副本走（`CowMap` 帶印記、記憶帶指紋、副本共享記憶格）想一併收 `I-375`，N=4000 只 120 → 76 秒、仍平方，放回去（`acc/q172/step12_value.patch`）。

**校準**：v0.171.0 r1 錯 9／14（九個目標，五個對照沒錯），r2（32 格守衛）、r3（九個根）綠；參考 3／3。**變異**：9 個，擋 6 個（三個成本變異各擋 r1 九格；強制時複製 context 只擋「每個欄位是記錄」那格；外層 `$` 蓋過 thunk 自己的、表的分支不帶 context 各擋 r2 一格；「每個欄位是記錄」與「帶自己 `$` 的配方」兩格是探針第二版為當時存活的變異加的）；存活 3 個：投影時直接寫共享的 context（兩處，插樁到達 179 次、多數正被共享，全樹與七格小例子看不出差別）、hydrate 時直接寫（全樹一次都沒到）。

**驗收**（交付 `bef2eb5`：七個檔與參考逐位元組相同；受理 tools `dev` `d6eba56`）：探針 3 次 3／3；全樹 364／3165／0；警告 21 條同 v0.171.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand171` 與 v0.171.0 同時跑，`mcmp` 0、`tcmp` 2 行變快；Q-170 的 `s2`、`s3` 與 v0.169.0 逐格相同；本卡 `s1` 十三形與參考逐格同讀；四十份掃描只差 `q117` 的亂數根。交付方 Q1：投影先 `clone` 再抹 span、寫 `%effect`，跳過 `make_mut` 就寫進呼叫還握著的參數，存下的位元組兩邊一樣——與程式碼相符；「之後沒有人讀它」沒有量到，三處 `make_mut` 留著。

**值得記住的**：
1.  **開卡的歸因要配「參數小」的對照**：Q-171 開卡時看到呼叫造的記錄仍平方就歸給 `I-044`（沒有結構共享），盤點換小參數才看出成本跟著參數走。一個成本跟著哪個量，要把每個量單獨縮小量一次。
2.  **成本變異要問「它在哪一形才付」**：強制時複製 context 在九個目標裡只有「每個欄位是記錄」那格看得見——其餘的欄位強制後不再回頭雜湊參數。
3.  **語義變異靠小例子找到那一形**：外層 `$` 蓋過 thunk 自己的，只在「帶自己 `$` 的配方在另一次呼叫之下被讀」才讀錯（14 對 13）；先寫小例子、再進探針。
4.  **共享之後的就地寫入要逐條說明誰看得到**：存活的兩個寫入變異，交付方說得出寫到哪裡、存下的為什麼一樣，卻說不出之後有沒有人讀——留著保險，記為存活。

**記帳**：
*   Inbox `I-374` 結。新開 `I-375`（N 次呼叫各付參數大小）、`I-376`（記錄 `|>` 記錄字面讀 `#blur`）。`I-044` 加註（呼叫造的記錄那半由 Q-172 收掉；本列只留清單）。

## Q-173 — 和 `_` 交會的欄位不花燃料（2026-12-11 開、2026-12-12 **受理**；`I-377`；裁定 D138）

**起因**：v0.172.0 盤點量到 `I-376` 的 `#blur` 不是 `|>` 的事——同樣兩個記錄用 `&` 交會也在 N=1000 讀視界，開 `I-377`；用戶「開」。開卡偵察發現 `I-377` 就是 Q-120 留下的成本模型（`I-074`、`I-006`），盤點開列時沒有 grep，於是請用戶裁定（D138）。

**偵察**（v0.172.0，插樁 `acc/q173/dbg1.py`、`trace1.py`；格子 `s1.py`）：`unify_internal` 每次呼叫扣 `ORTHOGONAL_MERGE`（5）；`unify_combo_inner` 的 `merge_axis` 對聯集的每個鍵都呼叫它，一邊沒寫的鍵另一邊是 `Value::Top`。一千對一千 2001 次 = 10009，燃料用完；哪一欄拿到 `#blur` 看燃料在哪一步用完，所以隨大小與次序變。

**設計**（`q173-ref` `68ac6b3`，`unify.rs` +16／−1）：計費前看兩邊，`is_written_top`——`Value::Top`、原子 `_`、運算式就是字面 `_` 的 thunk（欄位明寫 `k: _`，還沒強制）——任一邊是就不扣。**走過的路**：只看 `Value::Top` 漏了明寫的 `k: _`（thunk），加第三臂；讓兩邊都寫的欄位等到被讀才合併（`pending_meet`），全樹 57 支失敗，記在 `I-074`。

**預先修訂的既有探針**（tools `dev` `b62042c`）：Q-120 g1 三格（計費的交會改同鍵、聯集那格讀 `3999 | _`、別名兩邊 `3999`）；Q-121 的燃料工具改成一千個元素的清單 `|>` 函式（同鍵交會會讓那支探針 7.8 → 209 秒）；Q-130 g1 九顆深度視界的根。

**校準**：v0.172.0 r1 錯 13／16（正好十三個目標），r3 錯 1／10（兩個字面那顆），r2（17 格守衛）綠；參考 3／3。**變異**：7 個擋 6 個；mD（兩個相同的值也免費）第一版存活，插樁碰到 17.8 萬次但沒有一格走到視界，第二版加兩格清單守衛擋下；mH（不認原子 `_`）存活，交付方 Q2 說明：原子 `_` 以 `Value::Top` 重進，多扣的是每次交會一個常數 5。

**驗收**（交付 `12feaa7`：`unify.rs` 與參考逐位元組相同；受理 tools `dev` `37fa66e`）：探針 3 次 3／3；全樹 365／3168／0；警告 21 條同 v0.172.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand172` 與 v0.172.0 同時跑，`mcmp` 0、`tcmp` 0，讀數只兩格改答值；本卡 `s1` 與參考逐格同讀；四十份掃描只差 `q117` 的亂數根。交付方 Q3：剝掉 `fuel_remaining` 之後兩版存檔逐位元組相同（剩下的燃料 7831 對 8466）。

**值得記住的**：
1.  **開 Inbox 列前 grep 既有的列與被釘的探針**：`I-377` 重複了 `I-074`、`I-006`，Q-120 g1 還釘著相反的讀數；開卡偵察才發現，差點把裁定當成「實作的鍋」直接改。
2.  **存下的視界帶剩下的燃料**：任何計費改動都會動存了視界的根，讀數與 `%caid` 不變。改計費的卡要預先列出哪些根會動。
3.  **守衛要真的走到它守的那條路**：mD 在全樹碰到 17.8 萬次，沒有一格碰到視界就看不見。
4.  **工具換了要量秒數**：同鍵交會造燃料視界會讓 Q-121 探針慢 27 倍；換成清單 `|>` 函式。

**記帳**：
*   Inbox `I-377` 結。`I-376` 加註（讀數那一半好了，成本仍在）；`I-074`、`I-006` 加註。`I-378`（兩張計費表不一致）開卡時新開。裁定 D138 進 STATUS；`REAL_01` §9.1 加款。

## Q-174 — 選分支照寫下的模式（2026-12-12 開、2026-12-12 **受理**；`I-004` 併 `I-180`、`I-117`）

**起因**：v0.173.0 盤點，用戶調整步調（先找痛點：使用者易撞、違反規格、待裁但影響廣；效能擺後）。痛點格子（`acc/inv173/pain.py`、`pain2.py`）把三列排在最前：都是一張表（箭頭的模式、`? :` 也是表）沒照寫下的模式選分支，而且靜默讀錯；規格三處都寫了該怎麼答（`SPEC_06` §1.5、`SPEC_07` §1.2、`SYNTAX_12` §3 #3），不須裁定。用戶「開」。

**偵察**（v0.173.0，`acc/q174/s1.py`；讀碼）：
*   `dispatch.rs` `filter_minimal_branches` 以 `unify_unmetered(p_i, p_j) == p_i` 判誰比較特定；模式只淺層強制，記錄模式的欄位是 thunk，交會的結果是值，`==` 永遠不等，沒有一支記錄模式被篩掉。原子模式對；寫進倉的記錄表存下時已強制，也對——錯的只有就地求值。
*   `@{` 是一個詞元，`x @{ 4.. }` 剖析成 `Apply(x, AnonSet(4..))`；解釋器只認 `TypeAnnotation`。
*   `eval.rs` 三元那一臂：`#true`／`#false`／⊥ 之外一律 `Value::Top`。

**設計**（`q174-ref` `8764803`，`eval.rs`、`dispatch.rs` +66／−12）：`annotation_of_param` 在箭頭左手邊把「綁定名或 `_`，施用到 `AnonSet`」讀成型別註記；`is_settled_non_bool`（原子、清單）的條件答 `_|_ #conflict`；篩選先 `force_recursive` 模式與交會，去掉 ⊥ 的纖維再比（與 `LatticeEq` 同法）。**走過的路**：第一版只強制模式、不強制交會（`oo-ref1`）；第二版兩邊都強制。**沒有乙的兩處**：剖析器不動（Q-108 釘了存下的文字 `g @{ 1..#_ }`，讀回是施用）；條件還不是值的留 `_`（答 ⊥ 會把 ⊥ 存進提交，`I-170` 表分派那一半）。

**預先修訂的既有探針**（tools `dev` `039d8a3`）：Q-112 g1 的 `(#true | 5) ? 1 : 2` ⟹ `_` 改為 `(#true | { a: 1 }) ? 1 : 2` ⟹ `_`，仍守「`_` 的那支吸收」。

**探針**（`039d8a3`，第二版 `68dcf61`，blob `9d0a7a7`）：r1 33 格加 6 個檔；r2 29 格加 12 個檔（另一半，含四個寫進倉的記錄表、Q-108 的文字）；r3 18 顆根；r4 14 對模式——表選的分支就是 `(A & B) = A` 說比較特定的那支，兩種寫的次序。第二版加了旁邊有兄弟 `x: 100` 的 `x @{ 4.. }`（根 `09d72fb73beb9dd1`，與 `x @(4..)` 同）。**校準**：v0.173.0 r1 錯 39／39、r2 綠、r3 錯 6／18、r4 錯 9／14；參考 4／4。**變異**：12 個擋 8 個；存活 mF（`x @{ }` 的 `x` 不算綁定名：讀數與根都看不出，連有兄弟 `x: 100` 也一樣）、mI（不強制交會：插樁全樹 18 次前後不同，都是互不可比、交會是 ⊥）、mJ、mK（全樹 0 次遇到兩支值相同、寫法不同的模式——分支名在篩選前就合併同寫法的，那是 `I-380`）。

**驗收**（交付 `5f1377e`：兩個檔與參考逐位元組相同；受理 tools `dev` `ab70322`）：探針 3 次 4／4，Q-112 8／8；全樹 366／3172／0；警告 21 條同 v0.173.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand173` 與 v0.173.0 同時跑，`mcmp` 0、`tcmp` 0、沒有一格改讀數；本卡 `s1` 與參考逐格同讀；四十份掃描兩格改讀（都是 `I-180`）。交付方 shadow 全樹 1 支失敗（`a_commit_works_each_cell_once` g1 呼叫造的記錄鏈）：驗收方在交付與 v0.173.0 各開 shadow 跑那一檔，兩邊同一格失敗、同一顆根——上一版就有。

**值得記住的**：
1.  **兩種錯在同一張表上**：在原處求值錯、寫進倉就對（存下時已強制）。只量一條路會以為沒事或以為全壞；探針 r2 釘了倉裡的四形。
2.  **剖析器的缺口不一定在剖析器修**：倉存的是印出的文字，改剖析會讓舊倉讀回變意思；在讀的那一處認形，舊文字讀回不變。
3.  **「答 ⊥」要看它會不會被存下**：條件還不是值的答 ⊥，提交就把 ⊥ 存進根，名字補上也回不來——所以那一半沒有乙。
4.  **在 `*-verify` 跑 `cargo test` 會把標籤建置重建成 `+`**：校準放探針副本之後要拿掉、`touch crates/oo/build.rs`、重建，驗 `--version`。

**記帳**：
*   Inbox `I-004`、`I-117`、`I-180` 結。`I-379`、`I-380` 開卡時新開，仍開。`SPEC_07` §1.2 邊界款改記已兌現。

## Q-175 — 區間的端點寫在括號裡，具名拒絕（2026-12-12 開、2026-12-12 **受理**；`I-099`；裁定 D139）

**起因**：v0.174.0 盤點的痛點格子（`acc/inv174/r99.py`）發現 `I-099` 比列上寫的寬：區間的任一端寫在括號裡都是 `_|_ #conflict`，寫在模式裡還讓表靜默落到 `_:`。成因在規格的文法（`range_bound = { atom | path }`），所以先請用戶裁：甲（界可以是括號裡的算式）或乙（文法不動、大聲拒絕）。用戶「乙，開」⟹ D139。

**偵察**（v0.174.0，`acc/q175/s1.py`、`grep_paren_range.py`；讀碼）：
*   `(3) .. 7` 剖成並列的 `(3)` 與 `..7`，`n .. (n + 4)` 剖成 `n..` 施用到 `(n + 4)`；原子或區間被施用答 `#conflict`。
*   `paren_expr` 交回裡面的運算式，樹上不留括號——求值時分不出 `(3) .. 7` 與 `3 (..7)`；在求值時給 `%cause`，表照樣落到 `_:`。所以在剖析時拒絕。
*   印表機把區間兩端都寫出、以 `.` 開頭的引數加括號：印出的文字沒有被拒的形狀。grep 規格、conformance、tools 287 個 `.n` 檔、網站：沒有人這樣寫。
*   **會弄壞的**：`(f) ..7`（`f` 是函式）。選乙時驗收方寫了「什麼都不弄壞」，開卡偵察才找到這一條，開卡報告裡寫明。

**設計**（`q175-ref` `ad62bcd`，`crates/parser/src/lib.rs` +34）：`Rule::apply_expr` 在把相鄰運算元折成 `Apply` 之前，逐對呼叫 `parenthesized_range_bound`：左邊原文以 `)` 結尾且右邊以 `..`（不是 `...`）開頭，或左邊以 `..`（不是 `...`）結尾且右邊以 `(` 開頭，回剖析錯誤 `range bound in parentheses at <行>:<列>: …`。第一版右邊只 `trim_start`（`oo-ref1`），第二版兩端 `trim`。

**探針**（`3716a35`，blob `fcf54af`）：r1 22 格加 5 個檔（目標，含 `(f) ..7`、表鍵、先提交再被拒）；r2 31 格加 9 個檔（另一半，含存下的配方再演化讀回、Q-108 的文字）；r3 14 顆根。**校準**：v0.174.0 r1 錯 27／27、r2 綠、r3 錯 5／14；參考 3／3。**變異**：7 個擋 5 個；mC、mD（`...` 的兩個守衛）照文法走不到——`field_start` 含 `...`，展開不會是並列施用的下一個運算元；完整運算元的原文不以 `...` 結尾。

**驗收**（交付 `e7bfddb`：`lib.rs` 與參考逐位元組相同；受理 tools `dev` `068a8c8`）：探針 3 次 3／3；全樹 367／3175／0；三支成本探針 19.60／13.82／13.53 秒；警告 21 條同 v0.174.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand174` 與 v0.174.0 同時跑，`mcmp` 0、`tcmp` 0、沒有一格改讀數；本卡 `s1` 與參考逐格同讀；四十份掃描只差亂數根。交付方 §8.3 提的兩處吞剖析錯誤（`land_root_spreads`、`oodp` `parse_request`）驗收方讀碼：前者存的是路徑拼法，後者是既有的文字粒度，都不開列。

**值得記住的**：
1.  **「什麼都不弄壞」要等機制選定才寫得出來**：選項寫在機制之前，`(f) ..7` 是開卡選了「剖析時、看原文」之後才看得到的代價。
2.  **括號不在樹上時，要在剖析時判**：求值時給 cause 擋不住表落到 `_:`——⊥ 的模式照格論本來就落下去。
3.  **倉存印出的文字，剖析器改動前先問印表機**：兩端都寫、引數加括號，這兩條讓拒絕不會碰到舊倉。

**記帳**：
*   Inbox `I-099` 結。`I-381`（Q-174 帶進來的燃料退步）仍開，是下一件事。D139 記進 `STATUS`；`SYNTAX_04` §1 註與 §4 #5、`SPEC_14` §2.4 註。

## Q-176 — 一張表判誰比較細不花燃料（2026-12-13 開、2026-12-13 **受理**；`I-381`）

**起因**：v0.175.0 盤點重量 `I-381`（Q-174 帶進來的退步）。依痛點優先，它是使用者會撞到的錯值，而且是退步。修法只是兌現 Q-119 已寫的不變式（誰比較細是表自己的簿記，不花燃料；D113），沒有甲／乙，不請用戶裁。

**偵察**（v0.173.0／v0.174.0／v0.175.0，`acc/q176/s1.py`、`s3.py`、`s4.py`）：
*   比列上更糟：300 支原子區間提交後讀 `293 | … | 299`，**錯值的聯集，沒有視界**；5 支模式各帶 300 個引數沒帶的欄位，就地讀 `3 | 4`，也沒有 `#blur`。
*   成因：`filter_minimal_branches` 用 `force_recursive` 強制每支模式（N 次）與每一對的交會（N² 次），扣讀數的燃料，連原子也扣。燃料用完，強制交回 `#blur`；`#blur` 不比任何一支細，那幾支留下當「最細」，本體聯集。**反事實 mC**（保留扣燃料、多加「強制成 `#blur` 就整張表答視界」）：每個目標讀純的 `#blur #fuel_exhausted`，沒有錯值——成因成立。
*   旁量：`~%Config.fuel` 寫在宇宙裡，提交照它算，`oo eval` 讀數不照它（新列 `I-382`）。所以探針不用燃料預算當格子，改用同時匹配的支數。

**設計**（`q176-ref` `80bfe03`，`crates/interpreter/src/dispatch.rs` +5／−2）：兩處 `force_recursive` 換成既有的簿記走訪 `force_each_cell`（Q-120 的 `CELL_BUDGET`：每格把讀數的燃料換成自己的 `fuel_budget`，走完換回）。第一版另在篩選裡把強制出的視界交回整張表，量不到走得到的格（模式頂層的視界在 Q-119 的測試就停了），第二版拿掉。

**探針**（`9d93af7`，blob `9bb1a49`）：r1 11 格就地、r2 5 格提交後從根讀、r3 3 格讀數寫成欄位提交（讀數與根），g1 17 格、g2 5 顆根是另一半（含 2000 支就地仍 `#blur #fuel_exhausted`：測試本身照常花燃料）。**校準**：v0.175.0 r1 錯 11／11、r2 4／5、r3 2／3、g 綠；參考 5／5。**變異**：5 個擋 4 個；mD（交會不再強制）存活。

**驗收**（交付 `c93f587`：`dispatch.rs` 與參考同一個 blob；受理 tools `dev` `d684308`）：探針 3 次 3／3；全樹 368／3180／0；三支成本探針 19.60／13.67／13.59 秒；警告 21 條同 v0.175.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand175` 與 v0.175.0 同時跑，`mcmp` 0，讀數只有 300 支記錄模式表改讀 `299`；`tcmp` 1 行（`I-370` 配方鏈，不經篩選）兩版交替各 5 次相同，判雜訊、原因未查；本卡 `s1` 與參考逐格同讀；四十份掃描只差亂數根。**mD 由驗收方插樁**（交付方沒做）：全樹、`cand175`、`s1` 共約 650 萬對，交會強制前後不同 0 次；交付方選保留，同意。

**值得記住的**：
1.  **一個 `#blur` 被當成「不比誰細」，就從視界變成錯值**：簿記若花讀數的燃料，耗盡的樣子不是視界，是靜默的錯答。D113 那條「比較不花燃料」守的就是這個。
2.  **插樁要比變異真正會比的值**：Q-174 對同一件事（mI）記「18 次不同」，比的是帶纖維的原樣交會；這次比 mD 會比的去纖維交會，0 次。
3.  **工單引用校準結果要從紀錄貼**：工單 Q4 寫 r3「前兩格」錯，校準紀錄是第一、三格；交付方照實量才抓到。

**記帳**：
*   Inbox `I-381` 結。新列 `I-382`（`~%Config.fuel` 提交與讀數不一致）仍開。沒有新裁定，規格不改。

## Q-177 — 記錄裡的函式不擋之後的讀者（2026-12-13 開、2026-12-13 **受理**；`I-126`）

**起因**：v0.176.0 盤點重量 `I-126`。依痛點優先，它是使用者會撞到的拒絕（設定記錄裡放函式、之後加欄位就撞上），而且違反 `SPEC_10` §2.3.1 Q-105 款。修法只是兌現已寫的兩款，沒有甲／乙，不請用戶裁。

**偵察**（v0.176.0，`acc/q177/s1.py`–`s4.py`；插樁 `dbg.py`）：
*   比列上寬：任何一種箭頭（tuple、`x @int`、`x @{ 4.. }`、`/f`、回傳箭頭、讀根名）、任何一種讀者（點號、呼叫、清單、讀根名、三次提交）都拒；三筆「記錄、函式、讀者」連寫成一個檔都拒。其餘只拒「先提交再寫」那種分法。
*   成因：提交後 HEAD 裡的箭頭閉包是 `%closure: { 0: {} }`——框留著、什麼都沒捕獲。`meet_coordinate` 問 `answer_syntax`：印表機印內部編碼，讀回不同 ⟹ `None`；`holds_call_names` 只要 `%closure` 有一格就算 ⟹ `cannot_keep`。
*   兩個只讓它收下的原型不取：P1（`holds_call_names` 不算空框）、P2（只在收下記錄那一處不算）——讀數對，但「每筆都提交」存合併後的答案，根與寫成一檔不同，不合 Q-105 款。
*   旁量：帶效應的箭頭也拒，成因不同（倉讀回多三層 `%effect`），新列 `I-383`。

**設計**（`q177-ref` `543c83e`，`crates/interpreter/src/unify.rs` +93）：`answer_syntax` 多試一種印法，把值裡每個框什麼都沒捕獲的箭頭換成它寫下的語法；收不收仍由「讀回、強制、比雜湊」決定。

**探針**（`b3e3988` 加修正 `2192e56`，blob `0032595`）：r1 18 形 × 三種分法 + 同根（72 個檢查）、r2 v0.93.0 的倉 4 格、g1 17 形三種分法、g2 相撞與 `r` 與帶效應的箭頭 10 格、g3 五顆根、g4 成本 2 格。同一個探針提交把 Q-146 探針 r3 的 `api`、`s` 兩格移出（它們釘著本卡的缺陷）。**校準**：v0.176.0 r1 錯 38／72、r2 4／4、g4 2／2，g1–g3 綠；參考 6／6。**變異**：8 個擋 7 個；mD（拿掉框的檢查）存活。修正提交改的是 g2 一格的期望值：填值時抄的紀錄還帶著一段已刪掉的「`Nothing to commit` 算 0」轉換。

**驗收**（交付 `cd69189`：`unify.rs` 與參考同一個 blob；受理 tools `dev` `f9a7a74`）：探針 3 次 3／3；Q-146 探針 4／4；全樹 369／3186／0；三支成本探針 20.01／13.80／13.55 秒；警告 21 條同 v0.176.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`cand176` 與 v0.176.0 同時跑，`mcmp` 0、`tcmp` 0，讀數沒有一格不同；偵察格與參考逐格同讀；四十份掃描只差 nondet 根。**Q2 驗收方重量**：全樹兩道都擋 247、只有框擋 1，與交付方同；那 1 次交付方沒指名，是 `lexical_completion` 的 `red_cocoon_morphism`（繭裡讀繭兄弟的箭頭），同形放進提交的記錄兩版都收、同根——檢查只是保守。mD 跑全樹 1 紅是伺服器線路測試，重跑 5 次都綠，判不穩。保留檢查，同意。

**值得記住的**：
1.  **「框還在」不等於「綁了東西」**：為了 `^` 的層位留下的空框，被當成呼叫造函式的證據。判斷「印不印得回去」要看框裡捕獲了什麼，最終仍以讀回比雜湊為準。
2.  **只讓它收下的修法會造出第二顆根**：P1、P2 讀數都對，但存的是合併後的答案，根與寫成一檔不同。Q-105 款要的是同一個宇宙，不只同讀數——驗收格要同時斷言根。
3.  **交付方給次數時要追到是哪一格**：「只有框擋 1 次」沒指名；追到之後才能判它是使用者撞得到的拒絕還是只是保守。

**記帳**：
*   Inbox `I-126` 結。新列 `I-383`（帶效應的箭頭）、`I-384`（tuple 參數元素帶型別讀 `_`）仍開。沒有新裁定，規格不改。

## Q-178 — 混了別的東西的參數具名拒絕（2026-12-14 開、2026-12-14 **受理**；`I-384`；裁定 D140）

**起因**：v0.177.0 盤點重量 `I-384`（Q-177 交付方順帶記下）。依痛點優先：帶型別的多參數函式是常見寫法，靜默讀 `_` 比大聲拒絕更難察覺。規格沒寫元素帶型別怎麼讀，有甲（照組合讀）／乙（具名拒絕）兩條路，請用戶裁：D140 選乙、射程整類。

**偵察**（v0.177.0，`acc/q178/s1.py`、`corpus.py`；AST 傾印 `astdump.rs`）：
*   比列上寬：tuple 或並列參數裡點了名又混了型別、模式、字面、`_`、巢狀 tuple、帶前綴的路徑，左手邊整個被當成一個模式求值，名字沒綁、型別沒作用，靜默讀 `_`；`(/f x -> x) 1` 交回箭頭。
*   成因：`fold_multiparam`（G2-M）只摺全是裸名字的並列；`%params`（G5）只包全是裸名字的 tuple；2026-07-12 把其他形狀寫為「寧漏勿誤」。AST 乾淨，讀或拒都做得到。
*   規格、conformance、網站、測試與範例裡沒有人這樣寫（3772 個 `->`）。

**設計**（`q178-ref` `3a8c9ff`，parser +99、`store_codec.rs` +2／−1、`unify.rs` +4／−4）：剖析器在 `->` 左手邊拒混合參數；`parse_stored_expr` 以執行緒區域旗標跳過這道檢查，倉的解碼與 `unify.rs` 四處重剖析改走它。參考演進三版：第一版只在剖析器拒，v0.177.0 寫的倉整個 `#object_undecodable`；第二版改倉的解碼，之後寫讀者仍拒 `#conflict at c`（`unify.rs` 印回再讀用的是人寫的入口）；第三版四處也改。探針補 r4 與 fixture 守這件事。

**探針**（`aabf3da` 加 r4 `2e4fb64`，blob `e9c1b3a`；fixture `v177_mixed_parameters_repo`，v0.177.0 標籤建置寫的倉）：r1 混合參數 38 格就地 + 7 個檔；r2 另一半 30 格 + 9 個檔；r3 16 顆根；r4 舊倉照讀、再寫、之後寫讀者。**校準**：v0.177.0 r1 錯 45／45、r3 錯 7／16，r2、r4 綠；參考 4／4。**變異**：12 個擋 11 個；mI（`parse_expr` 第二臂的摺疊檢查）存活——文法裡 `->` 只在 `morphism_expr`，那一臂走不到（工單 Q2，交付方確認）。

**驗收**（交付 `ec51f93`：三個原始碼檔與參考同一組 blob；受理 tools `dev` `25fe4d3`）：探針 4／4；全樹 370／3190／0；三支成本探針 19.51／13.75／13.51 秒；警告 21 條同 v0.177.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`s1`–`s3` 與參考逐格相同；`cand177`（開卡時參考與 v0.177.0 同時跑）`mcmp` 0、`tcmp` 0，讀數只有 `I-384` 三格改為具名拒絕。**探針外另量**：剖析入口全數分類，引擎寫的文字只有倉的解碼與 `unify.rs` 四處（OODP `%ad` 只收字面）；12 種仍合法的箭頭經 `eval`／`fmt`／讀倉印出再貼回都照收（`x1.py`）；交付方 Q5 的讀數漂移只在舊文字上（`x2.py`）。
受理時在交付建置上跑了四十份掃描（`acc/acc178`，交付 `ec51f93` 建置，對 `acc177` 去掉計時逐行比）：`q117/outside` 兩格是 nondet 效應的根，每次都不同（歷次皆然）；`q118/outside` 的 `function fields` N=8000 這一輪 109 秒跑完（之前八版都在 120 秒限時被砍），v0.177.0 與交付建置同時重跑都在 120 秒被砍、其餘讀數相同（`q118cf.sh`）——是卡在限時邊緣的格子，不是本卡的變化；其餘逐行相同。

**值得記住的**：
1.  **只在剖析器拒的裁定，會連較早引擎存下的文字一起拒**：倉把箭頭本體存成文字、讀回時重剖析。裁定寫的是「人寫的文字」，機制要分兩個入口；選項裡沒寫到這條，開卡時才量到。
2.  **修好倉的解碼還不夠**：`unify.rs` 判「印不印得回去」時也會重剖析印出的文字——第二版讀得回來，之後寫讀者仍拒。凡是引擎讀自己寫的文字的地方，都要逐一找出來。
3.  **錯誤訊息引的章節要真的有那段字**：開卡節寫「`SYNTAX_11` §2 #4」，實際是 §4 #4；引擎訊息引 §2——收尾在 §2 寫成新的一款。

**記帳**：
*   Inbox `I-384` 結。D140 落地。沒有新列。

## Q-179 — 帶效應的箭頭在記錄裡，不擋之後的讀者（2026-12-14 開、2026-12-14 **受理**；`I-383`，與同一類的 `I-017`）

**起因**：v0.178.0 盤點重量 `I-383`（Q-177 偵察旁量）。依痛點優先：設定記錄裡放一支讀環境的函式，之後加任何讀兄弟的欄位就被拒；違反 `SPEC_10` §2.3.1 Q-105 款。不須裁。

**偵察**（v0.178.0，`acc/q179/s1.py` 各形三種分法、`s2.py` 根上的效應、`s3.py` `I-017` 各形；插樁 `dbg.py`）：
*   列上的形：記錄裡直接放帶效應的箭頭（讀環境、寫檔、抽亂數、帶型別、旁邊另有純箭頭），提交後寫讀兄弟的欄位：`#conflict at c`；一個檔、演化兩次收、同根。箭頭在清單、深兩層、表的一列等另一半今天就收。
*   成因三層：O61 把傳染的效應寫成雜湊裡的 `%effect` 欄位，倉讀回的值帶欄位、現算的沒有，第三種印法比記憶體雜湊而拒；只改比較，讀數多 `#io`、根不同——印法帶出倉寫的欄位、配方 thunk 繼承已提交答案的效應槽、根上的效應只做聯集（`replace_merge` 的註解「does not taint CAID」寫在 O61 之前）。最後一層就是 `I-017`，併進射程。
*   `I-342`、`I-330` 走 Q-146 的 held，另一條路。

**設計**（`q179-ref` `d56df5a`，`unify.rs` +34／−3、`universe.rs` +40、`store_codec.rs` +1／−1）：第三種印法去掉重述槽的 `%effect`、比倉投影；配方槽只取還是原始碼的邊；提交時根上的標記只在現在的座標帶著或有人寫下時留下，只拿掉、不新增。原型走過十版：P5 會新增標記，弄壞 `...~%Math` 第一次提交的根；P6 修不到同一個 session 的 pin；P8～P10 三種方式都修不到 `y -> g y`（拆為 `I-386`）。

**探針**（`fe5e3fe`，blob `7a9d8c1`）：r1 10 形 × 三種分法 + 同根；r3 pin 4 形 × 讀數與根；r2 另一半 14 形（根釘 v0.178.0）；g1 相撞；g2 7 顆單筆的根（含 `...~%Math`）；g3 成本。**校準**：v0.178.0 r1 錯 20／40、r3 8／8、g3 2／2，r2、g1、g2 綠；參考 6／6。**變異**：8 個擋 8 個（第一輪 mB、mC 存活——那兩處改了不影響任何讀數，參考退回；「根規則新增標記」靠 `...~%Math` 那格擋）。

**驗收**（交付 `d06041b`：三個原始碼檔與參考同一組 blob；受理 tools `dev` `396ff33`）：探針 6／6（g3 5.92／6.85 秒、7.65／4.00 秒）；全樹 371／3196／0；三支成本探針 19.69／13.72／13.53 秒；警告 21 條同 v0.178.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`s2`、`s3` 與參考逐格相同，`s1` 只差抽亂數那格的根與一個新提交位址的拼法；`cand178`（開卡時參考與 v0.178.0 同時跑）`mcmp` 0、`tcmp` 0，讀數只有 `I-383` 一格、`I-017` 三格改變。交付方 Q4 指出 `I-386` 的 `#io` 來自提交時 `predict_effect` 從 `ctx.root` 讀 `g` 的槽（讀碼，未插樁）。
受理時在交付建置上跑了四十份掃描（`acc/acc179`，交付 `d06041b` 建置，對 `acc178` 去掉計時逐行比）：只有 `q117/outside` 兩格是 nondet 效應的根，每次都不同（歷次皆然）；其餘逐行相同（`q118/outside` 的 `function fields` N=8000 這一輪也在限時內跑完，與 `acc178` 同）。

**值得記住的**：
1.  **O61 之後，記憶體裡的雜湊與倉投影的雜湊是兩回事**：凡是「讀回後比雜湊」的地方都要問比的是哪一個；寫在 O61 之前、說某件事「不影響 CAID」的註解要重讀。
2.  **修根上的標記，規則只准拿掉**：P5 允許新增，`...~%Math` 第一次提交的根就變了；守衛要含單筆寫入的根。
3.  **原型的格子差分要對著 want 欄看，不只對上一版**：`y -> g y` 從 P4b 起一直拒，逐版差分沒有變化就沒看到，校準時才抓到、拆成 `I-386`。
4.  **存活的變異先問那段程式碼改不改讀數**：mB、mC 存活是因為那兩處不改任何讀數，答案是從參考拿掉，不是補探針。

**記帳**：
*   Inbox `I-383`、`I-017` 結。沒有新裁定。開卡時新開 `I-385`、`I-386`。

## Q-180 — 讀根上名字的箭頭在記錄裡，不擋之後的讀者（2026-12-14 開、2026-12-14 **受理**；`I-386`）

**起因**：v0.179.0 盤點重量 `I-386`（Q-179 偵察）。依痛點優先：設定記錄裡的函式呼叫根上的工具函式，之後加任何讀兄弟的欄位就被拒；違反 `SPEC_10` §2.3.1 Q-105 款。不須裁。

**偵察**（v0.179.0，`acc/q180/s1.py`～`s6.py`；插樁 `dbg.py`～`dbg3.py`）：
*   比列上寬：讀根上的效應值、`_.g`、兩層根函式、管線、回傳 `g` 同一類；讀者之前先 status、同 session 演化兩次、pin 也拒；同一個記錄原樣再寫一次做出新提交、根移動。
*   成因：箭頭的標記由 `predict_effect` 從 body 預測，`g` 從根讀到；提交那次交會有座位（Q-151 `unify_universe_in_write`），標 `#io`；R-2 檢查、`bottoms_as_read`、`pin_commit_merge` 三次交會沒有座位，讀回時在空的根裡預測成純的，不等，拒。再寫一次：交會強制新寫入的欄位用自己的空 `ctx`，建成純的箭頭，和存著的交會成兩支 body。

**設計**（`q180-ref` `8507e85`，`eval.rs` +14、`universe.rs` +5／−3）：三次交會給座位；`predict_effect` 的 `Path` 在 `ctx` 找不到名字時到座位裡找，只預測不求值。原型走過九版：P1～P3 讓這種箭頭存配方，修得最廣，但改了效應做的次數（26 紅）；P7 讓交會的 `ctx` 看得到根，演化時真的做效應（7 紅）；P8 合併只差標記的 body，根仍動。第一版參考另補六處交會，變異存活（不改讀數），退回。

**探針**（`1c32b36` 加 `21e3eba`，blob `f23eca0`）：r1 12 形 × 三種分法 + 同根；r2 其他交會 7 形 + 同一個記錄再寫一次；r3 另一半 9 形（根釘 v0.179.0）；g1 相撞與三個鄰居；g2 7 顆單筆的根；g3 成本。**校準**：v0.179.0 r1 錯 24／48、r2 15／15、g3 2／2，r3、g1、g2 綠；參考 6／6。校準中把「同一個記錄再寫一次」從 g1 移到 r2（它在極點會動根，屬於本類）。**變異**：第二輪 4 個擋 4 個。

**驗收**（交付 `7c5ffd3`：兩個原始碼檔與參考同一組 blob；受理 tools `dev` `6fc9c8c`）：探針 6／6（g3 5.82／6.68 秒、7.62／4.01 秒）；全樹 372／3202／0；三支成本探針 19.68／13.69／13.55 秒；警告 21 條同 v0.179.0；conformance **213／213**，`=1`、`=2` 下也是；Windows 0；紅線、IO 根同；`s1`～`s6` 與參考逐格相同；`cand179`（開卡時參考與 v0.179.0 同時跑）`mcmp` 0、`tcmp` 0，讀數只有 `I-386` 一格改變。探針外另量交付方指出沒有座位的 `evolve_pattern_field`（`s7.py`、`s9.py`）：本類沒有從那處漏出；旁量到效應內容之後寫模式欄位分組不同根，與名字無關，開 `I-390`。
受理後在交付建置上跑了四十份掃描（`acc/acc180`，交付 `7c5ffd3` 建置，對 `acc179` 去掉計時逐行比）：只有 `q117/outside` 兩格是 nondet 效應的根，每次都不同（歷次皆然）；其餘逐行相同（`q118/outside` 的 `function fields` N=8000 這一輪也在限時內跑完，與 `acc179` 同）。

**值得記住的**：
1.  **預測出來的標記要在同一個宇宙裡預測**：存下時看得到根、讀回時看不到，同一支箭頭兩個標記。凡是「讀回後再預測一次再比」的地方，都要問兩次預測的環境是不是同一個。
2.  **修法改了效應做的次數就不是同一個修法**：存配方（P2／P3）修得最廣，但盤點的效應次數變了；效應次數是看得見的行為，要列進守衛。
3.  **校準時紅在錯的理由上，要先問那格屬不屬於本類**：「同一個記錄再寫一次」放在相撞組（以為是鄰居）在極點紅，查下去是本類的另一個形，搬到 r2 並連根斷言。
4.  **交付與參考同形時，交付方點名的空位就是探針外要量的格子**：`evolve_pattern_field` 沒有座位；量了沒漏，卻旁量到一個與名字無關的分岔。

**記帳**：
*   Inbox `I-386` 結。沒有新裁定。開卡時新開 `I-387`、`I-388`、`I-389`；驗收時新開 `I-390`。

## Q-181 — 讀兄弟的箭頭在記錄裡，不擋之後的讀者（2026-12-14 開、2026-12-15 **受理**；`I-387`）

**起因**：v0.180.0 盤點重量 `I-387`（Q-180 偵察）。依痛點優先，這是使用者最容易撞到的一列：設定記錄裡先放工具函式、再放呼叫它的函式，之後加任何讀兄弟的欄位就被拒，純的也拒。違反 `SPEC_10` §2.3.1 Q-105 款。不須裁。

**偵察**（v0.180.0，`acc/q181/s1.py`～`s5.py`；插樁 `dbg.py`、`dbg2.py`、`objs.sh`）：
*   比列上寬。範圍包括：
    *   讀環境、寫檔的兄弟，讀環境的兄弟值；
    *   兩層、外層記錄；
    *   各種讀者；
    *   status、演化兩次、pin。
*   成因四層：
    1.  第三種印法（`arrow_as_written`）只寫框不綁東西的箭頭，`made_in_a_call` 判它是呼叫做出的。
    2.  倉寫框時，框裡兄弟的閉包是 `[]`：`seal_defining_scope` 推框之前的那份 thunk。
    3.  現算時兄弟還是箭頭字面，`f` 的標記預測成純的；倉寫從框傳染上 `#io`。
    4.  效應值兄弟在 held 路被算成呼叫做出的。

**設計**（`q181-ref` `5712d63`，`unify.rs` +91／−3、`eval.rs` +19）：
*   `arrow_as_written` 也寫框綁著名字的箭頭。
*   比較時 `without_empty_frames` 只略過框裡綁著的值自己的空框。
*   `predict_effect` 的 `Path` 對單段名字找到的未算箭頭字面，預測它的 body；`SIBLING_ARROWS` 擋自我呼叫。
*   held 路加 `holds_call_names_in`：框綁的都是持有它的記錄的欄位，就照 Q-146 收。

原型走的路：
*   P1 只改倉寫：不夠。
*   P2 比較時略過所有空框：「呼叫做出的函式再寫一次」被拒，是 Q-110 r15 的回歸。改成 P2c，只略過框裡綁著的值的空框。
*   P4 held 收框全空的箭頭：根上 `g` pin 成純的之後再寫讀者，會帶著過期的 `#io` 收下，Q-180 g1 抓到。改成 P4b，至少一個框綁著記錄的欄位。

**探針**（`2eaef26` 加 `ff03693`，blob `0c6a7be`；工單 `19e1880`）：

| 組 | 內容 |
| :-- | :-- |
| r1 | 12 形 × 三種分法 + 同根 |
| r2 | 純的與讀環境的兄弟各 7 種交會 |
| r3 | 另一半 8 形，根釘 v0.180.0 |
| r4 | 標記，6 格 |
| g1 | 相撞與鄰居 6 格 |
| g2 | 7 顆單筆的根 |
| g3 | 成本 |

*   **校準**：v0.180.0 r1 錯 24／48、r2 28／28、r4 3／6、g3 2／2，r3、g1、g2 綠；參考 7／7。
*   **變異**：三輪，最後 8 個擋 8 個。
    *   mH（不問框綁的名字是不是記錄欄位）與 mG（不問框的位置）存活，量過不改任何讀數，從參考拿掉。
    *   mI（held 路收任何函式）存活，它會收下 Q-092 款要求拒的那一格。在 g1 加「呼叫做出的函式旁邊放效應答案，之後寫讀者照拒」，擋下。
*   **預定的根移動**：記錄裡另有一格呼叫這支箭頭、箭頭又呼叫寫檔的兄弟時，一個檔的根 `…a4c6b9f691ba` → `…50aca3e6366e`，是錯標的修正。

**驗收**（交付 `4134224`：兩個原始碼檔與參考相同；受理 tools `dev` `5522177`）：
*   探針 7／7：g3 7.56／8.53 秒、9.37／4.39 秒。
*   全樹 373／3209／0；三支成本探針 19.66／13.67／13.65 秒。
*   警告 21 條同 v0.180.0；Windows 0。
*   conformance **213／213**，`=1`、`=2` 下也是。
*   紅線、IO 根同 v0.180.0。
*   `s1`、`s2`、`s4`、`s5` 與參考逐格相同；`s3` 只差 `I-393` 與抽亂數那兩格。
*   `cand180`（開卡時參考與 v0.180.0 同時跑）：`mcmp` 0、`tcmp` 0，讀數只有 `I-387` 一格改變。
*   探針外另量（`s6.py`）：
    *   模式鍵下同根。
    *   三層深、兩個記錄、根上名字被兄弟遮蔽、箭頭呼叫自己：極點每筆都提交拒，這份收、同根。
    *   兄弟互相呼叫，預測照常返回。
    *   旁量到遮蔽時多標 `#io`，兩版同，開 `I-394`。
*   交付方 §8.3 指出工單一處錯：被拒的形收下後，讀者之後 pin 落進 `I-389`，工單寫成與 v0.180.0 相同。驗收方開卡時的 `s2` 已經量到這兩格。
受理後在交付建置上跑了四十份掃描（`acc/acc181`，交付 `4134224` 建置，對 `acc180` 去掉計時逐行比）：只有 `q117/outside` 兩格不同，那兩格是 nondet 效應的根，每次跑都不同（歷次皆然）；其餘逐行相同。

**值得記住的**：
1.  **放寬比較，就是放寬「哪些值算同一個」**：P2 略過所有空框，把呼叫做出的函式和它的重寫當成不同的值，Q-110 的探針才抓到。放寬要指名只放寬到成因的那一層，這裡是框裡綁著的值的空框。
2.  **預測出來的標記，兩個宇宙看到的輸入要一樣**（Q-180 第 1 條的記錄內版）：現算時兄弟還是字面，倉寫時已經算過。凡是預測讀兄弟的地方，都要問兄弟在那一刻是不是同一種形態。
3.  **存活的變異有兩種處理**：不改任何讀數的，參考多寫的那段拿掉（mH、mG）；改了裁定要求的行為的，探針加格（mI 收下 Q-092 款要拒的那格）。
4.  **工單寫「已知留白與上一版相同」時，修好本類後要重量那幾列**：本來被拒的形收下之後，會落進原本碰不到的列（`I-389`）。開卡的格子量到了，工單卻照舊寫，是交付方抓到的。

**記帳**：
*   Inbox `I-387` 結。沒有新裁定。開卡時新開 `I-391`、`I-392`、`I-393`；驗收時新開 `I-394`；`I-389` 補上兄弟箭頭的形。

## Q-182 — 兄弟在箭頭提交之後才寫進記錄，箭頭讀得到它（2026-12-15 開、同日**受理**；`I-392`；裁定 D141）

**起因**：v0.181.0 盤點重量 `I-392`（Q-181 偵察）。依痛點優先，這是讀錯，不是根分岔：記錄裡先放呼叫工具函式的箭頭，之後再補工具函式，每筆都提交讀 `_`。違反 `SPEC_10` §2.3.1 Q-105 款。

**偵察**（v0.181.0，`acc/q182/s1.py`～`s3.py`；插樁 `stored.sh`、`raw.sh`、`objs.sh`）：
*   比列上寬：
    *   兄弟值、回傳兄弟、讀環境的兄弟、點號寫；
    *   兩支箭頭、箭頭讀「讀它的箭頭」、從別的記錄取來；
    *   遮蔽根上同名（讀到根上那支）；
    *   `I-388` 的根分岔。
*   成因：D120 的判準（`reads_its_node`）只問節點**現有的**名字；不讀現有名字的第一層箭頭被強制成值，`%closure` 是沒有 `g` 的快照（`{{ 0: {} }}`）。讀回後 `own_its_frames` 認不出這份快照，`rebind_to_met` 接不到之後的交會。第二層以下的箭頭本來就不強制，所以外層、內層記錄的形一直讀對。

**裁定 D141（甲）**：讀任何自己的裸名字都存語法，系統路徑與內建型別除外。乙是「只有哪裡都找不到的名字才存語法」（原型 P2d）：只動一顆釘，但遮蔽根上名字的形仍讀錯。

**設計**（`q182-ref` `d4da097`，`lib.rs` +4／−1、`unify.rs` +11）：`reads_node` 閉包在 `reads_its_node` 之外問 `reads_a_free_name`。原型：
*   P1：任何讀到的名字都算。內建型別 `int` 也被算進去，`x @int` 的箭頭根動了。
*   P3：排除內建型別（`is_builtin_type_name`）。`@int` 在 `read_names` 裡是 `"int"`，不是 `"@int"`，靠插樁查到。
*   參考再拿掉兩個不改讀數的過濾（`%` 開頭、交會側的名字）。

**探針**（`265eb39`，blob `d26c147`；工單 `9f23e4e`；9 顆舊釘在同一個提交改釘，行尾註明舊根）：

| 組 | 內容 |
| :-- | :-- |
| r1 | 12 形，三種分法同讀數、同根 |
| r2 | 純的與讀環境的兄弟各 5 種交會 |
| r3 | 根上的名字之後才寫 |
| r4 | 預定的根移動，加一格不動的對照 |
| g1 | 詞法範圍照舊、相撞 |
| g2 | 7 顆單筆的根 |
| g3 | 成本 |

*   **校準**：v0.181.0 r1 錯 22／45、r2 20／20、r3 2／12、r4 3／16、g2 2／7，g1、g3 綠；參考 7／7。
*   參考上紅的兩格不是本類，拿出探針：pin 之後再寫兄弟（補進 `I-389`）、兄弟之後加第二條規則（開 `I-395`）。
*   **變異**：6 個擋 4 個。存活的 mD（`%` 開頭的名字）、mF（交會側的名字）量過不改任何讀數，從參考拿掉。

**驗收**（交付 `dfbe92e`：兩個原始碼檔與參考相同；受理 tools `dev` `64f3a59`）：
*   探針 7／7：g3 3.89／3.46 秒、2.37／2.68 秒。
*   全樹 374／3216／0；三支成本探針 19.55／13.70／13.52 秒。
*   警告 21 條同 v0.181.0；Windows 0。
*   conformance **213／213**，`=1`、`=2` 下也是。
*   紅線、IO 根同 v0.181.0。
*   `s1` 與參考逐格相同；`s2`、`s3` 只差 `I-393` 那兩格。
*   `cand181`（開卡時參考與 v0.181.0 同時跑）：`mcmp` 0、`tcmp` 0，讀數只有 `I-392`、`I-388`、同一個記錄再寫一次三格改變。
*   探針外另量：
    *   `I-394` 列原本的形與 v0.181.0 逐行相同。
    *   之後才寫的兄弟遮蔽根上的名字（`s7.py`）：每筆都提交改讀兄弟，與一個檔同根。
*   交付方 §8.3 指出工單兩處錯：
    *   s3 從 `r` 取來那格照 D141 移根，驗收方開卡的閘門已量到，工單卻寫「其他根不動」；
    *   `I-394` 的鄰居工單沒寫。
*   交付方寫的一個檔根與驗收方量的不同，形可能不同，原因未查；讀數一致。
受理後在交付建置上跑了四十份掃描（`acc/acc182`，交付 `dfbe92e` 建置，對 `acc181` 去掉計時逐行比）：`q117/outside` 兩格是 nondet 效應的根，每次跑都不同（歷次皆然）；`q102/outside` 一格是 D141 預定的根移動（`p: 1; g: { f: (x -> p) }`，記錄裡的箭頭讀根上的名字，`…2f056f793a06670f` → `…69e5eb40f14c44ca`）；其餘逐行相同。

**值得記住的**：
1.  **「節點現在有沒有這個名字」是對未來的預測**：D120 用提交當下的節點判斷箭頭之後會不會讀到節點的名字，預測錯的那側讀錯。D141 改問「箭頭讀不讀自由名字」，看的是箭頭自己的正文。能記錄就不預測。
2.  **窄修要量遮蔽格**：乙（只管哪裡都找不到的名字）修好大半的形，但遮蔽根上名字的形仍讀錯。兩個選項的差別只出現在遮蔽格。
3.  **工單寫「不動」之前，閘門對極點的每一行差都要對到預定的移動**：s3 那 8 行差開卡時就在 `gate_ref2.out` 裡，工單卻寫「其他根不動」。裁定按判準移根時，要按判準列舉，不能只列已知的格。
4.  **參考上仍紅的校準格，先問是不是同一類**：pin 留下舊框、加第二條規則，原因不同；拿出探針另開列（`I-389`、`I-395`），不加寬本卡。

**記帳**：
*   Inbox `I-392` 結；`I-388` 的根分岔修好、列留著（標記過期與 pin 的部分）。
*   裁定 D141 已落地。開卡時新開 `I-395`；`I-389`、`I-393` 補註；驗收時 `I-394` 補上之後才寫的形。

## Q-183 — 一個記錄寫成幾個字面，之後的寫入接得到（2026-12-16 開、同日**受理**；`I-397`）

**起因**：一頁模型第 0 層（`meta/oo/one_page_model.md`）兩輪差分。第二輪建議這張：在已提交的記錄上一次補兩個欄位是日常寫法，讀錯、沒有回報。違反 `SPEC_10` §2.3.1 Q-105 款。

**拆卡**（用戶 2026-12-16 選「拆兩張」）：Q-183 只修「框」那一族。另一族是記錄存著效應答案、或存成 Q-092 兩側配方的（`I-331`／`I-342`／`I-398` 被拒，`I-396` 效應不見），留給 Q-184。拒絕不是 `meet_clash`、也不是 `late_bottom` 判的（插樁 `dbg1.py`、`dbg2.py`）。

**成因**（插樁 `acc/q183/raw.sh`）：
*   存成語法的欄位，框是寫下它的那個字面。
*   框只在交會時的 `rebind_in` 換成節點，而且要欄位讀到節點現在有的名字。
*   讀回時 `own_its_frames` 只認和整個記錄逐軸逐值相同的框，字面認不出。

**原型**（`proto1.py`～`proto10.py`）：
*   P1～P5 在交會時換框：量尺上讀錯降到 0，全樹 57 支紅。框決定「哪些讀到的是同一個寫下的欄位」，換框改了效應的次數。
*   P6 讀回時換框：倉按摘要存框，`#caid_mismatch`。
*   P7～P10 只在提交投影時補框。這是參考的形。

**設計**（`q183-reference` `0778565`，`value.rs` +86／−1）：`frames_take_answers` 開頭呼叫 `frames_take_the_record`。框若不是整個記錄、但 `part_of` 它（框有鍵，每個鍵在記錄裡、寫下的正文相同），就補上缺的鍵：
*   值取投影後的記錄；
*   thunk 用 `as_sealed` 清空閉包；
*   效應標記改成記錄的。

**探針**（`e080835`，blob `f9d510d`；工單 `5ca16c6`；8 顆舊釘在同一個提交改釘，行尾註明舊根）：

| 組 | 內容 |
| :-- | :-- |
| r1 | 8 形三種分法（4 形同根、4 形只比讀數） |
| r2 | 5 種交會，與一個檔同根 |
| g1 | 不動的：三顆單筆的根、`already in HEAD` |
| g2 | 預定的根移動 |
| g3 | 成本 |

*   **校準**：v0.182.0 r1 錯 15／28、r2 10／10、g2 2／2、g3 1／1，g1 綠；參考 5／5。
*   **變異**：
    *   7 個擋 5 個：mA、mC、mD、mF 由探針擋，mG（不問框有沒有鍵）由全樹擋（Q-149 探針）。
    *   mB、mE 存活，量過不改讀數，從參考拿掉。
*   **量尺第一次當交付條件**：`compare0.py` 對 v0.182.0 沒有程式變差。

**驗收**（交付 `dcaba22`：原始碼與參考相同；受理 tools `dev` `ec37895`）：
*   探針 5／5，g3 3.43／3.18 秒。
*   全樹 375／3221／0；三支成本探針 19.60／13.78／13.57 秒。
*   警告 21 條同 v0.182.0；Windows 0。
*   conformance **213／213**，`=1`、`=2` 下也是。
*   紅線、IO 根同 v0.182.0。
*   `cand181`（開卡時參考與 v0.182.0 同時跑）：`mcmp` 0、`tcmp` 0。
*   量尺：以讀成 `_` 為最嚴重差的封閉程式 94 → 2。
*   探針外另量（`spell.py`）：交付方說工單舉的 `I-331` 那一拒打不中。驗收方量了九種拼法，v0.182.0 與交付都拒，工單的例子成立。交付方沒寫正文，那兩格為什麼收下，原因未查。
*   交付方 §8.3 指出 r1「兩支箭頭」那一形三種分法同根，工單寫成隨分組，以交付方為準。
受理後在交付建置上跑了四十份掃描（`acc/acc183`，交付 `dcaba22` 建置，對 `acc182` 去掉計時逐行比）：`q117/outside` 兩格是 nondet 效應的根，每次跑都不同（歷次皆然）。另兩格是本卡預定的根移動、讀數不變，`acc170`～`acc182` 都沒動過：`q117/outside` 的「many then spread then many」（根上展開一個記錄，`…30fa7368c849` → `…90381a00151a`）、`q118/outside` 的 `v093_dotted_functions_repo`（點號寫的函式，`…044940c44eb9abaa` → `…39a7842ac4aa7d44`）。其餘逐行相同。

**值得記住的**：
1.  **框是效應的身分**：框決定「哪些讀到的是同一個寫下的欄位」。在交會時換框，讀數修好了，效應次數也變了。這次只在寫進倉的那一刻補框，求值、交會、讀回都不碰。
2.  **量尺還不能取代既有探針**：oracle 的字彙沒有效應經函式、展開、聯集，P1～P5 在量尺上全綠，全樹卻紅。
3.  **「不定」要跨輪判**：oracle 只在同一輪內重跑，兩次演化每輪不同的讀數（`I-399`）讓兩個變異看起來被擋。變異要跑全樹，子集漏了 mG。
4.  **交付方說「工單錯了」，要自己重量**：§8.3 的兩條，一條對（兩支箭頭同根）、一條不成立（那一拒九種拼法都拒）。沒寫正文的反例無法對照。

**記帳**：
*   Inbox `I-397` 結。開卡時新開 `I-399`；`I-396`、`I-398`、`I-331` 標 Q-184 候選。
*   驗收時 `I-331` 補拼法格，`I-399` 補交付方的三次。

## Q-185 — 一個提交的欄位只有一種存法（2026-12-18 開、同日第一次受理、切版前撤回、R-1 2026-12-20 **受理**；Q-184 結構評估的交付；`I-400` 等 17 列；裁定 D142）

**起因**：Q-183 拆下來的另一族（記錄存著效應答案、或存成 Q-092 兩側配方的，`I-331`／`I-342`／`I-398` 被拒，`I-396` 效應不見）。Q-184 不再逐個修，先做結構評估（`meta/oo/store_form.md`）：一個已提交的欄位有六種存法，存哪一種由提交當下節點裡有什麼決定，所以隨分組不同；之後的寫入要對每一對存法定交會規則。提議：節點存「座標 → 定義」，定義是值，或程式碼加它的框。

**評估**（store_form §7，tools `p2-store-form`，不推）：原型 P1（參考存法 `scripts/model/store1.py` 對 v0.183.0 量尺）、P2a～P2i（框存成路徑記號、記錄字面是各欄位的合取項、讀者是程式碼、成員是它那次 evolve 寫下的、讀欄位帶自己的效應、成員在 fold 時標記），P3 門檻三條都過（量尺有差 0；全樹只差根全是寫死位址；成本同）。期間用戶逐條裁了 10 條（store_form §6，D142）。

**參考**（`463f490`，P2 之上 17 個提交）：編碼 12；別名讀欄位帶它自己的效應；pin 之後 Q-179 的根規則往下套；讀者的讀者在它的節點裡標記；演化時元素全是記錄字面的列表也豁免 Q-143／Q-092 R-2；提交投影之前只增地補標籤（之後才寫的名字）；migrate 的鎖出名單與 encoding 3。走過又收回的：開舊倉就拒（多 72 支紅，改裁第 8 條乙）、提交時把列表字面建出來逐元素投影、演化時列表字面一律豁免（效應沒做）、三個補標籤的變體。

**探針**（`7f1ab85`，同一提交改 85 個舊探針檔、476 處 AMENDED；R-1 加 r5，`b5b1881`、`75fa32e`，blob `2a14eb9`）：

| 組 | 內容 |
| :-- | :-- |
| r1 | 任何分組同讀數、同根：22 形、126 個比對 |
| r2 | 效應次數 9 形 |
| r3 | 讀欄位帶自己的效應 16 |
| r4 | 展開字面的作用域 |
| r5 | 效應等它的輸入 9 形（R-1） |
| g1 | 編碼 12 共 8 |
| g2 | 不動的根與預定移動的一顆 |
| g3 | 成本 |

*   **校準**：v0.183.0 r1 錯 14／126、r3 9／16、r5 19／45、g1 4／8、g2 1／5；第一次交付只有 r5 紅（18／45）；參考 8／8。
*   **變異**：第一輪 20 個由探針擋下，mA（第 6 條 `navigate_in_place` 那半）存活；R-1 mR1、mR3、mR5、mR6 擋下，mR2 收回，mR4（部分施用的分界）存活。

**驗收**：
*   **第一次**（交付 `f024d97`，原始碼與參考相同）：全樹 376／3228／0、conformance、紅線、Windows 都過。866 列記憶體超過工單寫的 1.4 倍，是驗收方開卡時把 v0.183.0 的 79 MB 讀成 80；用戶裁上限 1.45 倍，受理（`2b71d66`）。
*   **撤回**（用戶「切」之後）：切版前逐列重量 Inbox，`I-400`（效應的輸入之後才寫，先提交則永遠不做）在交付上與 v0.183.0 逐位元組相同。這是 §0 第一條要擋的分組差；工單沒排除、探針沒放格子，參考與交付一起漏，量尺的字彙也沒有這一形。用戶裁乙：停切、撤回受理、補修。
*   **R-1**（參考 `ef758ea`，只改 `lib.rs` +47／−3；交付 `ab055f2` 的 `crates/` 樹與參考相同）：輸入還有 `_` 或還不是值的效應什麼都沒做，不算做過，也不是答案。內建回傳輸入開著的繭時把效應計數扣回；提交投影帶效應那一臂與 Q-146 那一臂不把它當答案。在內建執行前就攔會讓 `engine.project_down` 的兩支舊探針紅，收回；演化那一步在計數扣回後量不出差，收回。受理 `d4da3a1`：在交付二進位上重量 conformance、紅線、IO 根、r5 形；另量探針沒有格子的 `observe_late` 5 形（同一筆寫入、寫完輸入仍開著），全對。
*   **總數**：全樹 376／3229／0；三支成本探針 19.67／13.94／13.27 秒；conformance 213／213 ×3；身分紅線只差編碼 12 與 `q: { a: 1 + 1 }`；IO 根 `577a47a8feb1021a`；Windows 0 error、警告同一組；量尺 689 → 0（`worse 0`）；`cand181` 與 v0.183.0 同時跑：`tcmp` 9 列全變快，`mcmp` 3 列 1.34～1.41 倍（第 10 條）、11 列變小，讀數不同的列逐列歸到裁定，沒有一列由收下變成拒。

**值得記住的**：
1.  **結構評估先於修補**：Q-181～Q-183 每張都修一個存法對一個存法的交會，修一處冒一處。把存法收成一種之後，量尺 689 個有差的程式一次歸零，Inbox 一次結 17 列。
2.  **探針要對 Inbox 本族的每一列放格子**：`I-400` 是評估期間自己開的列，開卡時沒放格子，參考與交付一起漏；量尺字彙沒有的形，量尺為 0 不代表沒有。切版前逐列重量 Inbox 抓到它。
3.  **「沒做」要在執行之後判**：內建的輸入讀起來是 `_` 不一定是沒做（`engine.project_down` 的參數讀起來就是 `_`）；看結果是不是「輸入開著的繭」，才不會擋掉本來就該做的。
4.  **驗收方自己的數字也要回頭重比**：1.4 倍的上限寫錯（79 讀成 80）、有差程式數加錯（696 → 689）、`I-405` 與 `I-069` 重複、工單把 Linux 的警告數寫成 Windows 的。
5.  **交付方報的慢要重量**：864 列演化 2.11 秒是一次雜訊，交替重量 6 次三版都在 1.40～1.50 秒。

**記帳**：
*   Inbox 結 17 列：`I-327`、`I-331`、`I-338`、`I-342`、`I-385`、`I-388`、`I-389`、`I-391`、`I-393`～`I-396`、`I-398`～`I-401`、`I-403`；`I-405` 併入 `I-069`。`I-334`、`I-345` 縮小。開卡與驗收期間新開 `I-404`、`I-405`、`I-406`。
*   版號：v0.185.0（用戶選，保持「卡號＝版號」；0.184 空著，Q-184 是結構評估，沒有出版）。

## Q-186 — 存法補三形：聯集裡的記錄、幾筆寫入的順序、展開讀很多次（2026-12-20 開、2026-12-21 **受理，S2 記為例外**；`I-407`、`I-409`，`I-408` 的讀數）

**起因**：v0.185.0 出版後盤點，四十份掃描找到三件倒退（v0.183.0 都對）：根上聯集裡的記錄讀 `_`（`I-407`）；一個檔裡三筆寫進同一欄位，書寫順序決定讀數與根（`I-408`）；展開一個 2000 欄的記錄再寫 2000 個讀者，提交 17.8 秒，N=8000 逾時（`I-409`）。驗收方把四十份掃描留到「已推」才跑，所以三件跟著版本出去。

**參考**（tools `q186-ref` `97b1e21`，不推；`lib.rs` +74、`unify.rs` +35）：
*   投影進聯集時不寫路徑框；
*   `scope_view` 的展開一次觀測記一次，與 Q-126 的視界一起清；
*   待交會值遇上新的一項，走 D127 R-1 的正規形（只在合取項都是純的時）；
*   meet 框裡的記錄項照單獨提交投影；
*   `answer_syntax` 先把代表記錄自己的框寫成路徑再判。

走過又收回 6 步。偵察時補量到盤點漏掉的一形：展開的記錄帶效應欄位，v0.185.0 39 秒。

**探針**（`022203c`，blob `b0ae41e`）：r1 聯集 9 形 × 3 分組；r2 三方交會 4 形 × 10 種寫法；r3 展開成本兩對。同一提交把 `a_record_on_the_way_is_not_copied` 一顆釘改回 v0.183.0 的根。
*   **校準**：v0.185.0 r1 21／108、r2 34／240、r3 2／14；v0.183.0 r1 綠、r2 136／240（舊規則拒）、r3 1／14；參考 3／3。
*   **變異**：9 個擋 7 個；mK（展開表不清）存活，工單 Q3；mL 存活，已收回。

**驗收**（交付 `6539ac6`，`crates/` 樹與參考相同；受理 `991174a`）：
*   全樹 377／3232／0；三支成本探針約 20／14／13 秒。
*   conformance 213／213 ×3；身分紅線與 IO 根不動；警告同一組。
*   `cand181` 與 v0.185.0 同時跑：`mcmp` 0，`tcmp` 2 列變快。
*   量尺 `worse 0`。
*   四十份掃描放在受理之前跑：5 份差，全是本卡的修正或 nondet。
*   **探針外另量**（`acc/q186/accept2.sh`，14 個最小形 × 一個檔的全部書寫順序）：

    | | 讀數不一 | 根隨順序 |
    | :-- | :-- | :-- |
    | v0.183.0 | 0 | 0 |
    | v0.185.0 | 5 | 8 |
    | 交付 | 0 | 7 |

    工單 S2「三筆寫入任何順序一顆根」沒有達到。成因：`meet_coordinate_` 的三條路（P2b 逐欄位合併、留語法的 `&`、meet 框）合起來不滿足結合律；另有四處直接建 meet 框，不過正規形。實驗 `x1`（施用算出記錄也走 P2b）收了 2 形，沒有進本卡。
*   **2026-12-21 用戶裁甲**：受理加例外，切 v0.186.0；把三種存法收成一組合取項是下一張卡。

**值得記住的**：
1.  **四十份掃描在受理之前跑**。Q-185 留到「已推」，三件倒退跟著版本出去；本卡改在受理前跑。
2.  **探針的形要按合取項的種類枚舉，不是按盤點看到的那幾形**。r2 只放了盤點那 4 形；換成「字面、讀宇宙的字面、點號、路徑、施用、呼叫、聯集」× 筆數之後，同一個不變式又破了 7 形。交付與參考同形，兩邊一起漏，這次是在受理前的探針外另量抓到的。
3.  **讀數的修正可以先出版**：v0.185.0 在外面吃掉寫入；本卡讀數全對，剩下的只有根。用戶選先出版，不把同一件事（`I-408`）的兩半綁在一起。

**記帳**：
*   Inbox 結 `I-407`、`I-409`。`I-408` 縮成「根」（7 形）。
*   開卡時新開 `I-410`；驗收時量到的聯集一句 `&` 對兩筆寫入，記在 `I-334`。
*   **驗收方的疏失**：受理前報給用戶的 v0.185.0 根分開形數寫成 9，重數是 8；一條指令裡混進空的 `python3 -I /dev/stdin` heredoc（沒有內容、沒有執行）；聯集那形一度要開新列，再量才知道是 `I-334`。
*   版號 v0.186.0。

## Q-187 — 一個欄位的幾筆寫入存成一種正規形，連同 R-1～R-6（2026-12-21 開、2026-12-23 **受理，成本記為例外**；`I-408`、`I-418`）

**起因**：Q-186 出版時剩下的根（`I-408`）：同一個欄位三筆以上的寫入，根隨書寫順序。成因是 `meet_coordinate_` 的三條路各存一種形，合起來不滿足結合律。

**七輪**（每輪的交付都與驗收方的參考相同；不受理的原因都是參考本身漏的）：

| 輪 | 交付 | 結果 |
| :-- | :-- | :-- |
| Q-187 | `7e63e42` | 不受理：另量 910 形，3 形讀數倒退、5 形根倒退 |
| R-1 收窄 | `c60332d` | 不受理：讀到 `_|_` 的讀者存成 `_|_`，pin 之後讀不回來 |
| R-2 修根因 | `f798d34` | 不受理：根層的裸欄位沒有修到；讀效應答案的交會根隨先後 |
| R-3 根層、標籤 | `125fd0a` | 不受理：正規形先求值再寫回，28 形丟內容 |
| R-4 正規形收窄 | `30801d6` | 不受理：分兩筆以上寫的記錄，讀效應的欄位變成答案 |
| R-5 | `da99b08` | 不受理：純值欄旁邊有效應欄時丟內容（`s` 底下 60／512 形） |
| R-6 | `473a4e8` | **受理**（參考 `4b12b8e`，tools `f28aaf7`） |

**受理的引擎**：
*   提交投影把一個欄位的 meet 攤成合取項：全是記錄的逐欄位合併，否則存一句正準排序的 `&`；讀名字的閉合記錄、原地展開的字面、帶效應的項照寫法存。
*   讀到 `_|_` 的配方留定義，根層與記錄裡相同；發散照存 `_|_`。
*   兩個記錄交會，其中一個帶效應配方時，純的欄位仍當座標：讀名字的留寫法，在宇宙裡讀（D118）。

**驗收**（`473a4e8`）：
*   探針七支全綠；全樹 383／3261／0。
*   conformance 220／220 ×3；補兩支後 222／222。身分紅線與 IO 根 `577a47a8feb1021a` 不動；警告與 v0.186.0 相同，Windows 0 error。
*   `cand181` 與 v0.186.0 同時跑：`mcmp` 0，沒有變慢的列；量尺 `worse 0`；四十份掃描 11 份差，都只差根或 nondet。
*   探針外另量：混寫三筆 512 形、兩兩 1014 與三三 4394、pin 夾在中間 4270、寬網 2197 ×3；容器與遮蔽名兩筆 2904 格、三筆 648 形。v0.186.0 讀對的沒有一格變錯。v0.186.0 拒收而新版收下、讀舊值的還有幾形，都是閉合記錄（`I-419`）。
*   **例外**：`I-421`（許多巢狀記錄各帶效應，合併後再寫一次很慢）。用戶 2026-12-23 裁甲：受理加例外。

**向量**（§8 收弧 2b）：L2-159、L2-160，v0.183.0、v0.186.0、R-5 都紅，新版綠。提交、分組、根、pin 這一族只有探針守。

**值得記住的**：
1.  **參考與交付同形，兩邊就一起漏**。六次不受理，每次都是驗收方在探針外換一個維度才量到：成分的組合、寫完再 pin、根層的裸欄位、和上一版比讀數、分幾筆寫、一欄純一欄效應。
2.  **只比根彼此相同，看不到內容不見**。正規形的探針要同時和上一版比讀數。
3.  **成本也要枚舉形狀**：平的或巢狀、每筆帶效應或只有一個、第二次或第三次寫。R-3～R-5 三輪只量平的、寫兩次，沒量到 `I-421`。

**記帳**：
*   Inbox 結 `I-408`、`I-418`；`I-334` 補重量；`I-414` 是剩下的根。
*   新開 `I-412`～`I-422`，其中 `I-418` 已結。
*   **`I-422` 是切版前找向量時量到的**：v0.185.0 起 `oo run` 讀錯內層同名，v0.183.0 對。不是本卡造成的，不擋切版。
*   版號 v0.187.0。

## Q-188 — 記錄裡的名字，讀寫下它的那個記錄，連同 R-1、R-2（2026-12-23 開、2026-12-24 **受理**；`I-422`）

**起因**：`I-422`（v0.187.0 切版前找向量時量到）。盤點時擴大成五種純值讀錯，都從 v0.185.0 的「一個提交的欄位只有一種存法」開始，不報錯。

**三輪**（每輪的交付都與驗收方的參考相同；不受理的原因都是參考本身漏的）：

| 輪 | 交付 | 結果 |
| :-- | :-- | :-- |
| Q-188 | `cbb93ce` | 不受理：展開的記錄和別的記錄寫在同一句 `&` 裡，名字帶來的欄位仍丟（1600 形 × 四種寫法，748 格） |
| R-1 | `93f972c` | 不受理：來源牽涉還沒寫的名字時，誤報 `#divergent`、該報的衝突不報、之後的寫入被拒收、聯集裡的衝突讀成值（4500 格裡 400／188／64／8） |
| R-2 | `9ea6c91` | **受理**（參考 `56ed27f`，tools `78dd3ae`） |

**受理的引擎**：
*   記錄字面的讀者在寫下它的那個記錄裡讀名字；提交投影沿路帶著每一層正在寫的節點。
*   展開的來源讀到的名字，在可能缺名字的根上找不到時，來源原樣留著等，不把算到一半的結果當成它帶來的東西。
*   `EvalContext` 加 `root_is_short`：根可能缺名字（正在收、正在存的寫入）。和 `memo_enabled` 是兩件事：聯集的探測、找 ⊥ 的那趟走不用快取，但根是完整的。

**驗收**（`9ea6c91`）：
*   探針九支全綠；全樹交付方 385／3270／0，驗收方對同一份原始碼 3267 通過、3 失敗（四路並行時的計時探針，單獨跑全綠）。
*   conformance 222／222 ×3，補兩支後 224／224。身分紅線與 IO 根 `577a47a8feb1021a` 不動；Linux、Windows `cargo check` 0 error。
*   `cand181` 讀數相同；四十份掃描只差 `q117` 的兩顆效應根；Q-187 的舊差分 0 格不同。
*   探針外另量：3300 形來源、1600 形同句交會、1210 形容器、4500 格名字還沒寫、264 形寫入次序 × 8。

**向量**（§8 收弧 2b）：L2-161、L2-162，v0.187.0 紅、新版綠。提交後整筆讀、參數不見、回報與拒收這幾種只有探針守。

**值得記住的**：
1.  **印出的字也是讀數**。前兩輪的矩陣只收讀數、根、結束碼，沒有收 `evolve` 與 `commit` 印的字；誤報發散是交付方在必答題裡提到一句才量到。
2.  **借用旗標之前，列出誰在設它、各為了哪件事**。`memo_enabled` 有三種地方會關，只有一種代表根可能缺名字。
3.  **同一組寫入，不管次序，讀數必須相同**：這個判準不必靠舊版當對照，舊版也錯的形照樣看得到（`I-426`）。

**記帳**：
*   Inbox 結 `I-422`；`I-410` 重量，只剩根。
*   新開 `I-423`～`I-426`（`I-423` 是盤點時開的）。
*   八處旗標是不是每一處都必要，沒有量。
*   版號 v0.188.0。

## Q-189 — pin 一欄不再抹掉鄰居；清單逐元素相交，連同 R-1～R-4（2026-12-24 開、2026-12-25 **受理，帶例外**；`I-012`、`I-428`，D143）

**起因**：`I-012`。用戶另一個 session 指出它比描述容易撞到；重量後 22 種寫法都中。用戶裁丙（D143）：拒收，不為它加減鍵算子。

**五輪**（每輪的交付都與驗收方的參考逐位元相同；不受理的原因都是參考本身漏的）：

| 輪 | 交付 | 結果 |
| :-- | :-- | :-- |
| Q-189 | `527fa1f` | 不受理：讀名字的清單字面在沒有根的脈絡裡被當場求值，`h: [n, 3]` 存成 `[_, 3]` |
| R-1 | `ebd7538` | 不受理：清單和同形的記錄 pin 的答案不一樣（2112 格裡 47 格） |
| R-2 | `f2f2a24` | 不受理：pin 最後一個元素、清單裡的清單時，沒寫到的元素停在舊值；根因是清單不逐元素相交 |
| R-3 | `5158206` | 不受理：清單接過一筆再遇到名字或數字，名字停住或讀到最外層 |
| R-4 | `60c3002` | **受理，帶例外**（參考 `ded3ca0`，tools `da67443`） |

**受理的引擎**：
*   pin 落在不是開放記錄、又可能有別的欄位的定義底下，拒收並指名；提交時對當下的 HEAD 再判。
*   宇宙的相交與正規形都認得清單，逐元素做；元素的閉包帶清單那層框。
*   已逐欄存下、欄位讀名字的一邊，照原文寫回；印不回原文就兩邊各留在自己的框裡，不存算完的值。
*   `reads_name_in` 從讀到的名字去查：6400 欄的記錄 21.3 → 1.4 秒。

**例外**：`I-431`，遇到寫在原地的記錄聯集，名字存成當天的值。清單是這張帶進來的，記錄從 v0.187.0 起。下一張 Q-190。

**驗收**（`60c3002`，`crates/` 與參考相同）：
*   探針 18／18；全樹交付方 386／3288／0，驗收方在參考上 3286 通過、2 失敗（四路並行時的 60 秒上限，單獨跑全綠）。
*   conformance 224／224，補兩支後 226／226；身分紅線不動；Linux、Windows `cargo check` 0 error；四十份掃描只差 `q117`；17 個變異都抓到。
*   探針外：隨機的巢狀清單對同形記錄（`acc/acc189r2/fz.py`）；12 種寫過的清單與記錄 × 23 種接著遇到的東西 × 三種分組（`acc/acc189r4/big.py`）。

**向量**（§8 收弧 2b）：L2-163、L2-164，v0.188.0 紅、新版綠。拒收、改名之後跟不跟著變，只有探針守。

**值得記住的**：
1.  **同義的兩種形互相對照**。清單 `[e0, e1]` 和記錄 `{ f0: e0, f1: e1 }` 該有一樣的答案；拿隨機的巢狀形去比，一分鐘就抓到前兩輪列舉漏掉的軸。
2.  **一種值改走新路之後，要把它「接著遇到什麼」列滿**。R-3 只試了清單遇到清單的寫入。
3.  **讀數對，不代表存的是定義**。之後改名再讀一次，才看得出名字是不是停住了。

**記帳**：
*   Inbox 結 `I-012`、`I-428`；`I-414` 補一形。
*   新開 `I-427`～`I-431`。
*   版號 v0.189.0。

## Q-190 — 幾筆寫入相遇，裡面的名字留著，連同 R-1～R-5（2026-12-25 開、2026-12-27 **受理，帶例外**；`I-431`、`I-433`、`I-419` 大部分）

**起因**：`I-431`，Q-189 受理時的例外。判準一直是同一句：名字之後改了，讀數要和「一開始就寫新值」一樣。

**六輪**（每輪的交付都與驗收方的參考逐位元相同；不受理的原因都是參考本身漏的）：

| 輪 | 交付 | 結果 |
| :-- | :-- | :-- |
| Q-190 | `8833f96` | 不受理：展開 `{ ...g }` 也是讀名字；折疊次序隨機，根與讀數會跳 |
| R-1 | `ed07b0d` | 不受理：來源寫在原地的展開；名字讀效應的答案時，一組寫三筆會丟內容 |
| R-2 | `cf35086` | 不受理：寫成 `&` 的記錄讀到最外層的名字 |
| R-3 | `2c563c4` | 不受理：封閉記錄掉欄位；`^.s` 有時是舊值 |
| R-4 | `58485ab` | 不受理：`^.s` 配封閉記錄讀 `_`；配聯集時 `~a` 不見（這輪造成） |
| R-5 | `be147cd` | **受理，帶例外**（參考 `81bf004`） |

**受理的引擎**：
*   工作集照內容折疊，不照隨機的編號。
*   讀名字的欄位在宇宙的相交裡留著等節點；讀上面的（`s`、`_.w.s`、`^.s`）在「單一欄位對單一欄位」時也等，旁邊是記錄就照舊逐欄相交。
*   配聯集時，有展開或 `~`／`@`／`/` 的記錄整筆留著；`x & _` 就是 `x`。

**例外**：`I-440`，交付方在必答 Q1、Q2 自己報的。沒有資料欄、只有別的軸的記錄配聯集會掉；`%` 沒有算進路徑。v0.189.0 就有。試修三處已量過，留在 tools 分支 `other-axes-trial` `8145f16`（未推）。

**驗收**（`be147cd`，`crates/` 與參考相同）：
*   全樹 384 個執行檔：3319 過、4 紅，都是四路並行時量時間的（`a_reader_that_kept_an_answer` r1、`a_record_carried_in_every_field` r1、`a_record_on_the_way_is_not_copied` r1、本卡 g3），單獨跑都過；交付方全樹 3323／0。
*   conformance 226／226；Linux、Windows `cargo check` 0 error；四十份掃描差兩份，`i98_mx` 與 `q117`，只動根，讀數不變。
*   探針外：隨機抽樣新種子 501～503 共 405 組，安靜讀錯 0（v0.189.0 是 60），出聲 49（v0.189.0 是 128）；`pr.py` 種子 17 共 420 組，讀錯 0；四個軸 × 有無資料欄 × 夥伴 × 次序 × 分組 900 格（`acc/acc190v5/ax.py`），找到的就是 `I-440`。

**向量**（§8 收弧 2b）：沒有加。試了 11 種單檔寫法，v0.189.0 的 `oo run` 都對；要「之後再改名」才看得出來，只有探針守。

**值得記住的**：
1.  **隨機抽樣加自動縮小**，一輪就找到前五份開卡矩陣都沒有的形。開卡前先跑它，再排矩陣。
2.  **「和交付相同」不是證據**：交付與參考逐位元相同時，每一格都要和「把名字換成數字再寫」比。
3.  **必答題問「還有哪些地方漏了這一軸」有用**：最後兩個洞是交付方答出來的，不是驗收方量到的。

**記帳**：
*   Inbox 結 `I-431`、`I-433`；`I-419` 改寫成剩下的部分。
*   新開 `I-432`、`I-434`～`I-440`；`I-438` 已裁（D144）。
*   版號 v0.190.0。

## Q-191 — 一筆寫入在它落進的節點裡判，連同 R-1（2026-12-28 開、同日 **受理，帶例外**；`I-437`、`I-440`）

**判準**：一筆寫入收不收、拒在哪裡，和把裡面的名字換成當時的值再寫一次相同；再加一條不靠對照的：沒有人自己寫 `⊥`，就沒有讀數是 `⊥`。依據 `SPEC_10` §2.2.1、§2.2.2，不須裁，規格條文不改。

| 輪 | 交付 | 結果 |
| :-- | :-- | :-- |
| Q-191 | `c284d2a` | 不受理：`w` 已提交、後面幾筆在同一組時，衝突安靜收下；連續兩筆串列比 v0.190.0 退步；三筆兩兩相容、合起來是空的沒有判 |
| R-1 | `c36842a` | **受理，帶例外**（參考 `70f490a`，`crates/` 逐位元相同） |

**受理的引擎**：
*   落筆的閘門先把已提交的和這一組的合成一個節點，再和新的一筆相交，照提交後的讀法讀，再問衝突。
*   記錄相交時不再判展開字面，那裡只看得見半個節點。
*   `canon_conjuncts` 看四個軸；`%` 的投影把名字放進路徑。

**例外**：`I-444`。私有記錄裡的名字讀到外層，是讀取的錯，v0.190.0 只寫一筆就會中；閘門不再誤拒，它就露出來。

**驗收**：
*   全樹 385 個執行檔：驗收方 3333 過、3 紅，都是量時間的，單獨跑都過；交付方 3336／0。conformance 226／226（收尾再加兩支）；Linux、Windows `cargo check` 0 error；四十份掃描差兩份，`i98_mx` 與 `q117`。以上是開卡時對同一份原始碼量的。
*   新抽樣逐組和 v0.190.0 比（`acc/acc191r1/nx.py`、`dif.py`、`pub.py`）：公開記錄 300 組，修好 58、變差 0、兩版都錯 3；私有記錄 400 組，修好 70、由誤拒變成 `⊥` 2、兩版都錯 7。效應沒有量。

**向量**（§8 收弧 2b）：L2-165、L2-166，v0.190.0 都紅。

**值得記住的**：
1.  **排法是一個軸**：全部一組、每筆提交、先提交一半再寫一組。
2.  **「換成數字」的對照組自己也會錯**，所以要一條不靠對照的檢查。
3.  **修掉誤拒會露出原本被擋住的讀取錯**：要逐組比「上一版出聲、這一版安靜錯」。

**記帳**：
*   Inbox 結 `I-437`、`I-440`；新開 `I-441`～`I-446`。
*   版號 v0.191.0。

## Q-192 — 名字讀它落下的那個節點，連同 R-1、R-2（2026-12-28 開、2026-12-30 **受理**；`I-443`、`I-444`、`I-445`、`I-447`）

**判準**：每筆寫入的判決和最後的讀數，和把名字換成當時的值再寫一次相同；誰把記錄的欄位拿走（展開、呼叫、內建、樣式），欄位都在原來的記錄裡讀；定義不被當時的答案取代。依據 `SPEC_10` §2.2.1、§2.2.2、§2.3.1、D110、D118，不須裁，規格條文不改。

| 輪 | 交付 | 結果 |
| :-- | :-- | :-- |
| Q-192 | `6498d37` | 不受理：漏了「誰把欄位拿走」；另有兩處比 v0.191.0 退步，都和 `%y` 有關。漏在參考，不在交付 |
| R-1 | `864e757` | 不受理：名字晚到、記錄每次重寫時誤拒，是退步；定義配聯集後被存成 `@int`。又漏在參考 |
| R-2 | `224aa5f` | **受理**（參考 `da17134`，`crates/` 逐位元組相同） |

**受理的引擎**：
*   名字還有來源沒到時，不把算好的答案印成定義；相交時讀名字的欄位等節點。
*   框架的路徑寫出 `~`、`@`、`%` 軸，讀回來對到同一個節點；串列元素跳過下標那一層。
*   展開、呼叫的引數、內建與序列化拿欄位之前，先接到原來的記錄；庫裡讀回來的記錄也有節點編號，根層展開的空容器除外。
*   記錄讀自己的欄位也算有定義要留，不論寫成一筆、`&` 的幾筆、`|` 的一支或串列。
*   `%closure` 是函式記住的視圖，找衝突時不走進去。

**沒有收的**（v0.191.0 也錯，另開列）：`I-451`、`I-452` 不出聲；`I-453` 會出聲。

**驗收**：
*   全樹 388 個執行檔：驗收方 3361 過、6 紅，都是量時間的（掃描同時在跑），單獨跑都過；交付方 3367／0。conformance 228／228（收尾再加四支）；Linux、Windows `cargo check` 0 error；四十份掃描和 v0.191.0 差三份：`q117`（亂數）、`q92/hunt5`、`q99/recon`，和 R-1 相同。
*   絕對答案的抽樣，都是新種子：`gen6.py` 91、92 共 1000 形、`gen5.py` 61 共 450 形，這份全對；後者 v0.191.0 錯 260 形。
*   `fz2.py` 種子 9207、9301 共 80 組：這份只有一組不合，是 `s` 還是 1 時合理的拒收。
*   交付方種子 9013 有一格 v0.191.0 收下、這份拒收：展開成 576 形（`acc/acc192r2/rf.py`），沒有一形是舊版讀對、這份讀錯；這份拒的 128 形，舊版不是拒收就是安靜讀舊值。併入 `I-453`。
*   258 個根和參考全同。變異 16 個抓到 15 個；剩下的一個（`wrote_field` 只看資料軸）在所有量測裡沒有差別。

**向量**（§8 收弧 2b）：L2-167～L2-170，v0.183.0、v0.191.0 都紅。定義在庫裡遺失的那一類，單檔觀測在各版都讀對，只有探針守。

**值得記住的**：
1.  **「誰拿走欄位」是一個軸，「名字寫在哪裡、哪一筆寫」也是**。抽樣器裡沒有的，抽再多也抽不到。
2.  **退步要用絕對答案比**：`worse` 是拿每一版和自己的字面結果比，看不出退步。
3.  **同一個判斷散在幾處時，補一處會讓別的寫法露出來**：活下來的變異，先懷疑探針少一個軸。

**記帳**：
*   Inbox 結 `I-443`、`I-444`、`I-445`、`I-447`；新開 `I-448`～`I-453`。

## Q-193 — 封閉記錄讀它落進的節點，連同 R-1～R-4（2026-12-30 開、2027-01-01 **受理**；`I-438`、`I-451`；D144）

**判準**：把 `{{ }}` 換成 `{ }`，讀數相同；例外是撞在同一欄（D117，整筆 `⊥`）與未宣告的欄位。存的是寫法，不是當時的答案。一起讀和分開讀相同。依據 D144（甲）、D110、D117、D118。

| 輪 | 交付 | 結果 |
| :-- | :-- | :-- |
| Q-193 | `cd1163b9` | 不受理：封閉記錄裡的開放記錄沒有讀到填入的值 |
| R-1 | `fc14f520` | 不受理：展開名字的封閉記錄整筆等著，宣告過的欄位再寫被拒收，是退步 |
| R-2 | `cc8c43d8` | 不受理：工單釘了 v0.192.0 的根，而那個根存的是答案；來源之後變了不跟 |
| R-3 | `19c34cdb` | 不受理：兩筆記錄一起讀，第二筆讀到第一筆的答案；封閉的那一半是這條弧帶出來的 |
| R-4 | `47bbf687` | **受理**（參考 `4ee5d638`，引擎與測試逐位元組相同） |

五次漏的都在參考與工單，不在交付。

**受理的引擎**：
*   封閉字面有讀自己的名字時，不在建構當下固化。
*   封閉記錄展開名字，名字直接帶來的欄位照寫下的地方讀；帶來的開放記錄讀它落進的節點。
*   提交時，展開名字的封閉字面存寫法。
*   讀取留下的答案，鍵裡算進還沒落地的展開（`cycle_frame_digest`）。

**驗收（R-4）**：
*   全樹：驗收方 3395 過、10 紅，紅的都是計時類（掃描同時在跑），單獨跑都過；交付方 3405／0。conformance 232／232（收尾再加十一支）。四十份掃描和 v0.192.0 只差 `q117`（亂數）與 `q118` 一格（負載下逾時），每一份都確認是新產生的。
*   一起讀對照分開讀：`pr.py` 476 格、`pr2.py`，v0.192.0 錯 40、64，這份都是 0。封閉記錄 396 種形 × 三種事後改法，洗牌後六十筆一起讀，0 錯。
*   隨機新種子對照開放記錄，不合的只有 `...(b & { k: 1 })` 的拒收（`I-456`）、函式印法，和開放記錄自己讀錯的（`I-463`）。

**向量**（§8 收弧 2b）：L2-171～L2-181，v0.192.0 都紅。兩類單檔觀測看不出來，**只有探針守**：提交時存成答案（R-3），以及一起讀（R-4，沒有提交過的倉在各版都讀對）。

**值得記住的**：
1.  **釘根之前先問那個根存的是什麼**；上一版的根不是絕對答案。
2.  **矩陣要有「寫完之後來源才變」和「一起讀」兩軸**；這兩件都從 v0.186.0 就錯，六個版本沒有量到。
3.  **比對掃描前先查輸出是不是新的**：R-2、R-3 的掃描有十四份沒有重跑，比到舊檔。

**記帳**：
*   Inbox 結 `I-438`、`I-451`；新開 `I-454`～`I-463`。

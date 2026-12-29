# 聖書正典アトラス 設計方針

本書は、聖書正典アトラス（bible-canon-atlas）の設計方針とデータモデルを説明するものです。データの利用方法は [README](README.md) を参照してください。

## 目的

伝統ごとに異なる「聖書」の範囲・並び・位置づけを、機械可読なデータと可視化で比較できるようにすることです。聖書本文は扱わず、書物のメタデータのみを扱います。

## 基本方針

- 事実のデータ化に徹します。判定には出典を付け、説明文は自前で書きます。
- 既存の書物一覧表は転載せず、独自のスキーマで再構成します。
- 「正しい正典」を決めるプロジェクトではありません。伝統ごとの主張を並べて保持し、違いそのものをデータとして扱います。
- ライセンスは、データが CC0、コードが MIT、文書が CC BY 4.0 です。

## データモデル

データは3つの実体から構成されます。正本は人間がレビューしやすい YAML（`data/`）で、配布用の CSV / JSON（`dist/`）と静的サイト（`docs/index.html`）はそこから生成します。

### Work（書物）

- `id`：安定ID（GEN、EXO、TOB、1EN など。USFM系の略号を基礎とし、対応する略号がない書物には独自IDを定義）
- `names`：日本語名・英語名
- `category`：分類（torah / history / poetry-wisdom / prophets / gospel / epistle / apocalypse / church-order）
- `aliases`：別名（例：コヘレトの言葉＝伝道の書）

### Tradition（伝統）

- `id`：tanakh / samaritan / protestant / anglican / catholic / eastern-orthodox / syriac-peshitta / ethiopian-narrow / ethiopian-broad
- `names`：日本語名・英語名
- `declared_count`：その伝統が公称する書数
- `counting_note`：数え方の注記（例：タナハ24書とプロテスタント旧約39書は、内容がほぼ同じで数え方が異なる）
- `sources`：判定の根拠文献

### CanonEntry（伝統における書物の位置づけ）

- `tradition_id` / `work_id`：対象の伝統と書物
- `status`：下記のステータス語彙による区分
- `label_in_tradition`：その伝統自身の呼び方（例：プロテスタントにおける「外典」は、カトリックの第2正典に相当する）
- `section`：その伝統での区分（トーラー／預言者／諸書、律法／歴史書／詩・知恵書／預言書、続編 など）
- `order`：その伝統での並び順
- `unit` / `unit_count`：数え方の単位（例：サムエル記上・下を合わせて1書と数える、十二小預言書を1書と数える）
- `counts_toward_total`：公称書数に算入されるかどうか
- `note`：注記（未確定部分はその旨を明記します）

## ステータス語彙

| status | 意味 |
|---|---|
| `canonical` | 正典 |
| `deuterocanonical` | 第2正典 |
| `apocrypha` | 外典（その伝統の用語として） |
| `appendix` | 付録として印刷される |
| `reading` | 礼拝・教育での朗読用 |
| `disputed` | 伝統内でも扱いが分かれる／版により異なる |

エントリがない書物は、その伝統に含まれないものとして扱います。

ステータスは伝統相対です。同じ書物が伝統Aでは `canonical`、伝統Bでは `apocrypha` になるのが通常であり、その違い自体がこのデータセットの価値です。

## 検証ルール

`tools/validate.py` が以下を検証します。

- 伝統ごとに、数え方の単位に基づく書数が公称の総数と一致すること（例：プロテスタント66、カトリック73、タナハ24）
- 同一伝統内で `order` が重複しないこと
- すべての CanonEntry が実在する `work_id` / `tradition_id` を参照すること
- 出典のない伝統を作らないこと
- スキーマ（`schema/canon.schema.json`）に適合すること

## ファイル構成

```text
bible-canon-atlas/
  README.md            # 利用方法・比較表
  DESIGN.md            # 本書（設計方針）
  CITATION.cff         # 引用情報
  LICENSE-DATA         # CC0
  LICENSE-CODE         # MIT
  LICENSE-DOCS         # CC BY 4.0
  data/
    works.yaml         # 書物マスタ（100書）
    traditions.yaml    # 伝統マスタ＋出典（9伝統）
    canon.yaml         # CanonEntry 一覧（正本）
  schema/
    canon.schema.json
  tools/
    validate.py        # 検証
    build.py           # CSV / JSON 生成
    build_site.py      # 静的サイト生成
    update.sh          # 検証から生成までを一括実行
  dist/
    matrix.csv         # 書物×伝統マトリクス
    entries.csv        # ロング形式
    canon.json
  docs/
    index.html         # 静的サイト（https://canon.shingokmg.com/）
```

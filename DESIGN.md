# 聖書正典アトラス（bible-canon-atlas）設計メモ

作成：2026-12-28（東京バプテスト神学校 冬期公開講座「聖書とは何か―死海文書とキリスト教」講義Iを受けて）

> 現状注記（2026-12-28時点の設計メモに対する差分）：サイトは公開済み（GitHub Pages、`docs/index.html`）、書物マスタは100書、サイト生成は `tools/build_site.py` に分離、`names` は ja / en のみ、`source_ref` は未使用（出典は伝統レベルで保持）。リポジトリは公開済み。以下の本文は当初の設計意図を残すため一部旧記述を含むが、上記の点は現状が優先する。

## 目的

伝統ごとに異なる「聖書」の範囲・並び・位置づけを、機械可読なデータと可視化で比較できるようにする。
本文は扱わない。メタデータのみ。

## 基本方針

- 事実のデータ化に徹する。判定には出典を付け、説明文は自前で書く。
- 講義レジメ等の既存表は転載せず、自分のスキーマで再構成する。
- データは CC0、コードは MIT、文書は CC BY。
- 「正しい正典」を決めるプロジェクトではない。伝統ごとの主張を並べて保持する（証言者オントロジーと同じ原則）。

## データモデル

### Work（書物）
- `id`：USFM系の安定ID（GEN, EXO, ..., TOB, 1EN, JUB など。USFMにないものは独自IDを定義）
- `names`：ja / en（当初 he / el も想定したが現状は ja / en のみ）
- `category`：torah / history / poetry-wisdom / prophets / gospel / epistle / apocalypse / church-order / other（other は現データでは未使用）
- `aliases`：別名（例：コヘレトの書＝伝道の書）

### Tradition（伝統）
- `id`：tanakh / samaritan / protestant / catholic / eastern-orthodox / ethiopian-narrow / ethiopian-broad / syriac-peshitta / anglican など
- `names`：ja / en
- `counting_note`：数え方の注記（例：タナハ24書＝プロテスタント39書と内容はほぼ同じで数え方が違う）
- `sources`：判定の根拠文献リスト

### CanonEntry（伝統における書物の位置づけ）
- `tradition_id` / `work_id`
- `status`：下記ステータス語彙
- `label_in_tradition`：その伝統自身の呼び方（例：プロテスタントにおける「外典」＝カトリックの第2正典）
- `section`：その伝統での区分（トーラー／預言者／諸書、律法／歴史書／詩・知恵書／預言書、続編 など）
- `order`：その伝統での並び順
- `unit`：数え方の単位（例：サムエル記上下を1書と数える、十二小預言書を1書と数える）
- `note`：自前の注記
- `source_ref`：個別判定の出典（想定のみ。現データでは未使用で、出典は伝統レベルで保持）

### ステータス語彙（案）
- `canonical`：正典
- `deuterocanonical`：第2正典
- `apocrypha`：外典（その伝統の用語として）
- `appendix`：付録として印刷される
- `reading`：礼拝・教育での朗読用（聖公会の外典など）
- `disputed`：伝統内でも扱いが分かれる／版により異なる
- 記載なし＝その伝統に含まれない（マトリクス生成時に `not_included` として表示）

注意：ステータスは伝統相対。同じ書が伝統Aでは `canonical`、伝統Bでは `apocrypha` になるのが通常であり、それ自体がデータの価値。

## ファイル構成（案）

```text
canon-atlas/
  README.md
  DESIGN.md
  LICENSE-DATA (CC0)
  LICENSE-CODE (MIT)
  data/
    works.yaml        # 書物マスタ
    traditions.yaml   # 伝統マスタ＋出典
    canon.yaml        # CanonEntry 一覧（正本）
  schema/
    canon.schema.json
  tools/
    validate.py       # スキーマ検証＋伝統ごとの書数照合＋order重複チェック
    build.py          # CSVマトリクス／ロング形式CSV／JSON生成
    build_site.py     # docs/index.html（静的サイト）生成
  dist/
    matrix.csv
    entries.csv
    canon.json
  docs/index.html      # GitHub Pages用静的サイト（単一ファイル）
```

正本はYAML（人間がレビューしやすい）、配布物はCSV/JSONを生成する。

## 検証ルール

- 伝統ごとに、unit単位の書数が公称の総数と一致すること（例：プロテスタント66、カトリック73、タナハ24）。
- 同一伝統内で order が重複しないこと。
- すべての CanonEntry が実在する work_id / tradition_id を参照すること。
- 出典のない伝統を作らないこと。

## MVP範囲（案）

- 伝統9件：タナハ、サマリア人、プロテスタント、カトリック、東方正教会、エチオピア正教会（狭義／広義）、シリア語ペシッタ、聖公会
- 書物：66書＋第2正典・外典約15書＋エノク書・ヨベル書などエチオピア正典の追加分、計100書（実装時）
- 成果物：データ一式＋CSVマトリクス＋READMEの比較表＋静的サイト（GitHub Pagesで公開済み）。

## 決定事項（2026-12-28）

1. リポジトリ名：`bible-canon-atlas`（非公開で開始し、同日に公開）
2. MVPの伝統範囲：9件
3. ステータス語彙：`deuterocanonical` と `apocrypha` を分け、`label_in_tradition` に伝統自身の呼び方を記録する
4. サイトは当初第2段階としたが、同日に単一ファイル静的サイトとして実装・公開

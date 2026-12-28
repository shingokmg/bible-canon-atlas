# bible-canon-atlas（聖書正典アトラス）

**サイト**：[https://shingokmg.github.io/bible-canon-atlas/](https://shingokmg.github.io/bible-canon-atlas/)（マトリクス表示・検索。`#1EN/ethiopian-narrow` のように書物×伝統へ直接リンクできます）

伝統ごとに異なる「聖書」の範囲・並び・位置づけを、機械可読なデータとして比較できるようにするプロジェクトです。
聖書本文は扱いません。扱うのは、どの伝統が、どの書物を、どのように位置づけ、どの順序で数えるかというメタデータのみです。

「正しい正典」を決めるプロジェクトではありません。同じ書物が伝統によって正典にも外典にもなること、
同じ内容でも数え方によって書数が変わること（例：タナハ24書とプロテスタント旧約39書）自体を、データとして保持します。

## 収録伝統と比較表

| 伝統 | 公称書数 | 数え方の要点 |
| --- | ---: | --- |
| サマリア人 | 5 | モーセ五書のみ |
| タナハ（ユダヤ教） | 24 | トーラー5・預言者8・諸書11。サムエル記等を1書、十二小預言書を1書と数える |
| プロテスタント | 66 | 旧約39＋新約27。外典は正典の数に含めない |
| 聖公会 | 66 | 正典66書。外典は朗読用として位置づける |
| カトリック | 73 | 旧約46＋新約27。第2正典7書とギリシア語追加部分を含む |
| 東方正教会 | 76 | 旧約49＋新約27（代表的な数え方。教会・版により異なる部分あり） |
| シリア語ペシッタ | 61 | 旧約39＋新約22（伝統的なペシッタ） |
| エチオピア正教会（狭義） | 81 | 旧約54＋新約27。エノク書・ヨベル書・メカビャン等を含む |
| エチオピア正教会（広義） | 81 | 旧約46＋新約35。新約に教会規程8書を含む |

書物マスタは100書（66書＋第2正典・外典・エチオピア正典の追加分・教会規程書など）です。

## データ構成

- `data/works.yaml` — 書物マスタ（安定ID、日本語名・英語名、区分、別名）
  - `category` 語彙: `torah`（モーセ五書）/ `history`（歴史書）/ `poetry-wisdom`（詩・知恵）/ `prophets`（預言書）/ `gospel`（福音書）/ `epistle`（手紙）/ `apocalypse`（黙示）/ `church-order`（教会規程）/ `other`（その他。現データでは未使用）
  - `aliases`: 別名（例：伝道の書＝コヘレトの書）。サイトの書名検索の対象にもなります
- `data/traditions.yaml` — 伝統マスタ（公称書数、数え方の注記、出典）
- `data/canon.yaml` — 伝統×書物の位置づけ（正本データ）
  - `status`: `canonical` / `deuterocanonical` / `apocrypha` / `appendix` / `reading` / `disputed`
  - `label_in_tradition`: その伝統自身の呼び方
  - `section` / `order`: その伝統での区分と並び順
  - `unit` / `unit_count`: 数え方の単位（例：サムエル記上下を1書と数える、箴言を2書と数える）
  - `counts_toward_total`: 公称書数に数えるかどうか
- `schema/canon.schema.json` — データ構造の定義
- `dist/matrix.csv` — 書物×伝統のステータス・マトリクス（生成物）
- `dist/entries.csv` — ロング形式の全エントリ（生成物）。列は `tradition_id, work_id, status, label, counts_toward_total, unit, unit_count, order, section` で、マトリクスでは落ちるラベル・総数への算入・数え方の単位まで含みます
- `dist/canon.json` — 全データのJSON版（生成物）

記載のない組み合わせは、その伝統に含まれないことを意味します（マトリクスでは `not_included`）。

## 使い方

```bash
pip install -r requirements.txt
python3 tools/validate.py   # 検証：参照整合性、order、伝統ごとの書数照合
python3 tools/build.py      # dist/matrix.csv、dist/entries.csv、dist/canon.json を生成
python3 tools/build_site.py # docs/index.html を生成（単一ファイル、依存なし）
```

検証と再生成は `./tools/update.sh` で一括実行できます（validate → build → build_site の順）。

## サイト

`docs/index.html` は単一ファイルの静的サイトです（GitHub Pagesの /docs 公開に対応）。伝統ごとの書数カード、書物×伝統のマトリクス（ステータスで色分け）、書名検索、セルをクリックすると区分・並び順・数え方・出典を表示します。GitHub Pages等にそのまま置けます。

## 出典方針

- 判定は、公会議文書・信仰告白などの一次資料と、学術的な参照文献に基づきます。各伝統の出典は `data/traditions.yaml` に明記しています。
- 既存の表や文章の転載は行わず、事実を本プロジェクトのスキーマで再構成し、説明文は自前で書いています。
- 伝統内でも扱いが分かれるもの、版により異なるものは `disputed` / `appendix` として注記し、公称総数には含めていません。推定で埋めることはしません。

## 未確定・注意が必要な部分

- 東方正教会：全教会を拘束する単一の書目定義はなく、マカバイ記四、エズラ記（ラテン語）、マナセの祈りの扱いは教会・版により異なります。本データは旧約49書という代表的な数え方を採用しています。
- エチオピア正教会：「81書」に至る数え方が複数あり（狭義54＋27／広義46＋35）、エレミヤ関連文書やメカビャンの数え方にも異説があります。狭義で採用した整理（メカビャンを3書と数える、哀歌・エレミヤの手紙・バルク書四をまとめて数える、シラ書を旧約末尾に置く）の出典箇所は特定できていません（要確認）。Cowleyの狭義の整理ではメカビャン二・三を合わせて数える形も知られています。本データは公称総数に一致する一つの整理として記録しています。
- シリア語ペシッタ：旧約の第2正典にあたる書物の位置づけは教会・版により一様でないため `disputed` としています。`disputed` 17書の選定は特定の版の書目そのものではなく、本データの書物マスタにある旧約関連の第2正典・外典相当書のうちシリア語伝承が知られるものを記録したものです。ライデン版（Peshitta Institute）にはエズラ記（ギリシア語）・エズラ記（ラテン語）・ソロモンの詩篇・オーデー等も収録されますが、本データではエズラ記2書は `disputed` に含めておらず、ソロモンの詩篇・オーデーは書物マスタ自体に未収録です。マカバイ記四・バルク書二の教会における位置づけの詳細は要確認です。書物の並びは代表版を特定しておらず、便宜上の並びです。
- プロテスタント：外典を印刷するかどうか、どこに置くかは版・教派により異なります。本データでは欽定訳（KJV）以来の英語圏プロテスタント外典15書を代表例として記録しています。
- タナハ：諸書の並びは伝統・版により異なる場合があります。

## ライセンス

- データ（`data/`, `dist/`）: CC0 1.0（`LICENSE-DATA`）
- コード（`tools/`）: MIT（`LICENSE-CODE`）
- 文書（README, DESIGN）: CC BY 4.0（`LICENSE-DOCS`）
- サイト本体（`docs/index.html`）: データを埋め込んだ生成物のため、埋め込みデータ部分は CC0、表示・操作のコード部分は MIT として扱います
- 画像（`docs/og.png`, `docs/favicon.svg`）: CC0 1.0

## 設計

設計の背景とデータモデルの詳細は `DESIGN.md` を参照してください。

## English Summary

**bible-canon-atlas (Bible Canon Atlas)** is a dataset and single-page
visualization comparing the scope, order, and status of biblical books
across nine traditions, covering 100 works. It does not decide a single
"correct canon"; it records each tradition's claims side by side, with
sources and explicit notes where counting or status is disputed.

Traditions and declared book counts: Samaritan (5), Tanakh (24),
Protestant (66), Anglican (66), Catholic (73), Eastern Orthodox (76),
Syriac Peshitta (61), Ethiopian Orthodox narrow count (81), and
Ethiopian Orthodox broad count (81).

Source data live in `data/` (YAML: works, traditions, canon entries);
generated files in `dist/` include `matrix.csv`, `entries.csv`
(long format), and `canon.json`. Run `./tools/update.sh` to validate
and regenerate everything.

Licenses: data CC0 1.0, code MIT, documentation CC BY 4.0.

Site: https://shingokmg.github.io/bible-canon-atlas/

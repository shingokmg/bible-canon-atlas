#!/usr/bin/env python3
"""dist/canon.json から単一ファイルの静的サイト docs/index.html を生成する。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "dist" / "canon.json").read_text(encoding="utf-8"))
payload = json.dumps(data, ensure_ascii=False)


# --- 静的プリレンダリング（SEO・JS無効時対応） ---
STATUS_JA = {"canonical":"正典","deuterocanonical":"第2正典","apocrypha":"外典",
  "appendix":"付録","reading":"朗読用","disputed":"係争・版により異なる","none":"含まれない"}
STATUS_COLOR = {"canonical":"#0969da","deuterocanonical":"#8250df","apocrypha":"#bc4c00",
  "appendix":"#59636e","reading":"#1a7f37","disputed":"#bf3989","none":"#d1d9e0"}
SHORT = {"扱いは版・教会により異なる":"議論","外典（朗読用）":"朗読",
  "アナギグノスコメナ（読まれる書）":"朗読","アナギグノスコメナ（追加部分）":"朗読","アナギグノスコメナ／付録":"朗読／付録"}
by_key = {(e["tradition_id"], e["work_id"]): e for e in data["entries"]}

cards_html = "".join(
  f'<button type="button" class="card" data-trad="{t["id"]}" '
  f'aria-label="{t["names"]["ja"]}の列をハイライトして内訳を表示">'
  f'<span class="name">{t["names"]["ja"]}</span>'
  f'<span class="count">{t["declared_count"]}<small> 書</small></span>'
  f'<span class="card-sub">{t["names"]["en"]}'
  f'（収録エントリ {sum(1 for e in data["entries"] if e["tradition_id"]==t["id"])}）</span></button>'
  for t in data["traditions"])
legend_html = "".join(
  f'<button type="button" class="chip legend-chip" data-status="{k}" aria-pressed="false" '
  f'title="「{v}」を含む書だけに絞り込む">'
  f'<span class="dot" style="background:{STATUS_COLOR[k]}"></span>{v}</button>'
  for k, v in STATUS_JA.items())
import re as _re
SHORT_TRAD = {"tanakh":"タナハ","samaritan":"サマリア人","protestant":"プロテスタント",
  "catholic":"カトリック","eastern-orthodox":"東方正教会",
  "ethiopian-narrow":"エチオピア<br>（狭義）","ethiopian-broad":"エチオピア<br>（広義）",
  "syriac-peshitta":"シリア語<br>ペシッタ","anglican":"聖公会"}
# 区分は書物マスタの並びに基づく：0-38 旧約共通39書 / 39-65 新約27書 /
# 66-91 第2正典・外典・追加書26書 / 92-99 エチオピア教会規程書8書
GROUPS = [("ot", "旧約／タナハ（39書）", 0, 39), ("nt", "新約（27書）", 39, 66),
          ("extra", "第2正典・外典・追加書（26書）", 66, 92),
          ("ethiopian", "エチオピア教会規程書（8書）", 92, 100)]
WORK_GROUP = {}
for _gid, _gname, _a, _b in GROUPS:
    for _w in data["works"][_a:_b]:
        WORK_GROUP[_w["id"]] = _gid
head = "<thead><tr><th class='work' scope='col'>書物</th>" + "".join(
  f'<th scope="col" data-col="{i}" data-trad="{t["id"]}" tabindex="0" role="button" title="クリックで内訳を表示" aria-label="{t["names"]["ja"]}の内訳を表示">{SHORT_TRAD.get(t["id"], t["names"]["ja"])}</th>'
  for i, t in enumerate(data["traditions"])) + "</tr></thead>"
rows = []
for _gid, _gname, _a, _b in GROUPS:
    rows.append(f'<tr class="group-row" data-group="{_gid}"><th colspan="{len(data["traditions"])+1}">{_gname}</th></tr>')
    for w in data["works"][_a:_b]:
        cells = [f'<th class="work" scope="row">{w["names"]["ja"]}<span class="en">{w["names"]["en"]}</span></th>']
        for i, t in enumerate(data["traditions"]):
            e = by_key.get((t["id"], w["id"]))
            if not e:
                cells.append(f'<td class="cell st-none" tabindex="0" role="button" data-col="{i}" aria-label="{w["names"]["ja"]}、{t["names"]["ja"]}には含まれない" data-t="{t["id"]}" data-w="{w["id"]}">—</td>')
            else:
                label = e.get("label_in_tradition") or STATUS_JA[e["status"]]
                cells.append(f'<td class="cell st-{e["status"]}" tabindex="0" role="button" data-col="{i}" aria-label="{w["names"]["ja"]}、{t["names"]["ja"]}では{label}" data-t="{t["id"]}" data-w="{w["id"]}" '
                             f'title="{t["names"]["ja"]}：{label}">{SHORT.get(label,label)}</td>')
        rows.append(f'<tr id="row-{w["id"]}">' + "".join(cells) + "</tr>")
table_html = head + "<tbody>" + "".join(rows) + "</tbody>"
shown_html = f'{len(data["works"])} / {len(data["works"])} 書を表示'

html = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>聖書正典アトラス｜伝統で異なる聖書の範囲・外典・第2正典を比較するデータセット</title>
<meta name="description" content="聖書の正典は伝統ごとに異なる。タナハ24書、プロテスタント66書、カトリック73書、エチオピア正教会81書まで、9伝統×100書の範囲・並び・外典／第2正典の位置づけを比較できるCC0データセットと可視化。">
<link rel="canonical" href="https://canon.shingokmg.com/">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta name="robots" content="index,follow">
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Dataset",
 "name":"聖書正典アトラス（Bible Canon Atlas）",
 "description":"伝統ごとに異なる聖書の範囲・並び・位置づけを比較するデータセット。9伝統×100書。",
 "url":"https://canon.shingokmg.com/",
 "license":"https://creativecommons.org/publicdomain/zero/1.0/",
 "creator":{"@type":"Person","name":"Shingo Kumagai"},
 "keywords":["聖書","正典","外典","第2正典","タナハ","エチオピア正教会","canon","Bible","dataset"],
 "distribution":[
  {"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":"https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/matrix.csv"},
  {"@type":"DataDownload","encodingFormat":"application/json","contentUrl":"https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/canon.json"}]}
</script>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
 {"@type":"Question","name":"タナハ（24書）とプロテスタント旧約（39書）は中身が違うのですか？",
  "acceptedAnswer":{"@type":"Answer","text":"収録されている書物の内容は同じで、数え方と並び順が異なります。タナハではサムエル記・列王記・歴代誌の上下やエズラ記とネヘミヤ記をそれぞれ1書、十二小預言書をまとめて1書と数えるため合計24書になります。"}},
 {"@type":"Question","name":"新約聖書はどのキリスト教伝統でも27書で同じではないのですか？",
  "acceptedAnswer":{"@type":"Answer","text":"多くの伝統で27書が共通していますが、伝統的なシリア語ペシッタは22書、エチオピア正教会（広義）は教会規程書8書を加えた35書を新約として数えます。"}}]}
</script>
<meta property="og:title" content="聖書正典アトラス | Bible Canon Atlas">
<meta property="og:description" content="伝統ごとに異なる「聖書」の範囲・並び・位置づけを比較するデータと可視化。9伝統×100書、データはCC0。">
<meta property="og:type" content="website">
<meta property="og:url" content="https://canon.shingokmg.com/">
<meta property="og:image" content="https://canon.shingokmg.com/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@700&text=%E8%81%96%E6%9B%B8%E6%AD%A3%E5%85%B8%E3%82%A2%E3%83%88%E3%83%A9%E3%82%B9&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#f6f8fa; --surface:#ffffff; --ink:#1f2328; --muted:#59636e; --line:#d1d9e0;
  --accent:#0969da; --canon:#0969da; --deutero:#8250df; --apoc:#bc4c00;
  --appendix:#59636e; --reading:#1a7f37; --disputed:#bf3989; --none:#f6f8fa;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Hiragino Kaku Gothic ProN","Noto Sans JP",system-ui,sans-serif;line-height:1.6}
header{padding:2.2rem 1.2rem 1rem;max-width:1200px;margin:0 auto}
h1{font-size:2.8rem;margin:0 0 .3rem;letter-spacing:.02em;
  font-family:"Shippori Mincho","Hiragino Mincho ProN","Yu Mincho",serif;font-weight:700}
.sub{color:var(--muted);margin:0;max-width:46rem}
main{max-width:1200px;margin:0 auto;padding:0 1.2rem 3rem}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:.7rem;margin:1.2rem 0}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:.8rem .9rem;
  font:inherit;text-align:left;cursor:pointer;display:block;width:100%}
.card:hover,.card:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.card.active{outline:3px solid var(--accent);outline-offset:-3px;background:#ddf4ff}
.card .name{display:block;font-weight:700;font-size:.95rem}
.card .count{display:block;font-size:1.7rem;font-weight:800;color:var(--accent);line-height:1.2}
.card .count small{font-size:.8rem;color:var(--muted);font-weight:400}
.card-sub{display:block;color:var(--muted);font-size:.8rem}
details.usage{margin:1.2rem 0 0;background:var(--surface);border:1px solid var(--line);
  border-radius:10px;padding:.7rem .95rem}
details.usage summary{font-weight:700;cursor:pointer;font-size:1.05rem}
details.usage ol{margin:.5rem 0 .2rem;padding-left:1.4rem;color:#1f2328}
.dl-chips{display:inline-flex;flex-wrap:wrap;gap:.4rem;margin-top:.35rem}
.dl-chips a{border:1px solid var(--line);border-radius:999px;padding:.1rem .8rem;
  font-size:.88rem;color:var(--accent);text-decoration:none;background:var(--surface)}
.dl-chips a:hover{background:#ddf4ff}
.controls{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;margin:1rem 0 .6rem}
.searchwrap{position:relative;display:inline-flex}
.controls input[type=search]{padding:.5rem 2rem .5rem .7rem;border:1px solid var(--line);border-radius:8px;
  background:var(--surface);font-size:.95rem;min-width:220px}
#clearQ{position:absolute;right:.25rem;top:50%;transform:translateY(-50%);border:0;background:none;
  font-size:1.05rem;line-height:1;color:var(--muted);cursor:pointer;padding:.25rem .4rem;display:none}
.filter-chip,.copy-btn{font:inherit;font-size:.88rem;background:var(--surface);color:var(--ink);
  border:1px solid var(--line);border-radius:999px;padding:.32rem .8rem;cursor:pointer}
.filter-chip:hover,.copy-btn:hover{border-color:var(--accent)}
.filter-chip[aria-pressed="true"]{background:var(--accent);color:#fff;border-color:var(--accent)}
.controls label{font-size:.9rem;color:var(--muted)}
.legend{display:flex;flex-wrap:wrap;gap:.45rem;margin:.4rem 0 1rem;font-size:.82rem}
.chip{display:inline-flex;align-items:center;gap:.35rem;background:var(--surface);
  border:1px solid var(--line);border-radius:999px;padding:.15rem .6rem}
button.chip{font:inherit;font-size:.82rem;cursor:pointer;color:var(--ink)}
button.chip:hover{border-color:var(--accent)}
button.chip[aria-pressed="true"]{outline:2px solid var(--accent);outline-offset:-2px;background:#ddf4ff}
.dot{width:.7rem;height:.7rem;border-radius:3px;display:inline-block}
.tablewrap{overflow:auto;border:1px solid var(--line);border-radius:10px;background:var(--surface);
  max-height:75vh}
table{border-collapse:separate;border-spacing:0;font-size:.85rem;min-width:980px;width:100%}
th,td{padding:.32rem .45rem;border-bottom:1px solid var(--line);text-align:center;white-space:nowrap}
thead th[data-trad]{cursor:pointer}
thead th{position:sticky;top:0;background:#f6f8fa;z-index:2;font-size:.8rem}
th.work{position:sticky;left:0;background:var(--surface);text-align:left;z-index:1;
  font-weight:600;min-width:9.5rem;max-width:11rem;white-space:normal;line-height:1.35}
thead th.work{background:#f6f8fa;z-index:3}
th.work .en{display:block;color:var(--muted);font-weight:400;font-size:.75rem;margin-top:.1rem}
td.cell{cursor:pointer;min-width:4.6rem}
td.cell:hover,td.cell:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
td.cell.selected{outline:3px solid var(--accent);outline-offset:-3px}
tr.hl th.work{background:#f6f8fa}
thead th.hl-col{background:#eaeef2}
td.cell.col-hl{filter:brightness(.95)}
thead th.col-selected{background:#ddf4ff}
td.cell.col-selected{box-shadow:inset 0 0 0 2px rgba(9,105,218,.45)}
tr.group-row th{position:sticky;left:0;text-align:left;background:#eaeef2;color:#1f2328;
  font-size:.85rem;padding:.45rem .6rem;z-index:1}
.st-canonical{background:#ddf4ff;color:#0969da}.st-deuterocanonical{background:#fbefff;color:#8250df}
.st-apocrypha{background:#fff1e5;color:#bc4c00}.st-appendix{background:#eaeef2;color:#59636e}
.st-reading{background:#dafbe1;color:#1a7f37}.st-disputed{background:#ffeff7;color:#bf3989}
.st-none{background:transparent;color:#818c98}
#detail{position:fixed;left:0;right:0;bottom:0;z-index:50;background:var(--surface);
  border-top:2px solid var(--accent);box-shadow:0 -6px 24px rgba(31,35,40,.18);
  padding:.9rem 1.2rem 1.1rem;max-height:55vh;overflow:auto;
  transform:translateY(105%);transition:transform .22s ease;visibility:hidden}
#detail.open{transform:translateY(0);visibility:visible}
#detail .sheet-inner{max-width:1200px;margin:0 auto;position:relative}
#detail h2{font-size:1.05rem;margin:0 7rem .4rem 0}
#detail p{margin:.25rem 0;color:var(--ink)}
#detail .muted{color:var(--muted);font-size:.88rem}
#detail .sheet-actions{position:absolute;top:0;right:0;display:flex;gap:.45rem}
#closeDetail{font:inherit;font-size:.88rem;background:var(--surface);border:1px solid var(--line);
  border-radius:999px;padding:.32rem .8rem;cursor:pointer}
body.sheet-open{padding-bottom:40vh}
.glossary{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:.7rem;margin:.8rem 0 1.4rem}
.glossary .term{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:.85rem .95rem}
.glossary dt{font-weight:800;font-size:1rem;margin-bottom:.3rem}
.glossary dd{margin:0;color:#1f2328;font-size:.92rem}
.faq{margin:.6rem 0 1.6rem}
.faq details{background:var(--surface);border:1px solid var(--line);border-radius:10px;
  padding:.7rem .95rem;margin-bottom:.55rem}
.faq summary{font-weight:700;cursor:pointer}
.faq details p{margin:.5rem 0;color:#1f2328;font-size:.94rem}
.faq details ul{margin:.4rem 0;padding-left:1.3rem;color:#1f2328;font-size:.94rem}
footer{max-width:1200px;margin:0 auto;padding:0 1.2rem 2.5rem;color:var(--muted);font-size:.88rem}
.footer-cols{display:grid;grid-template-columns:2fr 1fr 1fr;gap:1.2rem;border-top:1px solid var(--line);padding-top:1.2rem}
.footer-title{font-family:"Shippori Mincho","Hiragino Mincho ProN","Yu Mincho",serif;
  font-weight:700;font-size:1.15rem;color:var(--ink);margin:0 0 .4rem}
footer h3{font-size:.88rem;color:var(--ink);margin:0 0 .4rem}
footer ul{list-style:none;margin:0;padding:0;line-height:1.9}
.footer-meta{border-top:1px solid var(--line);margin-top:1.2rem;padding-top:.8rem;font-size:.8rem}
@media (max-width:640px){.footer-cols{grid-template-columns:1fr}}
@media (max-width:640px){h1{font-size:2rem}.card .count{font-size:1.2rem}
  .cards{grid-template-columns:repeat(3,1fr);gap:.45rem}
  .card{padding:.55rem .6rem}.card .name{font-size:.82rem}.card-sub{display:none}
  #detail h2{margin-right:0}#detail .sheet-actions{position:static;margin-top:.6rem}}
</style>
</head>
<body>
<header>
  <h1>聖書正典アトラス</h1>
  <p class="sub">「聖書」は何冊あるのか。その答えは、伝統によって5書から81書まで分かれます。<br>
  同じ書が、ある伝統では正典、別の伝統では外典・第2正典になります。本サイトは「正しい正典」を決めず、9つの伝統における範囲・並び・位置づけの違いをそのまま並べて比較します。</p>
</header>
<main>
  <details class="usage">
    <summary>このサイトの使い方</summary>
    <ol>
      <li><strong>マトリクスのセルをクリック</strong>すると、その書物がその伝統でどう位置づけられているか（区分・並び順・数え方・出典）が画面下部に表示されます。</li>
      <li><strong>書名で検索</strong>したり、区分チップや凡例で絞り込むと、エノク書やマカバイ記のような書物をすぐに見つけられます。伝統のカードを押すと列がハイライトされ、内訳が見られます。</li>
      <li>表示中の状態は<strong>URLにそのまま反映</strong>されます。「リンクをコピー」ボタンで共有すれば、相手も同じ書物・同じ絞り込みを開けます。</li>
      <li>データそのものは <strong>CSV / JSON / YAML</strong> で自由に使えます（CC0）。<br>
      <span class="dl-chips">
      <a href="https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/matrix.csv">matrix.csv</a>
      <a href="https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/entries.csv">entries.csv</a>
      <a href="https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/canon.json">canon.json</a>
      <a href="https://github.com/shingokmg/bible-canon-atlas/tree/main/data">data/（YAML）</a>
      </span></li>
    </ol>
  </details>
  <h2 style="font-size:1.15rem;margin:1.4rem 0 0">伝統ごとの書数</h2>
  <section class="cards" id="cards" aria-label="伝統ごとの書数">__CARDS__</section>
  <h2 style="font-size:1.15rem;margin:1.2rem 0 0">書物×伝統の正典マトリクス</h2>
  <div class="controls">
    <span class="searchwrap">
      <input type="search" id="q" placeholder="書名で絞り込み（例：エノク、Tobit）" aria-label="書名で絞り込み">
      <button type="button" id="clearQ" aria-label="検索をクリア">×</button>
    </span>
    <button type="button" class="filter-chip" data-group="all" aria-pressed="true">すべて</button>
    <button type="button" class="filter-chip" data-group="diff" aria-pressed="false">扱いが分かれる書</button>
    <button type="button" class="filter-chip" data-group="ot" aria-pressed="false">旧約</button>
    <button type="button" class="filter-chip" data-group="nt" aria-pressed="false">新約</button>
    <button type="button" class="filter-chip" data-group="extra" aria-pressed="false">外典・追加書</button>
    <button type="button" class="copy-btn" id="copyLink">リンクをコピー</button>
    <span id="shown" style="color:var(--muted);font-size:.88rem">__SHOWN__</span>
  </div>
  <div class="legend" id="legend">__LEGEND__</div>
  <p style="color:var(--muted);margin:.2rem 0 .5rem;font-size:.9rem">セルをクリックすると詳細が、列名（伝統名）をクリックするとその伝統の内訳が画面下部に表示されます。凡例を押すとその位置づけを含む書だけに絞り込めます。</p>
  <div class="tablewrap"><table id="matrix" aria-label="正典マトリクス">__TABLE__</table></div>
  <section id="detail" role="dialog" aria-label="詳細" aria-live="polite">
    <div class="sheet-inner">
      <div class="sheet-actions">
        <button type="button" class="copy-btn" id="copyLinkSheet">リンクをコピー</button>
        <button type="button" id="closeDetail" aria-label="詳細を閉じる">閉じる ×</button>
      </div>
      <div id="detailBody"></div>
    </div>
  </section>
  <h2 style="font-size:1.15rem;margin:1.6rem 0 0">用語の定義</h2>
  <p style="color:var(--muted);margin:.3rem 0 0">いずれも伝統に相対的な呼び方です。同じ書が伝統によって違う位置づけになります。</p>
  <dl class="glossary">
    <div class="term"><dt>正典（カノン）</dt><dd>共同体が「聖書」として公式に認め、信仰と生活の基準とする書物の範囲。ギリシア語で「物差し・基準」を意味するカノンに由来します。どの書が入るかは伝統ごとに異なります。</dd></div>
    <div class="term"><dt>聖典</dt><dd>聖なる書物として尊ばれる書物一般を指す広い言葉。本サイトでは、キリスト教の「正典」という枠組みをそのまま当てはめないため、タナハとサマリア人の書物にこの表記を使っています。</dd></div>
    <div class="term"><dt>第2正典</dt><dd>カトリック教会が正典に含める、ヘブライ語聖書にはないギリシア語伝承の書物（トビト記、ユディト記、マカバイ記一・二など）。宗教改革でプロテスタントが正典から外したため、位置づけが伝統で分かれる代表例です。</dd></div>
    <div class="term"><dt>外典（アポクリファ）</dt><dd>正典には含まれないが、古代から伝わり読まれてきた書物。プロテスタントでは第2正典にあたる書物を「外典」と呼んで聖書の付録として印刷することがあります。エノク書やヨベル書のように、ある伝統では正典・別の伝統では外典になる書もあります。</dd></div>
    <div class="term"><dt>朗読用（アナギグノスコメナ）</dt><dd>礼拝や教育での朗読に用いられるが、教理の根拠となる正典とは区別される書物。東方正教会では「読まれる書（アナギグノスコメナ）」と呼ばれ、聖公会でも外典がこの位置づけに置かれます。</dd></div>
    <div class="term"><dt>付録／議論</dt><dd>聖書の巻末付録として印刷される書物（付録）、および教会・版によって扱いが一様でない書物（議論）。本サイトでは公称書数には数えていません。</dd></div>
  </dl>
  <h2 style="font-size:1.15rem;margin:1.6rem 0 0">よくある質問（FAQ）</h2>
  <div class="faq">
    <details><summary>Q1. なぜこの9つの伝統を選んでいるのですか？</summary>
      <p>旧約の範囲・数え方の違い、新約の書数の揺れ、外典の位置づけのグラデーション、同じ公称書数（81書）でも構成が異なるケースなど、正典比較の主要な論点を最小限の列数で網羅できるように選定しています。</p>
      <ul>
        <li>サマリア人はモーセ五書のみ（5書）の伝統、シリア語ペシッタは伝統的に新約22書とする系統、聖公会はプロテスタントと同じ66書を正典としつつ外典を朗読用と明文化する例として収録しています。</li>
        <li>エチオピア正教会は狭義（54＋27）と広義（46＋35）で新約の書数ごと構造が変わるため、2列に分けています。</li>
      </ul></details>
    <details><summary>Q2. タナハ（24書）とプロテスタント旧約（39書）は中身が違うのですか？</summary>
      <p>収録されている書物の内容は同じで、数え方と並び順が異なります。タナハではサムエル記・列王記・歴代誌の上下やエズラ記とネヘミヤ記をそれぞれ1書、十二小預言書をまとめて1書と数えるため、合計24書になります。また、プロテスタント旧約は預言書（マラキ書）で終わるのに対し、タナハは諸書（歴代誌）で終わります。</p></details>
    <details><summary>Q3. 新約聖書はどのキリスト教伝統でも27書で同じではないのですか？</summary>
      <p>多くの伝統で27書が共通していますが、すべてではありません。伝統的なシリア語ペシッタは22書（ペトロの手紙二・ヨハネの手紙二・ヨハネの手紙三・ユダの手紙・ヨハネの黙示録を含まない）、エチオピア正教会（広義）は教会規程書8書を加えた35書を新約として数えます。</p></details>
    <details><summary>Q4. なぜ「教派」ではなく「伝統」と呼んでいるのですか？</summary>
      <p>ユダヤ教やサマリア人のようにキリスト教以外の共同体、教派ではなくテキスト系統であるシリア語ペシッタ、さらに同じエチオピア正教会内の複数体系（狭義・広義）を同じ軸で並べるためです。組織区分ではなく、歴史的に受け継がれてきた「聖書の範囲と数え方の系譜」という意味で「伝統」という言葉を使っています。</p></details>
    <details><summary>Q5. 伝統内でも扱いが分かれる書物や、未収録の伝統はどう扱っていますか？</summary>
      <p>同じ伝統内でも教会や版によって位置づけが異なる書物（東方正教会の一部やシリア語ペシッタの旧約外典など）は、推定で埋めずに「議論」や「付録」として記録し、各セルの注記とリポジトリのREADMEに明記しています。また、本プロジェクトは「正しい正典」を決めるものではなく、伝統ごとの主張を並べて比較することを目的としています。</p></details>
  </div>
</main>
<footer>
  <div class="footer-cols">
    <div>
      <p class="footer-title">聖書正典アトラス</p>
      <p>「正しい正典」を決めず、9つの伝統における聖書の範囲・並び・位置づけの違いをそのまま並べた比較データセットです。聖書本文は扱わず、書物のメタデータのみを扱います。判定の出典と未確定部分はREADMEとデータ内注記に明記しています。</p>
    </div>
    <div>
      <h3>データ（CC0）</h3>
      <ul>
        <li><a href="https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/matrix.csv">matrix.csv</a></li>
        <li><a href="https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/entries.csv">entries.csv</a></li>
        <li><a href="https://raw.githubusercontent.com/shingokmg/bible-canon-atlas/main/dist/canon.json">canon.json</a></li>
        <li><a href="https://github.com/shingokmg/bible-canon-atlas/tree/main/data">data/（YAML）</a></li>
      </ul>
    </div>
    <div>
      <h3>プロジェクト</h3>
      <ul>
        <li><a href="https://github.com/shingokmg/bible-canon-atlas">GitHubリポジトリ</a></li>
        <li><a href="https://github.com/shingokmg/bible-canon-atlas#readme">出典と注記（README）</a></li>
        <li><a href="https://github.com/shingokmg/bible-canon-atlas/issues">誤りの指摘（Issues）</a></li>
        <li><a href="https://github.com/shingokmg/bible-canon-atlas/blob/main/CITATION.cff">引用方法（CITATION）</a></li>
      </ul>
    </div>
  </div>
  <p class="footer-meta">データ：CC0／コード：MIT／文書：CC BY 4.0　·　作成：Shingo Kumagai（<a href="https://x.com/shingokmg">@shingokmg</a>）　·　最終更新：__BUILD_DATE__</p>
</footer>
<script>
const DATA = __PAYLOAD__;
const STATUS = {
  canonical:{ja:"正典",color:"#0969da"},
  deuterocanonical:{ja:"第2正典",color:"#8250df"},
  apocrypha:{ja:"外典",color:"#bc4c00"},
  appendix:{ja:"付録",color:"#59636e"},
  reading:{ja:"朗読用",color:"#1a7f37"},
  disputed:{ja:"係争・版により異なる",color:"#bf3989"},
  none:{ja:"含まれない",color:"#d1d9e0"}
};
const SHORT_TRAD = {"tanakh":"タナハ","samaritan":"サマリア人","protestant":"プロテスタント",
  "catholic":"カトリック","eastern-orthodox":"東方正教会",
  "ethiopian-narrow":"エチオピア<br>（狭義）","ethiopian-broad":"エチオピア<br>（広義）",
  "syriac-peshitta":"シリア語<br>ペシッタ","anglican":"聖公会"};
const SHORT = {"扱いは版・教会により異なる":"議論","外典（朗読用）":"朗読",
  "アナギグノスコメナ（読まれる書）":"朗読","アナギグノスコメナ（追加部分）":"朗読","アナギグノスコメナ／付録":"朗読／付録"};
const byKey = {};
for(const e of DATA.entries) byKey[e.tradition_id+"|"+e.work_id]=e;

// カード・凡例・マトリクスは静的HTMLとして生成済み。JSは絞り込みと詳細表示のみ担当。

const table = document.getElementById("matrix");
const WORK_GROUP = __WORK_GROUP__;
const GROUP_NAMES = {ot:"旧約／タナハ（39書）", nt:"新約（27書）",
  extra:"第2正典・外典・追加書（26書）", ethiopian:"エチオピア教会規程書（8書）"};
const XT = ["protestant","anglican","catholic","eastern-orthodox",
            "syriac-peshitta","ethiopian-narrow","ethiopian-broad"];
let currentGroup = "all", currentStatus = null;
let selectedCell = null, selectedTrad = null;

function isDiff(w){
  const sts = new Set(XT.map(tid=>{
    const e = byKey[tid+"|"+w.id]; return e ? e.status : "none";
  }));
  return sts.size > 1;
}
function groupMatch(w){
  if(currentGroup==="all") return true;
  if(currentGroup==="diff") return isDiff(w);
  if(currentGroup==="extra") return WORK_GROUP[w.id]==="extra" || WORK_GROUP[w.id]==="ethiopian";
  return WORK_GROUP[w.id]===currentGroup;
}
function statusMatch(w){
  if(!currentStatus) return true;
  return DATA.traditions.some(t=>{
    const e = byKey[t.id+"|"+w.id];
    return (e ? e.status : "none") === currentStatus;
  });
}
function render(){
  const q = document.getElementById("q").value.trim().toLowerCase();
  document.getElementById("clearQ").style.display = q ? "block" : "none";
  const works = DATA.works.filter(w=>{
    if(q && !(w.names.ja.includes(q) || w.names.en.toLowerCase().includes(q) || w.id.toLowerCase().includes(q)
      || (w.aliases||[]).some(a=>a.toLowerCase().includes(q)))) return false;
    return groupMatch(w) && statusMatch(w);
  });
  document.getElementById("shown").textContent = works.length+" / "+DATA.works.length+" 書を表示";
  let h = "<thead><tr><th class='work' scope='col'>書物</th>"+
    DATA.traditions.map((t,i)=>`<th scope="col" data-col="${i}" data-trad="${t.id}" tabindex="0" role="button" title="クリックで内訳を表示" aria-label="${t.names.ja}の内訳を表示">${SHORT_TRAD[t.id]||t.names.ja}</th>`).join("")+"</tr></thead><tbody>";
  let lastGroup = null;
  for(const w of works){
    const g = WORK_GROUP[w.id];
    if(g !== lastGroup){
      h += `<tr class="group-row" data-group="${g}"><th colspan="${DATA.traditions.length+1}">${GROUP_NAMES[g]}</th></tr>`;
      lastGroup = g;
    }
    h += `<tr id="row-${w.id}"><th class="work" scope="row">${w.names.ja}<span class="en">${w.names.en}</span></th>`;
    DATA.traditions.forEach((t,i)=>{
      const e = byKey[t.id+"|"+w.id];
      if(!e){ h += `<td class="cell st-none" tabindex="0" role="button" data-col="${i}" aria-label="${w.names.ja}、${t.names.ja}には含まれない" data-t="${t.id}" data-w="${w.id}">—</td>`; }
      else{
        const label = e.label_in_tradition || STATUS[e.status].ja;
        h += `<td class="cell st-${e.status}" tabindex="0" role="button" data-col="${i}" aria-label="${w.names.ja}、${t.names.ja}では${label}" data-t="${t.id}" data-w="${w.id}" title="${t.names.ja}：${label}">${SHORT[label]||label}</td>`;
      }
    });
    h += "</tr>";
  }
  table.innerHTML = h+"</tbody>";
  applyColumnSelection();
  if(selectedCell){
    const td = table.querySelector(`td.cell[data-t="${selectedCell.t}"][data-w="${selectedCell.w}"]`);
    if(td) td.classList.add("selected");
  }
}
// 行・列クロスハイライト
function setCrossHighlight(td){
  table.querySelectorAll("tr.hl").forEach(tr=>tr.classList.remove("hl"));
  table.querySelectorAll(".hl-col").forEach(el=>el.classList.remove("hl-col"));
  table.querySelectorAll("td.col-hl").forEach(el=>el.classList.remove("col-hl"));
  if(!td) return;
  td.closest("tr").classList.add("hl");
  const col = td.dataset.col;
  const th = table.querySelector(`thead th[data-col="${col}"]`);
  if(th) th.classList.add("hl-col");
  table.querySelectorAll(`td.cell[data-col="${col}"]`).forEach(el=>el.classList.add("col-hl"));
}
table.addEventListener("mouseover",ev=>{
  const td = ev.target.closest("td.cell"); if(td) setCrossHighlight(td);
});
table.addEventListener("mouseleave",()=>setCrossHighlight(null));
table.addEventListener("focusin",ev=>{
  const td = ev.target.closest("td.cell"); if(td) setCrossHighlight(td);
});
table.addEventListener("click",ev=>{
  const th = ev.target.closest("thead th[data-trad]");
  if(th){ toggleTradition(th.dataset.trad); return; }
  const td = ev.target.closest("td.cell");
  if(td) showDetail(td.dataset.t, td.dataset.w);
});
table.addEventListener("keydown",ev=>{
  if(ev.key!=="Enter" && ev.key!==" ") return;
  const th = ev.target.closest("thead th[data-trad]");
  if(th){ ev.preventDefault(); toggleTradition(th.dataset.trad); return; }
  const td = ev.target.closest("td.cell");
  if(td){ ev.preventDefault(); showDetail(td.dataset.t, td.dataset.w); }
});
function countingText(e){
  if(!e.counts_toward_total) return "総数に含まない";
  const sameUnit = DATA.entries.filter(x=>x.tradition_id===e.tradition_id && x.unit===e.unit);
  if(sameUnit.length>1){
    const names = sameUnit.slice().sort((a,b)=>a.order-b.order)
      .map(x=>(DATA.works.find(w=>w.id===x.work_id)||{}).names?.ja||x.work_id);
    return "総数に含む（"+names.join("・")+"を合わせて"+e.unit_count+"書）";
  }
  if(e.unit_count>1) return "総数に含む（この書を分けて"+e.unit_count+"書と数える）";
  return "総数に含む（1書）";
}
function openSheet(html){
  document.getElementById("detailBody").innerHTML = html;
  document.getElementById("detail").classList.add("open");
  document.body.classList.add("sheet-open");
}
function closeSheet(){
  document.getElementById("detail").classList.remove("open");
  document.body.classList.remove("sheet-open");
  selectedCell = null;
  table.querySelectorAll("td.cell.selected").forEach(el=>el.classList.remove("selected"));
  history.replaceState(null,"",location.pathname+location.search);
}
function showDetail(tid, wid){
  const t = DATA.traditions.find(x=>x.id===tid);
  const w = DATA.works.find(x=>x.id===wid);
  const e = byKey[tid+"|"+wid];
  let body;
  if(!e){
    body = `<p>${t.names.ja}には含まれていません。</p>`;
  }else{
    body = `<p>位置づけ：<strong>${e.label_in_tradition||STATUS[e.status].ja}</strong>
      （ステータス：${STATUS[e.status].ja}）</p>
      <p class="muted">区分：${e.section||"—"}／並び順：${e.order}／数え方：${countingText(e)}</p>`
      + (e.note?`<p>${e.note}</p>`:"");
  }
  openSheet(`<h2>${w.names.ja}（${w.names.en}）× ${t.names.ja}</h2>${body}
    <p class="muted">伝統の数え方：${t.counting_note||""}</p>
    <p class="muted">出典：${(t.sources||[]).join("／")}</p>`);
  selectedCell = {t:tid, w:wid};
  table.querySelectorAll("td.cell.selected").forEach(el=>el.classList.remove("selected"));
  const td = table.querySelector(`td.cell[data-t="${tid}"][data-w="${wid}"]`);
  if(td) td.classList.add("selected");
  history.replaceState(null,"",location.pathname+location.search+"#"+wid+"/"+tid);
}
// 伝統カード：列ハイライト＋内訳
function applyColumnSelection(){
  table.querySelectorAll(".col-selected").forEach(el=>el.classList.remove("col-selected"));
  if(!selectedTrad) return;
  const i = DATA.traditions.findIndex(t=>t.id===selectedTrad);
  const th = table.querySelector(`thead th[data-col="${i}"]`);
  if(th) th.classList.add("col-selected");
  table.querySelectorAll(`td.cell[data-col="${i}"]`).forEach(el=>el.classList.add("col-selected"));
}
function showTradition(tid){
  const t = DATA.traditions.find(x=>x.id===tid);
  const es = DATA.entries.filter(e=>e.tradition_id===tid);
  const byLabel = {};
  for(const e of es){
    const label = e.label_in_tradition || STATUS[e.status].ja;
    byLabel[label] = (byLabel[label]||0)+1;
  }
  const parts = Object.entries(byLabel).map(([k,v])=>`${k}${v}書`);
  const absent = DATA.works.length - es.length;
  if(absent>0) parts.push(`含まれない${absent}書`);
  openSheet(`<h2>${t.names.ja}（${t.names.en}）</h2>
    <p>公称書数：<strong>${t.declared_count}書</strong></p>
    <p class="muted">内訳（収録エントリ${es.length}件）：${parts.join("／")}</p>
    <p class="muted">数え方：${t.counting_note||""}</p>
    <p class="muted">出典：${(t.sources||[]).join("／")}</p>`);
}
function toggleTradition(tid){
  if(selectedTrad===tid){
    selectedTrad = null;
    document.querySelectorAll(".card.active").forEach(c=>c.classList.remove("active"));
    applyColumnSelection();
    closeSheet();
    return;
  }
  selectedTrad = tid;
  document.querySelectorAll(".card.active").forEach(c=>c.classList.remove("active"));
  const card = document.querySelector(`.card[data-trad="${tid}"]`);
  if(card) card.classList.add("active");
  applyColumnSelection();
  showTradition(tid);
}
document.querySelectorAll(".card[data-trad]").forEach(card=>{
  card.addEventListener("click",()=>toggleTradition(card.dataset.trad));
});
function syncURL(){
  const params = new URLSearchParams();
  const q = document.getElementById("q").value.trim();
  if(q) params.set("q", q);
  if(currentGroup!=="all") params.set("group", currentGroup);
  if(currentStatus) params.set("status", currentStatus);
  const qs = params.toString();
  history.replaceState(null,"",location.pathname+(qs?"?"+qs:"")+location.hash);
}
function updateAndRender(){ render(); syncURL(); }
document.getElementById("q").addEventListener("input",updateAndRender);
document.getElementById("clearQ").addEventListener("click",()=>{
  document.getElementById("q").value = "";
  updateAndRender();
  document.getElementById("q").focus();
});
document.querySelectorAll(".filter-chip[data-group]").forEach(chip=>{
  chip.addEventListener("click",()=>{
    currentGroup = chip.dataset.group;
    document.querySelectorAll(".filter-chip[data-group]").forEach(c=>
      c.setAttribute("aria-pressed", String(c===chip)));
    updateAndRender();
  });
});
document.querySelectorAll(".legend-chip[data-status]").forEach(chip=>{
  chip.addEventListener("click",()=>{
    const st = chip.dataset.status;
    currentStatus = (currentStatus===st) ? null : st;
    document.querySelectorAll(".legend-chip[data-status]").forEach(c=>
      c.setAttribute("aria-pressed", String(c.dataset.status===currentStatus)));
    updateAndRender();
  });
});
async function copyLink(btn){
  try{
    await navigator.clipboard.writeText(location.href);
  }catch(_){
    const ta = document.createElement("textarea");
    ta.value = location.href;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
  }
  const orig = btn.textContent;
  btn.textContent = "コピーしました ✓";
  setTimeout(()=>{ btn.textContent = orig; }, 1600);
}
document.getElementById("copyLink").addEventListener("click",ev=>copyLink(ev.currentTarget));
document.getElementById("copyLinkSheet").addEventListener("click",ev=>copyLink(ev.currentTarget));
document.getElementById("closeDetail").addEventListener("click",closeSheet);
document.addEventListener("keydown",ev=>{
  if(ev.key==="Escape"){ closeSheet(); return; }
  if(ev.key==="/" && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)){
    ev.preventDefault();
    document.getElementById("q").focus();
  }
});
// URLから状態を復元（?q= / ?group= / ?status= / #書物ID / #書物ID/伝統ID）
(function(){
  const params = new URLSearchParams(location.search);
  let needRender = false;
  if(params.get("q")){ document.getElementById("q").value = params.get("q"); needRender = true; }
  const g = params.get("group");
  if(g && ["diff","ot","nt","extra"].includes(g)){
    currentGroup = g; needRender = true;
    document.querySelectorAll(".filter-chip[data-group]").forEach(c=>
      c.setAttribute("aria-pressed", String(c.dataset.group===g)));
  }
  const st = params.get("status");
  if(st && STATUS[st]){
    currentStatus = st; needRender = true;
    document.querySelectorAll(".legend-chip[data-status]").forEach(c=>
      c.setAttribute("aria-pressed", String(c.dataset.status===st)));
  }
  if(needRender) render();
  const hash = decodeURIComponent(location.hash.slice(1));
  if(hash){
    const [wid, tid] = hash.split("/");
    const row = document.getElementById("row-"+wid);
    if(row){
      row.scrollIntoView({block:"center"});
      if(tid && DATA.traditions.some(t=>t.id===tid)) showDetail(tid, wid);
    }
  }
})();
</script>
</body>
</html>
"""

out = ROOT / "docs" / "index.html"
out.parent.mkdir(exist_ok=True)
import json as _json
from datetime import datetime, timezone, timedelta
_build_date = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")
out.write_text(html.replace("__BUILD_DATE__", _build_date).replace("__PAYLOAD__", payload)
  .replace("__WORK_GROUP__", _json.dumps(WORK_GROUP))
  .replace("__CARDS__", cards_html).replace("__LEGEND__", legend_html)
  .replace("__TABLE__", table_html).replace("__SHOWN__", shown_html), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")

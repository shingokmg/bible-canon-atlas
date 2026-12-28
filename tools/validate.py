#!/usr/bin/env python3
"""聖書正典アトラスのデータ検証。

- スキーマ検証（schema/canon.schema.json。jsonschema があれば使い、
  なければ同等の型チェック・未知キー検出を自前で行う）
- 参照整合性（work_id / tradition_id）
- status × label_in_tradition の組み合わせ妥当性
- 同一 unit 内の unit_count 不整合検出
- 伝統ごとの order 重複・欠番チェック
- 伝統ごとの書数照合：counts_toward_total なエントリを unit 単位で数え
  （unit_count は箴言を2書と数えるような分割に対応）、declared_count と一致するか
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
STATUSES = {"canonical", "deuterocanonical", "apocrypha", "appendix", "reading", "disputed"}
CATEGORIES = {"torah", "history", "poetry-wisdom", "prophets", "gospel",
              "epistle", "apocalypse", "church-order", "other"}

# status ごとに許容する label_in_tradition（伝統自身の呼び方）
ALLOWED_LABELS = {
    "canonical": {"正典", "聖典"},
    "deuterocanonical": {"第2正典", "アナギグノスコメナ（読まれる書）",
                         "アナギグノスコメナ（追加部分）"},
    "apocrypha": {"外典"},
    "appendix": {"付録"},
    "reading": {"外典（朗読用）"},
    "disputed": {"扱いは版・教会により異なる", "アナギグノスコメナ／付録", "付録"},
}

WORK_KEYS = {"id", "names", "category", "aliases"}
TRADITION_KEYS = {"id", "names", "declared_count", "counting_note", "sources"}
ENTRY_KEYS = {"tradition_id", "work_id", "status", "label_in_tradition", "section",
              "order", "unit", "unit_count", "counts_toward_total", "note"}


def load(name):
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def schema_errors(docs):
    """jsonschema があればスキーマ検証、なければ同等の自前チェック。"""
    try:
        import jsonschema
    except ImportError:
        return fallback_schema_errors(docs)
    schema = json.loads((ROOT / "schema" / "canon.schema.json").read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    errors = []
    for name, doc in docs.items():
        for err in sorted(validator.iter_errors(doc), key=lambda e: list(e.path)):
            loc = "/".join(str(p) for p in err.path) or "(root)"
            errors.append(f"schema {name} {loc}: {err.message}")
    return errors


def fallback_schema_errors(docs):
    """jsonschema 未導入時の型チェック・未知キー検出（スキーマと同等範囲）。"""
    errors = []

    def check_names(owner, names):
        if not isinstance(names, dict):
            errors.append(f"{owner}: names must be a mapping")
            return
        for k in set(names) - {"ja", "en"}:
            errors.append(f"{owner}: unknown names key {k}")
        for lang in ("ja", "en"):
            if not isinstance(names.get(lang), str) or not names[lang]:
                errors.append(f"{owner}: names.{lang} must be a non-empty string")

    for w in docs["works.yaml"].get("works", []):
        for k in set(w) - WORK_KEYS:
            errors.append(f"work {w.get('id')}: unknown key {k}")
        if not isinstance(w.get("id"), str):
            errors.append(f"work id must be a string: {w.get('id')!r}")
        check_names(f"work {w.get('id')}", w.get("names"))
        if w.get("category") not in CATEGORIES:
            errors.append(f"bad category: {w.get('id')} {w.get('category')}")
        if "aliases" in w and not (isinstance(w["aliases"], list)
                                   and all(isinstance(a, str) and a for a in w["aliases"])):
            errors.append(f"work {w.get('id')}: aliases must be a list of strings")

    for t in docs["traditions.yaml"].get("traditions", []):
        for k in set(t) - TRADITION_KEYS:
            errors.append(f"tradition {t.get('id')}: unknown key {k}")
        check_names(f"tradition {t.get('id')}", t.get("names"))
        if not is_int(t.get("declared_count")) or t["declared_count"] < 1:
            errors.append(f"tradition {t.get('id')}: declared_count must be a positive int")
        if not isinstance(t.get("counting_note"), str) or not t["counting_note"]:
            errors.append(f"tradition {t.get('id')}: counting_note must be a non-empty string")
        if not (isinstance(t.get("sources"), list) and t["sources"]
                and all(isinstance(x, str) and x for x in t["sources"])):
            errors.append(f"tradition {t.get('id')}: sources must be a non-empty list of strings")

    for e in docs["canon.yaml"].get("entries", []):
        who = f"entry {e.get('tradition_id')}/{e.get('work_id')}"
        for k in set(e) - ENTRY_KEYS:
            errors.append(f"{who}: unknown key {k}")
        for key in ("tradition_id", "work_id", "label_in_tradition", "section", "unit"):
            if not isinstance(e.get(key), str) or not e[key]:
                errors.append(f"{who}: {key} must be a non-empty string")
        if e.get("status") not in STATUSES:
            errors.append(f"{who}: bad status {e.get('status')}")
        for key in ("order", "unit_count"):
            if not is_int(e.get(key)) or e[key] < 1:
                errors.append(f"{who}: {key} must be a positive int")
        if not isinstance(e.get("counts_toward_total"), bool):
            errors.append(f"{who}: counts_toward_total must be a boolean")
        if "note" in e and not isinstance(e["note"], str):
            errors.append(f"{who}: note must be a string")
    return errors


def main():
    docs = {name: load(name) for name in ("works.yaml", "traditions.yaml", "canon.yaml")}
    errors = schema_errors(docs)
    if errors:
        # 型が壊れていると後段の集計が例外になるため、スキーマ違反で打ち切る
        print("\nERRORS:")
        for err in errors:
            print(" -", err)
        return 1
    works = docs["works.yaml"]["works"]
    traditions = docs["traditions.yaml"]["traditions"]
    entries = docs["canon.yaml"]["entries"]

    work_ids = set()
    for w in works:
        if w["id"] in work_ids:
            errors.append(f"duplicate work id: {w['id']}")
        work_ids.add(w["id"])

    tradition_ids = set()
    for t in traditions:
        if t["id"] in tradition_ids:
            errors.append(f"duplicate tradition id: {t['id']}")
        tradition_ids.add(t["id"])

    seen = set()
    for e in entries:
        if e["work_id"] not in work_ids:
            errors.append(f"unknown work_id: {e['work_id']}")
        if e["tradition_id"] not in tradition_ids:
            errors.append(f"unknown tradition_id: {e['tradition_id']}")
        allowed = ALLOWED_LABELS.get(e["status"], set())
        if e["label_in_tradition"] not in allowed:
            errors.append(
                f"status/label mismatch: {e['tradition_id']}/{e['work_id']} "
                f"status={e['status']} label={e['label_in_tradition']}")
        pair = (e["tradition_id"], e["work_id"])
        if pair in seen:
            errors.append(f"duplicate entry: {pair}")
        seen.add(pair)

    print(f"works: {len(works)}, traditions: {len(traditions)}, entries: {len(entries)}")
    for t in traditions:
        es = [e for e in entries if e["tradition_id"] == t["id"]]
        orders = sorted(e["order"] for e in es)
        if orders != list(range(1, len(es) + 1)):
            errors.append(f"{t['id']}: order is not 1..{len(es)} without gaps/dupes")
        units = {}
        for e in es:
            if e["unit"] in units and units[e["unit"]] != e["unit_count"]:
                errors.append(
                    f"{t['id']}: unit {e['unit']} has inconsistent unit_count "
                    f"({units[e['unit']]} vs {e['unit_count']} at {e['work_id']})")
            units[e["unit"]] = e["unit_count"]
        counted = {e["unit"]: e["unit_count"] for e in es if e["counts_toward_total"]}
        total = sum(counted.values())
        mark = "OK" if total == t["declared_count"] else "MISMATCH"
        print(f"{t['id']}: counted {total} / declared {t['declared_count']} [{mark}]"
              f" (entries {len(es)})")
        if total != t["declared_count"]:
            errors.append(f"{t['id']}: counted {total} != declared {t['declared_count']}")

    if errors:
        print("\nERRORS:")
        for err in errors:
            print(" -", err)
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

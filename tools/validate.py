#!/usr/bin/env python3
"""正典アトラスのデータ検証。

- スキーマ（schema/canon.schema.json に対応する必須項目・列挙値）の確認
- 参照整合性（work_id / tradition_id）
- 伝統ごとの order 重複・欠番チェック
- 伝統ごとの書数照合：counts_toward_total なエントリを unit 単位で数え
  （unit_count は箴言を2書と数えるような分割に対応）、declared_count と一致するか
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
STATUSES = {"canonical", "deuterocanonical", "apocrypha", "appendix", "reading", "disputed"}
CATEGORIES = {"torah", "history", "poetry-wisdom", "prophets", "gospel",
              "epistle", "apocalypse", "church-order", "other"}


def load(name):
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    errors = []
    works = load("works.yaml")["works"]
    traditions = load("traditions.yaml")["traditions"]
    entries = load("canon.yaml")["entries"]

    work_ids = set()
    for w in works:
        for key in ("id", "names", "category"):
            if key not in w:
                errors.append(f"work missing {key}: {w}")
        if w["id"] in work_ids:
            errors.append(f"duplicate work id: {w['id']}")
        work_ids.add(w["id"])
        if w.get("category") not in CATEGORIES:
            errors.append(f"bad category: {w['id']} {w.get('category')}")
        for lang in ("ja", "en"):
            if not w.get("names", {}).get(lang):
                errors.append(f"work {w['id']} missing names.{lang}")

    tradition_ids = set()
    for t in traditions:
        for key in ("id", "names", "declared_count", "counting_note", "sources"):
            if key not in t:
                errors.append(f"tradition missing {key}: {t.get('id')}")
        if t["id"] in tradition_ids:
            errors.append(f"duplicate tradition id: {t['id']}")
        tradition_ids.add(t["id"])
        if not t.get("sources"):
            errors.append(f"tradition {t['id']} has no sources")

    seen = set()
    for e in entries:
        for key in ("tradition_id", "work_id", "status", "label_in_tradition",
                    "section", "order", "unit", "unit_count", "counts_toward_total"):
            if key not in e:
                errors.append(f"entry missing {key}: {e}")
        if e["work_id"] not in work_ids:
            errors.append(f"unknown work_id: {e['work_id']}")
        if e["tradition_id"] not in tradition_ids:
            errors.append(f"unknown tradition_id: {e['tradition_id']}")
        if e["status"] not in STATUSES:
            errors.append(f"bad status: {e}")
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
            if e["counts_toward_total"]:
                units[e["unit"]] = max(units.get(e["unit"], 0), e["unit_count"])
        total = sum(units.values())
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

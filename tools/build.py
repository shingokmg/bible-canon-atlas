#!/usr/bin/env python3
"""dist/matrix.csv、dist/entries.csv、dist/canon.json を生成する。"""
import csv
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    works = load("works.yaml")["works"]
    traditions = load("traditions.yaml")["traditions"]
    entries = load("canon.yaml")["entries"]
    by_pair = {(e["tradition_id"], e["work_id"]): e for e in entries}

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)

    with open(dist / "matrix.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["work_id", "name_ja", "name_en"] + [t["id"] for t in traditions])
        for w in works:
            row = [w["id"], w["names"]["ja"], w["names"]["en"]]
            for t in traditions:
                e = by_pair.get((t["id"], w["id"]))
                row.append(e["status"] if e else "not_included")
            writer.writerow(row)

    with open(dist / "entries.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["tradition_id", "work_id", "status", "label",
                         "counts_toward_total", "unit", "unit_count", "order", "section"])
        trad_order = {t["id"]: i for i, t in enumerate(traditions)}
        for e in sorted(entries, key=lambda e: (trad_order[e["tradition_id"]], e["order"])):
            writer.writerow([e["tradition_id"], e["work_id"], e["status"],
                             e["label_in_tradition"],
                             str(e["counts_toward_total"]).lower(),
                             e["unit"], e["unit_count"], e["order"], e["section"]])

    payload = {"works": works, "traditions": traditions, "entries": entries}
    with open(dist / "canon.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"wrote {dist / 'matrix.csv'}, {dist / 'entries.csv'} and {dist / 'canon.json'}")


if __name__ == "__main__":
    main()

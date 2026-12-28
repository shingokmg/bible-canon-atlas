#!/usr/bin/env python3
"""dist/matrix.csv と dist/canon.json を生成する。"""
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

    payload = {"works": works, "traditions": traditions, "entries": entries}
    with open(dist / "canon.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"wrote {dist / 'matrix.csv'} and {dist / 'canon.json'}")


if __name__ == "__main__":
    main()

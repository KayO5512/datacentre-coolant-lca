"""Turn openLCA 2.x project report exports (HTML) into tidy CSV tables.

openLCA embeds the report data as JSON in a `setData({...})` call. This script
pulls that JSON out and writes one long-format CSV per report:

    variant, indicator, unit, value

Usage:
    python analysis/parse_openlca_html.py            # all files in data/raw
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results"


def read_report(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"setData\((\{.*\})\); \}\);", text, re.S)
    if not match:
        raise ValueError(f"no report data found in {path.name}")
    data = json.loads(match.group(1))
    if not data["results"]:
        raise ValueError(f"{path.name} is an empty report: calculate the project before exporting")
    names = {i["impact"]["refId"]: (i["impact"]["name"], i["impact"]["referenceUnit"]) for i in data["indicators"]}
    rows = []
    for result in data["results"]:
        name, unit = names[result["indicatorId"]]
        for vr in result["variantResults"]:
            rows.append({"variant": vr["variant"].strip(" ,"), "indicator": name, "unit": unit, "value": vr["totalAmount"]})
    return rows


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for path in sorted(RAW.glob("*.html")):
        rows = read_report(path)
        target = OUT / f"{path.stem}.csv"
        with target.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["variant", "indicator", "unit", "value"])
            writer.writeheader()
            writer.writerows(rows)
        print(f"{path.name}: {len(rows)} rows -> {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

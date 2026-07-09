import csv
import ast
import os
import sys

INPUT_CSV = "tft_champions_all_sets.csv"
OUTPUT_CSV = "output/champions_1_15.csv"


def parse_list(s):
    try:
        v = ast.literal_eval(s)
        return list(v) if isinstance(v, (list, tuple)) else []
    except (ValueError, SyntaxError):
        return []


def load_champions(path):
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for r in reader:
            set_id = int(r["set"])
            if set_id > 15:
                continue
            cost_list = parse_list(r["cost"])
            cost = int(cost_list[0]) if cost_list and str(cost_list[0]).strip().lstrip("-").isdigit() else None
            if cost is not None and cost <= 0:
                cost = None
            traits = parse_list(r["traits"])
            rows.append({
                "patch": set_id,
                "champion": r["key"].strip(),
                "cost": cost,
                "traits": traits,
            })
    return rows


def write_champions(rows, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["patch", "champion", "cost", "traits"])
        writer.writeheader()
        for r in rows:
            writer.writerow({
                "patch": r["patch"],
                "champion": r["champion"],
                "cost": r["cost"] if r["cost"] is not None else "",
                "traits": ";".join(r["traits"]),
            })


def main():
    if not os.path.exists(INPUT_CSV):
        print(f"Error: {INPUT_CSV} not found", file=sys.stderr)
        sys.exit(1)
    champs = load_champions(INPUT_CSV)
    write_champions(champs, OUTPUT_CSV)
    print(f"Wrote {len(champs)} champions to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()

import csv
import json
import os
import re
import sys
from collections import defaultdict

CSV_CHAMPIONS = "output/champions_1_15.csv"
S16_PATH = "raw/set_16.json"
S17_PATH = "raw/set_17.json"
CDRAGON_PATH = "raw/cdragon_traits.json"
TRAIT_MAP_PATH = "output/trait_name_map.json"
OUT_CHAMPIONS = "output/champions.csv"
OUT_TRAITS = "output/traits.csv"


def load_mapping(path):
    with open(path) as f:
        return json.load(f)


def map_traits(trait_list, mapping):
    return [mapping.get(t, t) for t in trait_list]


def load_csv_champions(path, mapping):
    rows = []
    with open(path) as f:
        for row in csv.DictReader(f):
            traits = [t.strip() for t in row["traits"].split(";") if t.strip()]
            rows.append({
                "patch": int(row["patch"]),
                "champion": row["champion"],
                "cost": int(row["cost"]) if row["cost"] else None,
                "traits": map_traits(traits, mapping),
            })
    return rows


def load_scraped_champions(path, mapping):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        data = json.load(f)
    rows = []
    for u in data.get("units", []):
        rows.append({
            "patch": u["patch"],
            "champion": u["champion"],
            "cost": u["cost"],
            "traits": map_traits(u["traits"], mapping),
        })
    return rows


def load_scraped_traits(path, mapping):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        data = json.load(f)
    rows = []
    for t in data.get("traits", []):
        rows.append({
            "patch": t["patch"],
            "trait": mapping.get(t["trait"], t["trait"]),
            "breakpoints": t.get("breakpoints", []),
            "members": t.get("members", []),
        })
    return rows


def load_cdragon_breakpoints(path, mapping):
    """Load CDragon breakpoints: (patch, mapped_trait_name) -> [bp, ...]"""
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        raw = json.load(f)

    def norm(s):
        return re.sub(r"[\s_\-&]", "", s.lower())

    # Build normalized lookup: norm(cdragon_name) -> (cdragon_patch, bps)
    cd_norm_map = {}
    for key, bps in raw.items():
        parts = key.split(":", 1)
        if len(parts) != 2:
            continue
        set_num_str, trait_name = parts
        try:
            patch = int(set_num_str)
        except ValueError:
            continue
        cd_norm_map[(patch, norm(trait_name))] = bps

    # Build reverse from our mapping: norm(display_name) and norm(csv_key) -> mapped_name
    norm_to_mapped = {}
    for csv_key, display_name in mapping.items():
        norm_to_mapped[norm(display_name)] = display_name
        norm_to_mapped[norm(csv_key)] = display_name

    # Build lookup from original CDragon entries
    cd_original = {}
    for key, bps in raw.items():
        parts = key.split(":", 1)
        if len(parts) != 2:
            continue
        set_num_str, trait_name = parts
        try:
            patch = int(set_num_str)
        except ValueError:
            continue
        cd_original[(patch, norm(trait_name))] = (trait_name, bps)

    # Match using the original CDragon name
    result = {}
    for (patch, cd_normed), (orig_name, bps) in cd_original.items():
        # Try to find a mapped display name
        display_name = norm_to_mapped.get(cd_normed)
        if display_name:
            result[(patch, display_name)] = bps
        else:
            # Use the original CDragon name unchanged
            result[(patch, orig_name)] = bps

    return result


def extract_traits_from_units(champions):
    """Build trait data from champion records."""
    # Group: (patch, trait) -> set of members
    trait_data = defaultdict(set)
    for c in champions:
        patch = c["patch"]
        for t in c["traits"]:
            trait_data[(patch, t)].add(c["champion"])
    return trait_data


def write_champions(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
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


def write_traits(trait_rows, unit_trait_data, cdragon_bp, mapping, path):
    """Write traits.csv combining direct trait data and inferred data."""
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Index direct trait rows by (patch, trait)
    direct = {}
    for r in trait_rows:
        key = (r["patch"], r["trait"])
        if key not in direct or r["breakpoints"]:
            direct[key] = r

    # Merge in unit-inferred data (members per (patch, trait))
    merged = {}
    for (patch, trait), members in unit_trait_data.items():
        key = (patch, trait)
        if key in direct:
            entry = dict(direct[key])
            existing = set(entry.get("members", []))
            entry["members"] = sorted(existing | members)
            merged[key] = entry
        else:
            # Check CDragon for breakpoints
            bps = cdragon_bp.get(key, [])
            merged[key] = {
                "patch": patch,
                "trait": trait,
                "breakpoints": bps,
                "members": sorted(members),
            }

    # Also include any direct rows that weren't covered
    for key, entry in direct.items():
        if key not in merged:
            merged[key] = dict(entry)

    # Fill missing breakpoints from CDragon for merged entries
    for key, entry in merged.items():
        if not entry.get("breakpoints"):
            cd_bps = cdragon_bp.get(key)
            if cd_bps:
                entry["breakpoints"] = cd_bps

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["patch", "trait", "breakpoints", "members"])
        writer.writeheader()
        for key in sorted(merged):
            entry = merged[key]
            writer.writerow({
                "patch": entry["patch"],
                "trait": entry["trait"],
                "breakpoints": ";".join(str(b) for b in entry.get("breakpoints", [])),
                "members": ";".join(sorted(entry.get("members", []))),
            })


def main():
    print("Building output CSVs...")

    mapping = load_mapping(TRAIT_MAP_PATH)
    print(f"  Loaded trait name map ({len(mapping)} entries)")

    # Load all champions
    champions = []
    champions.extend(load_csv_champions(CSV_CHAMPIONS, mapping))
    champions.extend(load_scraped_champions(S16_PATH, mapping))
    champions.extend(load_scraped_champions(S17_PATH, mapping))
    print(f"  Champions total: {len(champions)}")

    # Sort by patch, then champion name
    champions.sort(key=lambda c: (c["patch"], c["champion"]))

    write_champions(champions, OUT_CHAMPIONS)
    print(f"  Wrote {OUT_CHAMPIONS}")

    # Load CDragon breakpoints
    cdragon_bp = load_cdragon_breakpoints(CDRAGON_PATH, mapping)
    print(f"  CDragon trait records: {len(cdragon_bp)}")

    # Load direct trait data from scraped sources
    trait_rows = []
    trait_rows.extend(load_scraped_traits(S16_PATH, mapping))
    trait_rows.extend(load_scraped_traits(S17_PATH, mapping))
    print(f"  Direct trait records: {len(trait_rows)}")

    # Infer trait data from champions
    trait_data = extract_traits_from_units(champions)
    unique_traits = len(set(trait_name for _, trait_name in trait_data))
    unique_keys = len(trait_data)
    print(f"  Trait records from champions: {unique_keys} (across {unique_traits} unique trait names)")

    write_traits(trait_rows, trait_data, cdragon_bp, mapping, OUT_TRAITS)
    print(f"  Wrote {OUT_TRAITS}")

    print("Done")


if __name__ == "__main__":
    main()

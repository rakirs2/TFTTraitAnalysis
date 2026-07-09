import csv
import os
import sys
from collections import defaultdict, Counter

CHAMPIONS_CSV = "output/champions.csv"
TRAITS_CSV = "output/traits.csv"


def validate_champions(path):
    issues = []
    rows = []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    expected_cols = {"patch", "champion", "cost", "traits"}
    if not rows:
        issues.append("EMPTY: champions.csv has no rows")
        return issues

    cols = set(rows[0].keys())
    if cols != expected_cols:
        issues.append(f"COLUMNS: expected {expected_cols}, got {cols}")

    # Track by (patch, champion)
    seen = set()
    set_champions = defaultdict(set)

    for i, r in enumerate(rows):
        patch = r["patch"]
        champ = r["champion"]
        cost = r["cost"]
        traits = r["traits"]

        # Missing values
        if not champ:
            issues.append(f"ROW {i}: missing champion name")
        if not traits:
            issues.append(f"ROW {i}: {champ} (set {patch}) has no traits")

        # Duplicates
        key = (patch, champ)
        if key in seen:
            issues.append(f"DUPLICATE: {champ} appears twice in set {patch}")
        seen.add(key)

        # Cost validation
        if cost:
            try:
                c = int(cost)
                if c < 1 or c > 10:
                    issues.append(f"COST: {champ} (set {patch}) has improbable cost {c}")
            except ValueError:
                issues.append(f"COST: {champ} (set {patch}) has non-numeric cost '{cost}'")

        # Trait format
        if ";" in traits:
            for t in traits.split(";"):
                if t != t.strip():
                    issues.append(f"TRAIT: {champ} (set {patch}) has whitespace in trait '{t}'")
        elif traits:
            issues.append(f"TRAIT: {champ} (set {patch}) has single trait (no ';' separator)")

        set_champions[patch].add(champ)

    # Check set coverage
    for s in sorted(set_champions):
        count = len(set_champions[s])
        if count < 3:
            issues.append(f"SET: set {s} only has {count} champions (suspicious)")

    return issues


def validate_traits(path):
    issues = []
    rows = []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    expected_cols = {"patch", "trait", "breakpoints", "members"}
    if not rows:
        issues.append("EMPTY: traits.csv has no rows")
        return issues

    cols = set(rows[0].keys())
    if cols != expected_cols:
        issues.append(f"COLUMNS: expected {expected_cols}, got {cols}")

    seen = set()
    set_traits = defaultdict(set)
    set_member_counts = defaultdict(list)

    for i, r in enumerate(rows):
        patch = r["patch"]
        trait = r["trait"]
        members = r["members"]
        breakpoints = r["breakpoints"]

        if not trait:
            issues.append(f"ROW {i}: missing trait name")

        key = (patch, trait)
        if key in seen:
            issues.append(f"DUPLICATE: trait '{trait}' appears twice in set {patch}")
        seen.add(key)

        if members:
            member_list = members.split(";")
            if not member_list:
                issues.append(f"MEMBERS: trait '{trait}' (set {patch}) has empty members")
        else:
            member_list = []
            issues.append(f"MEMBERS: trait '{trait}' (set {patch}) has no members")

        if breakpoints:
            bp_list = breakpoints.split(";")
            for bp in bp_list:
                try:
                    v = int(bp)
                    if v < 1 or v > 20:
                        issues.append(f"BREAKPOINT: trait '{trait}' (set {patch}) improbable bp {v}")
                except ValueError:
                    issues.append(f"BREAKPOINT: trait '{trait}' (set {patch}) non-numeric bp '{bp}'")

        set_traits[patch].add(trait)
        set_member_counts[patch].append(len(member_list)) if member_list else None

    # Check for very small trait counts per set
    for s in sorted(set_traits):
        count = len(set_traits[s])
        if count < 3:
            issues.append(f"SET: set {s} only has {count} traits (suspicious)")

    return issues


def cross_validate(champ_path, trait_path):
    """Check consistency between champions and traits CSVs."""
    issues = []

    # Load champion traits per patch
    champ_traits = defaultdict(set)
    champs_by_set = defaultdict(set)
    with open(champ_path) as f:
        for row in csv.DictReader(f):
            patch = row["patch"]
            champs_by_set[patch].add(row["champion"])
            for t in row["traits"].split(";"):
                t = t.strip()
                if t:
                    champ_traits[patch].add(t)

    # Load trait data per patch
    trait_data = defaultdict(dict)
    with open(trait_path) as f:
        for row in csv.DictReader(f):
            patch = row["patch"]
            members = set(row["members"].split(";")) if row["members"] else set()
            trait_data[patch][row["trait"]] = members

    for patch in sorted(champ_traits):
        ct = champ_traits[patch]
        tt = set(trait_data.get(patch, {}).keys())

        # Traits in champions but not in traits CSV
        missing_from_traits = ct - tt
        if missing_from_traits:
            issues.append(f"CROSS: set {patch} champions reference traits not in traits.csv: {sorted(missing_from_traits)}")

        # Traits in traits CSV but not referenced by any champion
        extra_in_traits = tt - ct
        if extra_in_traits:
            issues.append(f"CROSS: set {patch} traits.csv has traits not referenced by any champion: {sorted(extra_in_traits)}")

        # Check member lists match champion lists
        for trait, members in trait_data.get(patch, {}).items():
            if members:
                unknown = members - champs_by_set[patch]
                if unknown:
                    issues.append(f"CROSS: set {patch} trait '{trait}' has members not in champions.csv: {sorted(unknown)}")

    return issues


def main():
    print("Validating output CSVs...")
    all_issues = []

    if os.path.exists(CHAMPIONS_CSV):
        issues = validate_champions(CHAMPIONS_CSV)
        print(f"  champions.csv: {len(issues)} issue(s)")
        all_issues.extend(("champions.csv", i) for i in issues)
    else:
        print(f"  champions.csv: NOT FOUND")
        all_issues.append(("champions.csv", "FILE NOT FOUND"))

    if os.path.exists(TRAITS_CSV):
        issues = validate_traits(TRAITS_CSV)
        print(f"  traits.csv: {len(issues)} issue(s)")
        all_issues.extend(("traits.csv", i) for i in issues)
    else:
        print(f"  traits.csv: NOT FOUND")
        all_issues.append(("traits.csv", "FILE NOT FOUND"))

    if os.path.exists(CHAMPIONS_CSV) and os.path.exists(TRAITS_CSV):
        issues = cross_validate(CHAMPIONS_CSV, TRAITS_CSV)
        print(f"  cross-validation: {len(issues)} issue(s)")
        all_issues.extend(("cross", i) for i in issues)

    if all_issues:
        for source, issue in all_issues:
            print(f"    [{source}] {issue}")
    else:
        print("  All checks passed!")

    print("Done")


if __name__ == "__main__":
    main()

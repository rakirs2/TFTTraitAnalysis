import json
import os
import sys
from urllib.request import urlopen, Request

CDRAGON_URL = "https://raw.communitydragon.org/pbe/cdragon/tft/en_us.json"
OUT_PATH = "raw/cdragon_traits.json"

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}


def fetch_json(url):
    req = Request(url, headers=HEADERS)
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def extract_breakpoints(data):
    """Extract (set_number, trait_name) -> [breakpoints] from CDragon data."""
    sets = data.get("sets", {})
    result = {}

    for set_key, set_info in sets.items():
        try:
            set_num = int(set_key)
        except ValueError:
            continue

        traits = set_info.get("traits", [])
        for trait in traits:
            name = trait.get("name")
            if not name:
                continue
            effects = trait.get("effects", [])
            breakpoints = sorted(set(
                e["minUnits"] for e in effects
                if isinstance(e, dict) and "minUnits" in e
            ))
            key = (set_num, name)
            result[key] = breakpoints

    return result


def main():
    os.makedirs("raw", exist_ok=True)

    print("Fetching CDragon TFT data...")
    data = fetch_json(CDRAGON_URL)

    breakpoints = extract_breakpoints(data)
    print(f"  Sets found: {sorted(set(s for s, _ in breakpoints))}")

    # Convert to serializable format: dict with string keys
    output = {}
    for (set_num, trait_name), bps in breakpoints.items():
        key = f"{set_num}:{trait_name}"
        output[key] = bps

    with open(OUT_PATH, "w") as f:
        json.dump(output, f, indent=2)

    print(f"  Trait breakpoint records: {len(output)}")
    print(f"  Saved to {OUT_PATH}")

    # Show sample
    for i, (key, bps) in enumerate(sorted(output.items())):
        if i >= 5:
            break
        print(f"    {key}: {bps}")

    print("Done")


if __name__ == "__main__":
    main()

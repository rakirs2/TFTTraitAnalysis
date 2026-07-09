import json
import os
import re
import sys
from urllib.request import urlopen

BASE = "https://tftset16.com"
OUT_DIR = "raw"


def fetch(url):
    with urlopen(url, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="replace")


HTML_ENTITY_RE = re.compile(r'&[a-zA-Z]+;')


def unescape_html(text):
    """Basic HTML entity unescaping."""
    replacements = {
        "&amp;": "&",
        "&lt;": "<",
        "&gt;": ">",
        "&quot;": '"',
        "&#39;": "'",
        "&#x27;": "'",
        "&#x2F;": "/",
    }
    for entity, char in replacements.items():
        text = text.replace(entity, char)
    return text


def parse_champions(html):
    champions = []
    for m in re.finditer(r'<a[^>]*href="/champions/([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        block = m.group(0)

        name_m = re.search(r'<h3[^>]*>(.*?)</h3>', block)
        if not name_m:
            continue
        name = unescape_html(re.sub(r'<[^>]+>', '', name_m.group(1)).strip())

        cost_m = re.search(r'(\d+)\s*<!--\s*-->\s*Cost', block)
        cost = int(cost_m.group(1)) if cost_m else None

        trait_section = re.search(
            r'<div[^>]*class="[^"]*flex-wrap[^"]*gap-2[^"]*"[^>]*>(.*?)</div>',
            block, re.S
        )
        traits = []
        if trait_section:
            traits = [
                unescape_html(re.sub(r'<[^>]+>', '', t).strip())
                for t in re.findall(r'<span[^>]*>(.*?)</span>', trait_section.group(1))
            ]

        champions.append({"patch": 16, "champion": name, "cost": cost, "traits": traits})

    return champions


def parse_traits(html):
    # Find the grid start (after "Showing X of Y traits")
    idx = html.find("Showing")
    if idx < 0:
        print("  WARNING: Could not find 'Showing' text")
        return []

    # Find the grid opening div
    grid_start = html.find('class="grid grid-cols-1', idx)
    if grid_start < 0:
        print("  WARNING: Could not find grid")
        return []
    grid_start = html.rfind("<div ", 0, grid_start)

    # Find grid end: look for <footer or twice that or the end of the main content
    footer_idx = html.find("<footer", grid_start)
    grid_end = footer_idx if footer_idx > 0 else len(html)

    grid_html = html[grid_start:grid_end]

    # Split into individual trait cards by the bg-gradient-to-br opening tag
    sep = '<div class="bg-gradient-to-br'
    card_parts = grid_html.split(sep)
    # card_parts[0] is before the first card (the opening grid div)
    # Each subsequent part starts with attributes of the card's div

    traits = []
    for part in card_parts[1:]:
        # Reconstruct the full card
        card_html = sep + part

        # Name from <h3>
        name_m = re.search(r'<h3[^>]*>(.*?)</h3>', card_html)
        if not name_m:
            continue
        name = unescape_html(re.sub(r'<[^>]+>', '', name_m.group(1)).strip())
        if name.lower() in ("tftset16.com", "quick links", "information"):
            continue

        # Breakpoints from span circles with w-8 class
        breakpoints = sorted(set(
            int(b) for b in re.findall(
                r'<span[^>]*class="[^"]*w-8[^"]*"[^>]*>(\d+)</span>',
                card_html
            )
        ))

        # Members from champion image alt texts
        members = []
        for alt in re.findall(
            r'<img[^>]*alt="([^"]+)"[^>]*src="/images/champions/', card_html
        ):
            clean = unescape_html(alt.strip())
            if clean:
                members.append(clean)
        members = list(dict.fromkeys(members))

        traits.append({
            "patch": 16,
            "trait": name,
            "breakpoints": breakpoints,
            "members": members,
            "n_champions": len(members),
        })

    return traits


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    print("Scraping set 16 from tftset16.com...")

    print("  Fetching champions...")
    html = fetch(f"{BASE}/champions")
    champions = parse_champions(html)
    print(f"  Champions: {len(champions)}")

    print("  Fetching traits...")
    html = fetch(f"{BASE}/traits")
    traits = parse_traits(html)
    print(f"  Traits: {len(traits)}")

    data = {"units": champions, "traits": traits}
    with open(os.path.join(OUT_DIR, "set_16.json"), "w") as f:
        json.dump(data, f, indent=2)

    if champions:
        print(f"  Sample champion: {champions[0]}")
    if traits:
        print(f"  Sample trait: {traits[0]}")
        if len(traits) >= 2:
            print(f"  Sample trait 2: {traits[1]}")

    print("Done")


if __name__ == "__main__":
    main()

import json
import os
import re
import sys
from html import unescape as html_unescape
from playwright.sync_api import sync_playwright

BASE = "https://tactics.tools"
OUT_DIR = "raw"

STAT_TRAIT_ALT_SUBSTRINGS = [
    "attack damage", "ability power", "armor", "magic resist",
    "health", "mana", "attack speed", "crit chance", "dodge", "range",
]


def is_stat_trait(alt):
    lower = alt.lower()
    return any(word in lower for word in STAT_TRAIT_ALT_SUBSTRINGS)


def parse_units(html, set_id):
    champions = []
    hrefs = re.findall(r'href="(/info/set-\d+/units/[a-z0-9]+)"', html)
    seen = set()
    for href in hrefs:
        if href in seen:
            continue
        seen.add(href)

        pattern = re.compile(r'<a[^>]*href="' + re.escape(href) + r'"[^>]*>(.*?)</a>', re.S)
        m = pattern.search(html)
        if not m:
            continue
        a_block = m.group(0)

        name = None
        nm = re.search(r'<div[^>]*>([A-Za-z0-9\'. &;/-]+?)<div[^>]*class="[^"]*items-end[^"]*"', a_block)
        if nm:
            name = html_unescape(nm.group(1).strip())

        if not name:
            img_alt = re.search(r'<img[^>]*alt="([^"]+)"[^>]*class="[^"]*aspect-[^"]*object-cover', a_block)
            if img_alt:
                name = html_unescape(img_alt.group(1).strip())

        if not name:
            continue

        cost = None
        cost_m = re.search(r'(\d+)<img[^>]*alt="gold"', a_block)
        if cost_m:
            cost = int(cost_m.group(1))

        traits = []
        for alt in re.findall(r'<img[^>]*alt="([^"]+)"', a_block):
            if alt.endswith(" 0"):
                trait_name = alt[:-2].strip()
                if trait_name and not is_stat_trait(trait_name):
                    traits.append(trait_name)

        champions.append({
            "patch": set_id,
            "champion": name,
            "cost": cost,
            "traits": traits,
        })
    return champions


def parse_traits(html, set_id):
    traits = []
    # Use <h3> as the anchor for each trait; capture HTML from h3 to next h3
    # But first find a good container around the h3s
    h3_positions = [m.start() for m in re.finditer(r'<h3[^>]*>', html)]

    for i, pos in enumerate(h3_positions):
        h3_end = html.index("</h3>", pos) + 5
        h3_content = html[pos:h3_end]
        name = html_unescape(re.sub(r'<[^>]+>', '', h3_content).strip())

        # Define the search region: from this h3 to the next h3 (or end of file)
        if i + 1 < len(h3_positions):
            region_end = h3_positions[i + 1]
        else:
            region_end = min(pos + 10000, len(html))
        region = html[pos:region_end]

        breakpoints_raw = re.findall(r'\((\d+)\)', region)
        breakpoints = sorted(set(int(b) for b in breakpoints_raw))

        members = []
        for m_img in re.finditer(r'<img[^>]*alt="([^"]+)"[^>]*>', region):
            full_tag = m_img.group(0)
            alt = m_img.group(1).strip()
            if not alt or alt.endswith(" 0"):
                continue
            if 'width="14"' in full_tag:
                continue
            if is_stat_trait(alt):
                continue
            members.append(html_unescape(alt))

        traits.append({
            "patch": set_id,
            "trait": name,
            "breakpoints": breakpoints,
            "members": members,
            "n_champions": len(members),
        })
    return traits


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print("Scraping set 17...")
        data_17 = {"units": [], "traits": []}

        page.goto(f"{BASE}/info/units", timeout=30000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        data_17["units"] = parse_units(html, 17)
        print(f"  Units: {len(data_17['units'])}")

        page.goto(f"{BASE}/info/traits", timeout=30000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        data_17["traits"] = parse_traits(html, 17)
        print(f"  Traits: {len(data_17['traits'])}")

        with open(os.path.join(OUT_DIR, "set_17.json"), "w") as f:
            json.dump(data_17, f, indent=2)

        browser.close()

    print("Done")


if __name__ == "__main__":
    main()

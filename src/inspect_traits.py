import re
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto("https://tactics.tools/info/traits", timeout=30000, wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()

    # Count h3 tags
    h3s = re.findall(r'<h3[^>]*>', html)
    print(f"h3 opening tags: {len(h3s)}")
    for h in h3s[:5]:
        print(f"  {h}")

    # Full h3 content
    h3_content = re.findall(r'<h3[^>]*>(.*?)</h3>', html, re.S)
    print(f"\nh3 content blocks: {len(h3_content)}")
    for hc in h3_content[:10]:
        print(f"  '{re.sub(r'<[^>]+>', '', hc).strip()}'")

    # Check position-based approach
    h3_positions = [m.start() for m in re.finditer(r'<h3[^>]*>', html)]
    print(f"\nh3 positions count: {len(h3_positions)}")
    if len(h3_positions) > 1:
        pos = h3_positions[0]
        h3_end = html.index("</h3>", pos)
        h3_content = html[pos:h3_end]
        print(f"First h3 region ({pos} to {h3_end}):")
        print(h3_content[:200])
        
        # Region to next h3
        region_end = h3_positions[1]
        region = html[pos:region_end]
        print(f"\nRegion to next h3 ({len(region)} chars):")
        print(region[:500])

    browser.close()

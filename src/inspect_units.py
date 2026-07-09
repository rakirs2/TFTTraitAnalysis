import re
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto("https://tactics.tools/info/units", timeout=30000, wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()

    # Find the Aatrox unit block
    m = re.search(r'<a[^>]*href="/info/set-170/units/aatrox"[^>]*>(.*?)</a>', html, re.S)
    if m:
        block = m.group(0)
        print("Aatrox block:")
        print(block)
        print()

        # Extract ALL text between tags
        texts = re.findall(r'>([^<]+)<', block)
        print("All text fragments:")
        for t in texts:
            t = t.strip()
            if t:
                print(f"  '{t}'")
    else:
        print("Aatrox block not found")

    browser.close()

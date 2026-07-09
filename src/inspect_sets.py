import re, json
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # Check set 16 wrapped and tables pages
    for url, label in [
        ("https://tactics.tools/wrapped/set-16", "wrapped"),
        ("https://tactics.tools/info/set-16/tables/ixtal", "tables"),
    ]:
        try:
            page.goto(url, timeout=15000, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
            html = page.content()

            title_m = re.search(r"<title>(.*?)</title>", html)
            title = title_m.group(1) if title_m else "N/A"
            print(f"{label}: title=\"{title}\"")

            nd_m = re.search(r'__NEXT_DATA__[^>]*>(.*?)</script>', html, re.S)
            if nd_m:
                data = json.loads(nd_m.group(1))
                props = data.get("props", {}).get("pageProps", {})
                print(f"  pageProps keys: {list(props.keys())}")
                for k, v in props.items():
                    if isinstance(v, dict):
                        print(f"    {k}: dict keys={list(v.keys())[:10]}")
                        for k2, v2 in v.items():
                            if isinstance(v2, list):
                                print(f"      {k2}: list[{len(v2)}]")
                                if v2 and isinstance(v2[0], dict):
                                    print(f"        first item keys: {list(v2[0].keys())[:15]}")
                    elif isinstance(v, list):
                        print(f"    {k}: list[{len(v)}]")
                        if v and isinstance(v[0], dict):
                            print(f"      first item keys: {list(v[0].keys())[:15]}")
        except Exception as e:
            print(f"{label}: ERROR {e}")

    browser.close()

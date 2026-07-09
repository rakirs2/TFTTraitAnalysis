from playwright.sync_api import sync_playwright

responses = []

def capture(response):
    responses.append({
        "url": response.url,
        "status": response.status,
        "type": response.request.resource_type,
    })

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    page.on("response", capture)

    page.goto("https://tactics.tools/info/units", timeout=30000, wait_until="domcontentloaded")
    page.wait_for_timeout(8000)

    print("All captured responses:")
    xhr_count = 0
    for r in responses:
        if r["type"] in ("xhr", "fetch"):
            xhr_count += 1
            print(f"  [{r['status']}] {r['url'][:120]}")

    print(f"\nTotal XHR/fetch responses: {xhr_count}")

    # Check what data is available on the page
    print("\n--- Page state assessment ---")
    has_units = page.evaluate("() => document.querySelectorAll('[class*=\"unit\"]').length > 0")
    unit_elements = page.evaluate("() => document.querySelectorAll('[class*=\"unit\"]').length")
    print(f"Elements with 'unit' in class: {unit_elements}")
    
    # Try clicking on a set-16 related item if available
    # Look for a "Tools" dropdown link
    tools_links = page.query_selector_all("a:has-text('Tools')")
    print(f"Tools links found: {len(tools_links)}")

    browser.close()

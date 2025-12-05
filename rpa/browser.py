from playwright.sync_api import sync_playwright
def get_browser_context(cfg):
    headless = cfg["run"]["headless"]
    user_data_dir = cfg["paths"]["user_data_dir"]
    base_url = cfg["siigo"]["base_url"]
    pw = sync_playwright().start()
    browser = pw.chromium.launch_persistent_context(
        user_data_dir=user_data_dir,
        headless=headless,
        viewport={"width": 1536, "height": 960}
    )
    page = browser.new_page()
    page.set_default_timeout(cfg["siigo"]["timeouts"]["locator"])
    page.set_default_navigation_timeout(cfg["siigo"]["timeouts"]["page"])
    page.goto(base_url, wait_until="domcontentloaded")
    return browser, page

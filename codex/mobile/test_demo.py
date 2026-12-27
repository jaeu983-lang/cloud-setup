"""Run against the local --demo server only. No real account or clipboard."""
import argparse
import shutil
from playwright.sync_api import sync_playwright


def check(port):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--no-proxy-server"])
        page = browser.new_page(viewport={"width": 393, "height": 750}, is_mobile=True,
                                has_touch=True)
        page.set_default_timeout(8000)
        page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
            value: {writeText: async v => { window.matchesDemo =
                v === 'sk-ant-oat01-' + '0'.repeat(100) + '1_-ZZ'; }}
        });""")
        page.goto(f"http://127.0.0.1:{port}/renew/", wait_until="domcontentloaded")
        frame = page.frame_locator("iframe")
        frame.get_by_text("Demo: type demo").first.wait_for()
        page.locator("#copy").tap()
        page.get_by_text("발급된 토큰 한 개").wait_for()
        page.on("dialog", lambda dialog: dialog.accept("demo"))
        page.locator("#paste").tap()
        frame.get_by_text("demo", exact=True).first.wait_for()
        page.locator("#enter").tap()
        frame.get_by_text("Demo only").first.wait_for()
        page.locator("#copy").tap()
        page.get_by_text("복사 완료").wait_for()
        assert page.evaluate("window.matchesDemo === true")
        browser.close()
        print("모바일 붙여넣기·엔터·줄바꿈 제거·복사 확인 완료")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=3000)
    check(parser.parse_args().port)

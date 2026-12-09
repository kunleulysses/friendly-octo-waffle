"""Exercise the preview with Chromium, a local HTTP server and no external requests."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class PreviewServer(SimpleHTTPRequestHandler):
    def do_GET(self):
        prefix = "/friendly-octo-waffle/"
        if self.path.startswith(prefix):
            self.path = "/" + self.path[len(prefix):]
        if self.path == "/missing/deep/relic":
            self.send_response(404)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write((ROOT / "404.html").read_bytes())
        else:
            super().do_GET()

    def log_message(self, *args):
        pass


@contextmanager
def serve():
    handler = partial(PreviewServer, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()


def check(browser, origin, path, stored, initial_count="0", initial_total="$0", blocked=False):
    with browser.new_context() as context:
        if blocked:
            context.add_init_script("""Object.defineProperty(window, 'localStorage', {
                get() { throw new DOMException('Storage blocked', 'SecurityError'); }
            });""")
        elif stored == "STORAGE_FULL":
            context.add_init_script("""Object.defineProperty(Storage.prototype, 'setItem', {
                value() { throw new DOMException('Storage full', 'QuotaExceededError'); }
            });""")
        elif stored is not None:
            context.add_init_script("localStorage.setItem('wo', " + json.dumps(stored) + ");")
        page = context.new_page()
        errors = []
        outbound = []
        page.on("pageerror", lambda err: errors.append(str(err)))

        def local_only(route):
            if urlsplit(route.request.url).netloc != urlsplit(origin).netloc:
                outbound.append(route.request.url)
                route.abort()
            else:
                route.continue_()

        page.route("**/*", local_only)
        response = page.goto(origin + path)
        assert response.status == (404 if "/missing/" in path else 200)
        assert page.locator(".card").count() == 10
        assert page.locator("img").evaluate_all("images => images.every(img => img.complete && img.naturalWidth > 0)")
        art_path = "/friendly-octo-waffle/sprite.webp" if path.startswith("/friendly-octo-waffle/") else "/sprite.webp"
        assert page.locator(".sprite").first.evaluate("el => getComputedStyle(el).backgroundImage") == f'url("{origin}{art_path}")'
        assert page.locator("#count").inner_text() == initial_count
        assert page.locator("#total").inner_text() == initial_total
        page.locator("#open").click()
        assert page.locator("#cart").evaluate("el => el.classList.contains('open')")
        page.locator(".carthead button").click()
        page.locator(".add").first.click()
        assert page.locator("#count").inner_text() == str(int(initial_count) + 1)
        page.locator(".carthead button").click()
        page.locator("#set button").click()
        assert page.locator("#total").inner_text() == "$" + str(int(initial_total[1:]) + 48)
        page.locator(".foot button").click()
        page.get_by_role("button", name="Complete preview order").click()
        assert page.get_by_text("Preview order complete.").is_visible()
        assert page.locator("#count").inner_text() == "0"
        assert not errors and not outbound, (errors, outbound)


def main():
    executable = os.environ.get("CHROMIUM_PATH")
    with serve() as origin, sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=executable)
        for entry in ("/index.html", "/404.html"):
            check(browser, origin, entry, "{bad json")
            check(browser, origin, entry, '{"invalid":"shape"}')
            check(browser, origin, entry, '[null,{"i":99,"q":2},{"i":1,"q":2},{"i":1,"q":3}]', "5", "$30")
            check(browser, origin, entry, None, blocked=True)
            check(browser, origin, entry, "STORAGE_FULL")
        for entry in ("/missing/deep/relic", "/friendly-octo-waffle/missing/deep/relic"):
            check(browser, origin, entry, None)
        with browser.new_context() as context:
            page = context.new_page()
            page.goto(origin + "/index.html")
            page.locator(".add").first.click()
            page.goto(origin + "/404.html")
            assert page.locator("#count").inner_text() == "1"
            page.locator("#open").click()
            page.get_by_role("button", name="Remove").click()
            page.reload()
            assert page.locator("#count").inner_text() == "0"
        browser.close()
    print("Verified both storefronts, saved and blocked carts, local artwork and nested fallbacks.")


if __name__ == "__main__":
    main()

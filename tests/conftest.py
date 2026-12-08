from http.server import ThreadingHTTPServer
from threading import Thread

import pytest
from playwright.sync_api import sync_playwright

from server import Handler


@pytest.fixture(scope='session')
def shop_url():
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}'
        finally:
            server.shutdown()
            thread.join()


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def browser_page(browser):
    page = browser.new_page()
    yield page
    page.close()

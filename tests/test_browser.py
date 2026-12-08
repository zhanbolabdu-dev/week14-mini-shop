from playwright.sync_api import expect


def test_17_browser_search_and_order(shop_url, browser_page):
    browser_page.goto(shop_url)
    expect(browser_page.get_by_role('heading', name='Mini Shop')).to_be_visible()
    browser_page.locator('#query').fill('MOUSE')
    browser_page.locator('#search').click()

    products = browser_page.locator('#products li')
    expect(products).to_have_count(1)
    expect(products).to_contain_text('Mouse')
    browser_page.locator('#product').select_option('2')
    browser_page.locator('#quantity').fill('2')
    browser_page.locator('#buy').click()
    expect(browser_page.locator('#result')).to_have_text('Total: 10000 KZT')


def test_18_browser_explains_empty_search(shop_url, browser_page):
    browser_page.goto(shop_url)
    browser_page.locator('#query').fill('unknown')
    browser_page.locator('#search').click()

    expect(browser_page.locator('#products li')).to_have_count(0)
    expect(browser_page.get_by_text('Тауар табылмады.', exact=True)).to_be_visible()


def test_21_browser_opens_lab_results(shop_url, browser_page):
    browser_page.goto(shop_url)
    browser_page.get_by_role('link', name='Работа №15').click()

    expect(browser_page.get_by_role('heading', name='Работа №15')).to_be_visible()
    expect(browser_page.locator('#tests-passed')).to_have_text('20 из 20')
    expect(browser_page.locator('#coverage')).to_have_text('96,77%')
    expect(browser_page.locator('#test-results tbody tr')).to_have_count(20)
    browser_page.get_by_role('link', name='В магазин').click()
    expect(browser_page.get_by_role('heading', name='Mini Shop')).to_be_visible()

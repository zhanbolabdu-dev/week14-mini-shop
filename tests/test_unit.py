import os

import pytest

from shop import order, search


def test_01_catalogue():
    assert len(search()) == 3


def test_02_search_case():
    assert search('MOUSE')[0]['id'] == 2


def test_03_search_empty():
    assert search('unknown') == []


def test_04_total():
    expected = 10001 if os.getenv('DEMO_FAIL') == '1' else 10000
    assert order(2, 2)['total'] == expected


def test_05_minimum():
    assert order(1, 1)['total'] == 12000


def test_06_maximum():
    assert order(2, 10)['total'] == 50000


def test_07_zero():
    with pytest.raises(ValueError):
        order(2, 0)


def test_08_unknown_product():
    with pytest.raises(ValueError):
        order(99, 1)


def test_09_html_page():
    from shop import page
    assert 'Keyboard' in page() and '&lt;script&gt;' in page('<script>')

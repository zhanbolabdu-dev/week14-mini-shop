import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pytest


def submit_order(shop_url, payload):
    request = Request(
        f'{shop_url}/api/order',
        data=payload,
        headers={'Content-Type': 'application/json'},
    )
    return urlopen(request, timeout=5)


def test_10_api_catalogue(shop_url):
    with urlopen(f'{shop_url}/api/products', timeout=5) as response:
        assert response.status == 200
        assert response.headers.get_content_type() == 'application/json'
        assert json.load(response) == [
            {'id': 1, 'name': 'Keyboard', 'price': 12000},
            {'id': 2, 'name': 'Mouse', 'price': 5000},
            {'id': 3, 'name': 'Monitor', 'price': 65000},
        ]


def test_11_api_search(shop_url):
    with urlopen(f'{shop_url}/api/products?q=MoUsE', timeout=5) as response:
        assert response.status == 200
        assert json.load(response) == [{'id': 2, 'name': 'Mouse', 'price': 5000}]


def test_12_api_order_created(shop_url):
    with submit_order(shop_url, b'{"product_id": 2, "quantity": 2}') as response:
        assert response.status == 201
        assert json.load(response) == {'product': 'Mouse', 'quantity': 2, 'total': 10000}


def test_13_api_rejects_invalid_quantity(shop_url):
    for quantity in (0, 11, True, '2'):
        payload = json.dumps({'product_id': 2, 'quantity': quantity}).encode()
        with pytest.raises(HTTPError) as error:
            submit_order(shop_url, payload)
        with error.value as response:
            assert response.code == 400
            assert json.load(response) == {'error': 'Invalid order'}


def test_14_api_rejects_invalid_body(shop_url):
    for payload in (b'{', b''):
        with pytest.raises(HTTPError) as error:
            submit_order(shop_url, payload)
        with error.value as response:
            assert response.code == 400
            assert json.load(response) == {'error': 'Invalid order'}


def test_15_unknown_route_returns_404(shop_url):
    for data in (None, b''):
        with pytest.raises(HTTPError) as error:
            urlopen(f'{shop_url}/unknown', data=data, timeout=5)
        with error.value as response:
            assert response.code == 404
            assert json.load(response) == {'error': 'Not found'}


def test_16_form_calls_order_calculation(shop_url):
    data = urlencode({'product_id': 3, 'quantity': 1}).encode()
    with urlopen(f'{shop_url}/order', data=data, timeout=5) as response:
        assert response.status == 200
        assert response.headers.get_content_type() == 'text/html'
        assert '<p id="result">Total: 65000 KZT</p>' in response.read().decode()


def test_19_security_response_headers(shop_url):
    with urlopen(shop_url, timeout=5) as response:
        assert response.headers.get_content_type() == 'text/html'
        assert response.headers.get_content_charset() == 'utf-8'
        assert response.headers['X-Content-Type-Options'] == 'nosniff'
        directives = response.headers['Content-Security-Policy'].split('; ')
        assert {"default-src 'none'", "form-action 'self'", "frame-ancestors 'none'"} <= set(directives)

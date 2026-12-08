"""Educational online shop: catalogue and order calculation."""
from html import escape

PRODUCTS = {1: ('Keyboard', 12000), 2: ('Mouse', 5000), 3: ('Monitor', 65000)}


def search(query=''):
    return [{'id': i, 'name': name, 'price': price}
            for i, (name, price) in PRODUCTS.items()
            if query.casefold() in name.casefold()]


def order(product_id, quantity):
    if type(product_id) is not int or product_id not in PRODUCTS:
        raise ValueError('Unknown product')
    if type(quantity) is not int or not 1 <= quantity <= 10:
        raise ValueError('Quantity must be 1–10')
    name, price = PRODUCTS[product_id]
    return {'product': name, 'quantity': quantity, 'total': price * quantity}


def page(query='', message=''):
    items = ''.join(f'<li>{escape(p["name"])} — {p["price"]} KZT</li>' for p in search(query))
    empty_message = '<p role="status">Тауар табылмады.</p>' if not items else ''
    return f'''<!doctype html><html lang="kk"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mini Shop</title><style>body{{font:18px Arial;max-width:720px;margin:40px auto;padding:20px}}input,select,button{{padding:10px;margin:5px}}section{{padding:15px;background:#edf3fa;margin:15px 0}}nav a{{display:inline-block;padding:9px 14px;border:1px solid #ccdbea;border-radius:8px;color:#184e78;background:#edf3fa;text-underline-offset:3px}}</style>
<h1>Mini Shop</h1><nav><a href="/qa" lang="ru">Работа №15</a></nav><section><h2>Тауарлар</h2>
<form method="get" action="/"><input id="query" name="q" value="{escape(query, quote=True)}" placeholder="Search"><button id="search">Іздеу</button></form>
<ul id="products">{items}</ul>{empty_message}</section><section><h2>Тапсырыс</h2>
<form method="post" action="/order"><select id="product" name="product_id"><option value="1">Keyboard</option><option value="2">Mouse</option><option value="3">Monitor</option></select><input id="quantity" name="quantity" type="number" min="1" max="10" value="1" required><button id="buy">Есептеу</button></form>
<p id="result">{escape(message)}</p></section></html>'''

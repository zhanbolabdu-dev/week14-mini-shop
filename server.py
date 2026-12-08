"""Local HTTP service; no third-party runtime dependencies."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
from xml.etree.ElementTree import ParseError

from qa import report_page
from shop import order, page, search


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type='application/json; charset=utf-8'):
        data = (json.dumps(body, ensure_ascii=False) if isinstance(body, (dict, list)) else body).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        q = parse_qs(url.query).get('q', [''])[0]
        if url.path == '/':
            self.send(200, page(q), 'text/html; charset=utf-8')
        elif url.path == '/qa':
            try:
                report = report_page()
            except (OSError, ParseError, KeyError, ValueError):
                self.send(503, 'Результаты работы №15 временно недоступны.', 'text/plain; charset=utf-8')
            else:
                self.send(200, report, 'text/html; charset=utf-8')
        elif url.path == '/api/products':
            self.send(200, search(q))
        else:
            self.send(404, {'error': 'Not found'})

    def do_POST(self):
        if self.path not in ('/api/order', '/order'):
            self.send(404, {'error': 'Not found'})
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 4096:
                raise ValueError('Invalid body size')
            raw = self.rfile.read(size).decode('utf-8')
            if self.path == '/order':
                fields = parse_qs(raw)
                data = {key: int(fields[key][0]) for key in ('product_id', 'quantity')}
            else:
                data = json.loads(raw)
            result = order(data['product_id'], data['quantity'])
        except (ValueError, KeyError, TypeError, UnicodeError):
            self.send(400, {'error': 'Invalid order'})
            return
        if self.path == '/order':
            self.send(200, page(message=f'Total: {result["total"]} KZT'), 'text/html; charset=utf-8')
        else:
            self.send(201, result)

    def log_message(self, fmt, *args):
        pass


if __name__ == '__main__':
    print('Mini Shop: http://127.0.0.1:8000')
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()

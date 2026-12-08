"""Display the recorded Lab 15 test results in Mini Shop."""
import json
from datetime import datetime
from html import escape
from pathlib import Path
from string import Template
from xml.etree.ElementTree import parse

APP_DIR = Path(__file__).resolve().parent
REPORT_DIR = Path('reports/labs-14-15/restored')
QA_ASSETS = (
    Path('qa.html'),
    REPORT_DIR / 'junit.xml',
    REPORT_DIR / 'coverage.xml',
    REPORT_DIR / 'performance.json',
    REPORT_DIR / 'static.json',
    REPORT_DIR / 'pipeline.json',
)
CASE_NAMES = {
    '01': 'Unit · Каталог целиком',
    '02': 'Unit · Поиск без учёта регистра',
    '03': 'Unit · Поиск без совпадений',
    '04': 'Unit · Расчёт суммы заказа',
    '05': 'Unit · Минимальное количество',
    '06': 'Unit · Максимальное количество',
    '07': 'Unit · Нулевое количество',
    '08': 'Unit · Неизвестный товар',
    '09': 'Unit · Экранирование HTML',
    '10': 'API · Список товаров',
    '11': 'API · Фильтр каталога',
    '12': 'API · Создание заказа',
    '13': 'API · Некорректное количество',
    '14': 'API · Некорректное тело запроса',
    '15': 'HTTP · Неизвестный маршрут',
    '16': 'Интеграция · Расчёт суммы из формы',
    '17': 'Системный · Поиск и заказ в Chromium',
    '18': 'Регрессия · Сообщение о пустой выдаче',
    '19': 'Безопасность · Заголовки CSP и nosniff',
    '20': 'Нагрузка · Параллельные запросы каталога',
}


def render_cases(suite):
    rows = []
    for case in sorted(suite.findall('testcase'), key=lambda case: case.attrib['name']):
        number, _, name = case.attrib['name'].removeprefix('test_').partition('_')
        if case.find('failure') is not None or case.find('error') is not None:
            status = 'Ошибка'
        elif case.find('skipped') is not None:
            status = 'Пропущен'
        else:
            status = 'Пройден'
        title = escape(CASE_NAMES.get(number, name.replace('_', ' ')))
        rows.append(f'<tr><th scope="row">{escape(number)}</th><td>{title}</td><td>{status}</td></tr>')
    return '\n'.join(rows)


def report_page():
    reports = APP_DIR / REPORT_DIR
    suite = parse(reports / 'junit.xml').find('testsuite')
    if suite is None:
        raise ValueError('Missing test suite')
    coverage = parse(reports / 'coverage.xml').getroot()
    performance = json.loads((reports / 'performance.json').read_text(encoding='utf-8'))
    analysis = json.loads((reports / 'static.json').read_text(encoding='utf-8'))
    pipeline = json.loads((reports / 'pipeline.json').read_text(encoding='utf-8'))
    total = int(suite.attrib['tests'])
    failed = int(suite.attrib['failures']) + int(suite.attrib['errors'])
    passed = total - failed - int(suite.attrib['skipped'])
    coverage_pct = f'{float(coverage.attrib["line-rate"]):.2%}'.replace('.', ',')
    p95 = f'{performance["p95_ms"]:.2f}'.replace('.', ',')
    date = datetime.fromisoformat(suite.attrib['timestamp']).strftime('%d.%m.%Y')
    template = Template((APP_DIR / 'qa.html').read_text(encoding='utf-8'))
    return template.substitute(
        date=date,
        passed=passed,
        total=total,
        failed=failed,
        coverage=coverage_pct,
        p95=p95,
        requests=int(performance['requests']),
        workers=int(performance['workers']),
        request_errors=int(performance['failures']),
        analysis_issues=len(analysis['issues']),
        gate='пройден' if pipeline['quality_gate_passed'] else 'отклонён',
        cases=render_cases(suite),
    )

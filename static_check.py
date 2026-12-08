"""Small, explicit AST analysis: syntax, unsafe calls, bare except, long functions."""
import ast
import json
import sys
from pathlib import Path

issues = []
paths = [Path('shop.py'), Path('server.py'), Path('qa.py')]
for path in paths:
    tree = ast.parse(path.read_text(encoding='utf-8'))
    for node in ast.walk(tree):
        issue = None
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {'eval', 'exec'}:
            issue = 'Unsafe dynamic evaluation'
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            issue = 'Bare except'
        elif isinstance(node, ast.FunctionDef) and node.end_lineno - node.lineno + 1 > 50:
            issue = 'Function longer than 50 lines'
        if issue:
            issues.append({'file': str(path), 'line': node.lineno, 'issue': issue})
report = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('reports/static.json')
report.parent.mkdir(parents=True, exist_ok=True)
result = {'files': len(paths), 'rules': 3, 'issues': issues}
report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2))
raise SystemExit(bool(issues))

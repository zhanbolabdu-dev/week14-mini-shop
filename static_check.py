"""Small, explicit AST analysis: syntax, unsafe calls, bare except, long functions."""
import ast
import json
from pathlib import Path

issues = []
for path in [Path('shop.py'), Path('server.py')]:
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
Path('reports').mkdir(exist_ok=True)
result = {'files': 2, 'rules': 3, 'issues': issues}
Path('reports/static.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps(result, indent=2))
raise SystemExit(bool(issues))

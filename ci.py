"""Run the same Mini Shop quality pipeline locally and in GitHub Actions."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from qa import QA_ASSETS

APP_FILES = ('shop.py', 'server.py', 'qa.py')


def run_stage(name, args, log, env):
    grouped = os.getenv('GITHUB_ACTIONS') == 'true'
    print(f'::group::{name}' if grouped else f'\n{name}', flush=True)
    result = subprocess.run(
        [sys.executable, *args], env=env, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        encoding='utf-8', errors='replace',
    )
    log.write_text(result.stdout, encoding='utf-8')
    print(result.stdout, end='')
    print(f'Exit code: {result.returncode}', flush=True)
    if grouped:
        print('::endgroup::', flush=True)
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo-fail', action='store_true', help='Intentionally fail TC-04')
    parser.add_argument('--reports-dir', type=Path, default=Path('reports/current'))
    args = parser.parse_args()
    reports = args.reports_dir.resolve()
    reports.mkdir(parents=True, exist_ok=True)
    for name in ('release.zip', 'junit.xml', 'coverage.xml', 'static.json', 'performance.json', 'pipeline.json'):
        (reports / name).unlink(missing_ok=True)
    env = {
        **os.environ,
        'DEMO_FAIL': '1' if args.demo_fail else '0',
        'LAB_REPORT_DIR': str(reports),
        'PYTHONUTF8': '1',
    }
    stages = {
        'build': run_stage('Build', ['-m', 'compileall', '-q', *APP_FILES], reports / 'build.log', env),
        'tests': run_stage('Tests and coverage', [
            '-m', 'pytest', '-v', '--cov=shop', '--cov=server', '--cov=qa', '--cov-report=term-missing',
            '--cov-fail-under=90', f'--cov-report=xml:{reports / "coverage.xml"}',
            f'--junitxml={reports / "junit.xml"}',
        ], reports / 'pytest.log', env),
        'ast_analysis': run_stage('Static analysis (AST)', [
            'static_check.py', str(reports / 'static.json'),
        ], reports / 'static.log', env),
        'ruff': run_stage('Static analysis (Ruff)', [
            '-m', 'ruff', 'check', *APP_FILES, 'tests', 'ci.py', 'static_check.py',
        ], reports / 'ruff.log', env),
    }
    passed = all(code == 0 for code in stages.values())
    print(f'\nQuality Gate: {"PASSED" if passed else "FAILED"}', flush=True)
    if passed:
        with ZipFile(reports / 'release.zip', 'w', ZIP_DEFLATED) as release:
            for path in (*APP_FILES, *QA_ASSETS):
                release.write(path)
        print('Deploy: release.zip created', flush=True)
    summary = {'demo_fail': args.demo_fail, 'stage_exit_codes': stages, 'quality_gate_passed': passed}
    (reports / 'pipeline.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())

import json
from pathlib import Path

REPORT = Path(__file__).resolve().parents[1] / 'reports' / 'model_comparison.json'


if __name__ == '__main__':
    if not REPORT.exists():
        raise SystemExit('No report found. Train models first.')
    print(json.dumps(json.loads(REPORT.read_text(encoding='utf-8')), indent=2))

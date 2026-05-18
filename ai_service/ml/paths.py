from pathlib import Path

from django.conf import settings

AI_ROOT = settings.BASE_DIR / 'ai_artifacts'
DATA_DIR = AI_ROOT / 'data'
MODELS_DIR = AI_ROOT / 'models'
REPORTS_DIR = AI_ROOT / 'reports'
SRC_DIR = AI_ROOT / 'src'

DATA_FILE = DATA_DIR / 'data_user500.csv'
MODEL_META_FILE = MODELS_DIR / 'model_best_meta.json'
COMPARISON_REPORT = REPORTS_DIR / 'model_comparison.json'
HISTORY_REPORT = REPORTS_DIR / 'training_history.json'


def ensure_ai_dirs():
    for path in [DATA_DIR, MODELS_DIR, REPORTS_DIR, SRC_DIR]:
        path.mkdir(parents=True, exist_ok=True)

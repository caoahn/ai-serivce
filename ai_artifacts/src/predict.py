import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django

django.setup()

from ai_service.ml.predictor import predict_next_action


if __name__ == '__main__':
    actions = sys.argv[1:] or ['view', 'click', 'view']
    print(predict_next_action(actions))

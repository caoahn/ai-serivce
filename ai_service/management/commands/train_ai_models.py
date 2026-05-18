from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from ai_service.ml.dependencies import dependency_error_payload, missing_ml_dependencies
from ai_service.ml.paths import DATA_FILE
from ai_service.ml.training import train_all_models


class Command(BaseCommand):
    help = 'Train RNN, LSTM, and BiLSTM behavior models from ai_artifacts/data/data_user500.csv.'

    def add_arguments(self, parser):
        parser.add_argument('--epochs', type=int, default=10)
        parser.add_argument('--sequence-length', type=int, default=7)
        parser.add_argument('--batch-size', type=int, default=64)
        parser.add_argument('--learning-rate', type=float, default=0.003)
        parser.add_argument('--csv-path', type=str, default=str(DATA_FILE))

    def handle(self, *args, **options):
        missing = missing_ml_dependencies()
        if missing:
            payload = dependency_error_payload()
            raise CommandError(f"{payload['detail']} Missing: {', '.join(missing)}. Run: {payload['install_recommended']}")

        result = train_all_models(
            csv_path=Path(options['csv_path']),
            sequence_length=options['sequence_length'],
            epochs=options['epochs'],
            batch_size=options['batch_size'],
            learning_rate=options['learning_rate'],
        )
        self.stdout.write(self.style.SUCCESS(f"Best model: {result['best_model']}"))
        self.stdout.write(self.style.SUCCESS(f"Saved: {result['model_best']}"))

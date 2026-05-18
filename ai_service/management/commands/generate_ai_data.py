from django.core.management.base import BaseCommand
from django.test import RequestFactory

from ai_service.views import GenerateDataView


class Command(BaseCommand):
    help = 'Generate ai_artifacts/data/data_user500.csv for local AI training.'

    def add_arguments(self, parser):
        parser.add_argument('--users', type=int, default=500)
        parser.add_argument('--min-behaviors', type=int, default=8)

    def handle(self, *args, **options):
        request = RequestFactory().post(
            '/api/ai/generate-data/',
            data={'user_count': options['users'], 'min_behaviors': options['min_behaviors']},
            content_type='application/json',
        )
        response = GenerateDataView.as_view()(request)
        self.stdout.write(self.style.SUCCESS(str(response.data)))

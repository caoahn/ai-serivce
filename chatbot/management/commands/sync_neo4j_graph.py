from django.core.management.base import BaseCommand, CommandError

from chatbot.knowledge_graph import GraphUnavailable, sync_graph


class Command(BaseCommand):
    help = 'Sync products, categories, behaviors, and orders to Neo4j Knowledge Graph.'

    def add_arguments(self, parser):
        parser.add_argument('--no-csv', action='store_true', help='Do not import ai_artifacts/data/data_user500.csv.')
        parser.add_argument('--reset', action='store_true', help='Clear Neo4j before syncing.')

    def handle(self, *args, **options):
        try:
            result = sync_graph(include_csv=not options['no_csv'], reset=options['reset'])
        except GraphUnavailable as exc:
            raise CommandError(str(exc)) from exc
        except Exception as exc:
            raise CommandError(f'Neo4j sync failed: {exc}') from exc
        self.stdout.write(self.style.SUCCESS(str(result)))

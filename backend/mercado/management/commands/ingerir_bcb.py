from datetime import date

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from mercado.ingestao import bcb


class Command(BaseCommand):
    help = 'Importa Selic, CDI e IPCA do Banco Central (RN10). Só fora do ambiente local.'

    def add_arguments(self, parser):
        parser.add_argument('--anos', type=int, default=5, help='Quantos anos de histórico (padrão: 5).')

    def handle(self, *args, **opcoes):
        # Localhost usa só dados fictícios (decisão do autor, plano.md item 5).
        if settings.DEBUG:
            raise CommandError(
                'Em ambiente local os dados são simulados: use `simular_mercado`. '
                'Dados reais só são importados com DJANGO_DEBUG=0.'
            )
        hoje = date.today()
        inicio = hoje.replace(year=hoje.year - opcoes['anos'])
        total = bcb.ingerir(inicio, hoje)
        self.stdout.write(self.style.SUCCESS(f'{total} registros processados de {inicio} a {hoje}.'))

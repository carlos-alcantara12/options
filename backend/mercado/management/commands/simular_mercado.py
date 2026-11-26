from django.core.management.base import BaseCommand, CommandError

from mercado import simulacao


class Command(BaseCommand):
    help = 'Gera dados SIMULADOS para desenvolvimento local (RN12). Não roda fora do modo debug.'

    def add_arguments(self, parser):
        parser.add_argument('--dias', type=int, default=5 * 365, help='Histórico de cotações em dias corridos.')
        parser.add_argument('--seed', type=int, default=42, help='Semente do gerador (mesma semente, mesmos dados).')

    def handle(self, *args, **opcoes):
        try:
            contagem = simulacao.simular(dias=opcoes['dias'], seed=opcoes['seed'])
        except simulacao.SimulacaoNaoPermitida as exc:
            raise CommandError(str(exc))
        self.stdout.write(self.style.WARNING('DADOS SIMULADOS. Não representam mercado real.'))
        self.stdout.write(self.style.SUCCESS(
            f"Ativos: {contagem['ativos']} | cotações: {contagem['cotacoes']} | "
            f"balanços: {contagem['balancos']} | informes FII: {contagem['informes']}"
        ))

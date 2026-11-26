from datetime import date
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from . import simulacao
from .models import Ativo, Balanco, Cotacao, Fonte, IndicadorMacro, InformeFII, TituloTesouro
from .serializers import AVISO_SIMULADO_LOCAL


@override_settings(DEBUG=True)
class SimulacaoTests(TestCase):
    def test_gera_ativos_cotacoes_e_balancos_marcados_como_simulados(self):
        simulacao.simular(dias=30, hoje=date(2026, 11, 26))

        self.assertEqual(Ativo.objects.count(), 8)  # 5 ações + 3 FII
        self.assertTrue(Cotacao.objects.exists())
        self.assertTrue(Cotacao.objects.filter(simulada=True).exists())
        self.assertFalse(Cotacao.objects.filter(simulada=False).exists())  # RN12
        self.assertEqual(Balanco.objects.filter(fonte__tipo=Fonte.Tipo.PROTOTIPO).count(), 10)
        self.assertEqual(InformeFII.objects.count(), 36)
        self.assertTrue(IndicadorMacro.objects.exists())  # Selic, CDI e IPCA simulados
        self.assertEqual(TituloTesouro.objects.count(), 3)
        self.assertFalse(IndicadorMacro.objects.exclude(fonte__tipo=Fonte.Tipo.PROTOTIPO).exists())
        self.assertFalse(TituloTesouro.objects.exclude(fonte__tipo=Fonte.Tipo.PROTOTIPO).exists())

    def test_apaga_dados_reais_antes_de_gerar(self):  # "todos os dados fictícios" em localhost
        real = Fonte.objects.create(nome='Banco Central', tipo=Fonte.Tipo.PUBLICA)
        IndicadorMacro.objects.create(nome='selic', data_referencia=date(2026, 1, 1), valor=1, fonte=real)
        simulacao.simular(dias=30, hoje=date(2026, 11, 26))
        self.assertFalse(IndicadorMacro.objects.filter(fonte=real).exists())
        self.assertFalse(IndicadorMacro.objects.exclude(fonte__tipo=Fonte.Tipo.PROTOTIPO).exists())

    def test_macro_api_sinaliza_dado_simulado(self):  # RN12
        simulacao.simular(dias=30, hoje=date(2026, 11, 26))
        dados = APIClient().get('/api/mercado/macro/').json()
        self.assertEqual(dados['aviso_simulado'], AVISO_SIMULADO_LOCAL)

    def test_cotacoes_nao_caem_no_fim_de_semana(self):
        simulacao.simular(dias=30, hoje=date(2026, 11, 26))
        datas = Cotacao.objects.values_list('data', flat=True)
        self.assertTrue(all(d.weekday() < 5 for d in datas))

    def test_mesma_semente_gera_mesmos_precos(self):
        simulacao.simular(dias=30, seed=7, hoje=date(2026, 11, 26))
        primeiro = list(Cotacao.objects.order_by('ativo__codigo', 'data').values_list('fechamento', flat=True))
        simulacao.simular(dias=30, seed=7, hoje=date(2026, 11, 26))
        segundo = list(Cotacao.objects.order_by('ativo__codigo', 'data').values_list('fechamento', flat=True))
        self.assertEqual(primeiro, segundo)

    def test_reexecutar_nao_duplica(self):
        simulacao.simular(dias=30, hoje=date(2026, 11, 26))
        contagem_1 = Cotacao.objects.count()
        simulacao.simular(dias=30, hoje=date(2026, 11, 26))
        self.assertEqual(Cotacao.objects.count(), contagem_1)
        self.assertEqual(Ativo.objects.count(), 8)

    def test_api_sinaliza_dado_simulado(self):  # RN12
        simulacao.simular(dias=30, hoje=date(2026, 11, 26))
        dados = APIClient().get('/api/mercado/ativos/PETR4/').json()
        self.assertEqual(dados['aviso'], AVISO_SIMULADO_LOCAL)


class SimulacaoBloqueadaTests(TestCase):
    @override_settings(DEBUG=False)
    def test_recusa_fora_do_modo_debug(self):  # RN12: nunca gerar simulado em produção
        with self.assertRaises(simulacao.SimulacaoNaoPermitida):
            simulacao.simular(dias=30)
        self.assertEqual(Cotacao.objects.count(), 0)

    @override_settings(DEBUG=False)
    def test_comando_mostra_erro_fora_do_modo_debug(self):
        with self.assertRaises(CommandError):
            call_command('simular_mercado', '--dias', '30', stdout=StringIO())

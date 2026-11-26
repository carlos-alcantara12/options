from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Ativo, Balanco, Cotacao, Fonte, IndicadorMacro


class MercadoAPITests(TestCase):
    def setUp(self):
        cache.clear()
        self.api = APIClient()
        self.cvm = Fonte.objects.create(nome='CVM', tipo=Fonte.Tipo.PUBLICA)
        self.proto = Fonte.objects.create(nome='Protótipo', tipo=Fonte.Tipo.PROTOTIPO)
        self.acao = Ativo.objects.create(codigo='PETR4', tipo=Ativo.Tipo.ACAO, nome='Petrobras')
        self.fii = Ativo.objects.create(codigo='MXRF11', tipo=Ativo.Tipo.FII, nome='Maxi Renda')
        Cotacao.objects.create(ativo=self.acao, data=date(2026, 11, 20), fechamento=Decimal('10'),
                               simulada=True, fonte=self.proto)
        Balanco.objects.create(ativo=self.acao, periodo='2025-ANUAL', numero_acoes=1000,
                               lucro_liquido=Decimal('500'), patrimonio_liquido=Decimal('2000'),
                               divida_liquida=Decimal('800'), dividendos_pagos=Decimal('100'),
                               fonte=self.cvm, atualizado_em=date(2026, 3, 1))

    def _logar(self):
        usuario = get_user_model().objects.create_user(email='a@example.com', password='senha-forte-123',
                                                       nome='Ana')
        usuario.email_confirmado = True
        usuario.save()
        self.api.force_login(usuario)

    def test_lista_ativos_e_publica_com_aviso_legal(self):
        resposta = self.api.get('/api/mercado/ativos/')
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.json()['resultados']), 2)
        self.assertIn('aviso_legal', resposta.json())  # RN24

    def test_filtro_por_tipo(self):
        resposta = self.api.get('/api/mercado/ativos/?tipo=fii')
        codigos = [a['codigo'] for a in resposta.json()['resultados']]
        self.assertEqual(codigos, ['MXRF11'])

    def test_detalhe_publico_traz_cotacao_simulada_e_fonte(self):  # RN07, RN12
        dados = self.api.get('/api/mercado/ativos/petr4/').json()
        self.assertTrue(dados['cotacao']['simulada'])
        self.assertEqual(dados['balanco']['fonte']['nome'], 'CVM')
        self.assertNotIn('indicadores', dados)  # RN23

    def test_codigo_inexistente_retorna_404(self):  # RN16
        resposta = self.api.get('/api/mercado/ativos/XXXX3/')
        self.assertEqual(resposta.status_code, 404)
        self.assertEqual(resposta.json()['detail'], 'Ativo não encontrado.')

    def test_indicadores_exigem_login(self):  # RN19, RN23
        resposta = self.api.get('/api/mercado/ativos/PETR4/indicadores/')
        self.assertIn(resposta.status_code, (401, 403))

    def test_indicadores_com_login_retornam_formula_e_valor(self):
        self._logar()
        indicadores = {i['codigo']: i for i in self.api.get('/api/mercado/ativos/PETR4/indicadores/').json()['indicadores']}
        self.assertEqual(indicadores['pl']['valor'], 20)
        self.assertIn('÷', indicadores['pl']['formula'])
        self.assertIsNone(indicadores['dy']['motivo'])

    def test_indicadores_de_fii_sao_recusados(self):
        self._logar()
        resposta = self.api.get('/api/mercado/ativos/MXRF11/indicadores/')
        self.assertEqual(resposta.status_code, 400)

    def test_macro_mostra_ultimo_valor_com_fonte_e_data(self):  # RN10
        bc = Fonte.objects.create(nome='Banco Central', tipo=Fonte.Tipo.PUBLICA)
        IndicadorMacro.objects.create(nome='selic', data_referencia=date(2026, 11, 1), valor=Decimal('14.75'), fonte=bc)
        IndicadorMacro.objects.create(nome='selic', data_referencia=date(2026, 11, 20), valor=Decimal('14.50'), fonte=bc)
        selic = self.api.get('/api/mercado/macro/').json()['resultados'][0]
        self.assertEqual(selic['valor'], 14.5)
        self.assertEqual(selic['data_referencia'], '2026-11-20')
        self.assertEqual(selic['fonte']['nome'], 'Banco Central')

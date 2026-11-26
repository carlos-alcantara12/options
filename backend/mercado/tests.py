from datetime import date
from decimal import Decimal

from django.test import TestCase

from . import services
from .models import Ativo, Balanco, Cotacao, Fonte
from .serializers import AtivoDetalheSerializer


class MercadoBase(TestCase):
    def setUp(self):
        self.cvm = Fonte.objects.create(nome='CVM', tipo=Fonte.Tipo.PUBLICA)
        self.proto = Fonte.objects.create(nome='Protótipo', tipo=Fonte.Tipo.PROTOTIPO)
        self.acao = Ativo.objects.create(codigo='PETR4', tipo=Ativo.Tipo.ACAO, nome='Petrobras')

    def cotacao(self, preco, simulada=True):
        return Cotacao.objects.create(ativo=self.acao, data=date(2026, 11, 20), fechamento=Decimal(preco),
                                      simulada=simulada, fonte=self.proto)

    def balanco(self, periodo='2025-ANUAL', **campos):
        base = dict(ativo=self.acao, periodo=periodo, numero_acoes=1000, lucro_liquido=Decimal('500'),
                    patrimonio_liquido=Decimal('2000'), divida_liquida=Decimal('800'),
                    dividendos_pagos=Decimal('100'), fonte=self.cvm, atualizado_em=date(2026, 3, 1))
        base.update(campos)
        return Balanco.objects.create(**base)

    def indicador(self, codigo):
        return next(i for i in services.indicadores_acao(self.acao) if i.codigo == codigo)


class BuscaTests(MercadoBase):
    def test_busca_ignora_caixa(self):
        self.assertEqual(services.buscar_ativo('petr4'), self.acao)

    def test_codigo_inexistente_vira_ativo_nao_encontrado(self):  # RN16
        with self.assertRaises(services.AtivoNaoEncontrado) as ctx:
            services.buscar_ativo('XXXX3')
        self.assertEqual(str(ctx.exception), services.MSG_ATIVO_NAO_ENCONTRADO)


class IndicadoresTests(MercadoBase):
    def test_valores_calculados_com_formula(self):
        self.cotacao('10')  # valor de mercado = 10 * 1000 = 10.000
        self.balanco()
        self.assertEqual(self.indicador('pl').valor, Decimal('20'))         # 10000 / 500
        self.assertEqual(self.indicador('pvp').valor, Decimal('5'))         # 10000 / 2000
        self.assertEqual(self.indicador('dy').valor, Decimal('0.01'))       # 100 / 10000
        self.assertEqual(self.indicador('roe').valor, Decimal('0.25'))      # 500 / 2000
        self.assertEqual(self.indicador('divida_pl').valor, Decimal('0.4')) # 800 / 2000
        self.assertIn('÷', self.indicador('pl').formula)

    def test_lucro_negativo_vira_nd_com_explicacao(self):  # RN13, RN14
        self.cotacao('10')
        self.balanco(lucro_liquido=Decimal('-50'))
        pl = self.indicador('pl')
        self.assertIsNone(pl.valor)
        self.assertIn('RN14', pl.motivo)

    def test_sem_balanco_todos_nd_com_aviso(self):  # RN15
        self.cotacao('10')
        resultados = services.indicadores_acao(self.acao)
        self.assertEqual(len(resultados), 5)
        self.assertTrue(all(r.valor is None and r.motivo for r in resultados))

    def test_pl_usa_lucro_anual_mesmo_com_trimestre_mais_recente(self):
        # Regressão: o trimestral mais novo (lucro 100) não pode entrar no P/L.
        self.cotacao('10')
        self.balanco(periodo='2025-ANUAL', atualizado_em=date(2026, 3, 1), lucro_liquido=Decimal('500'))
        self.balanco(periodo='2026-T3', atualizado_em=date(2026, 11, 1), lucro_liquido=Decimal('100'))
        self.assertEqual(self.indicador('pl').valor, Decimal('20'))  # 10000 / 500

    def test_dividend_yield_exige_balanco_anual(self):
        self.cotacao('10')
        self.balanco(periodo='2026-T3')
        self.assertIsNone(self.indicador('dy').valor)

    def test_sem_numero_de_acoes_nao_calcula_valor_de_mercado(self):
        self.cotacao('10')
        self.balanco(numero_acoes=None)
        self.assertIsNone(self.indicador('pvp').valor)
        self.assertIn('número de ações', self.indicador('pvp').motivo)


class DetalheSerializerTests(MercadoBase):
    def test_cotacao_simulada_traz_aviso_e_fonte(self):  # RN07, RN12
        self.cotacao('10', simulada=True)
        self.balanco()
        dados = AtivoDetalheSerializer(self.acao).data
        self.assertTrue(dados['cotacao']['simulada'])
        self.assertIn('simulada', dados['cotacao']['aviso'])
        self.assertEqual(dados['cotacao']['fonte']['nome'], 'Protótipo')
        self.assertEqual(dados['balanco']['fonte']['nome'], 'CVM')

    def test_ativo_sem_balanco_traz_aviso_rn15(self):
        self.cotacao('10')
        dados = AtivoDetalheSerializer(self.acao).data
        self.assertIsNone(dados['balanco'])
        self.assertIsNotNone(dados['aviso'])

    def test_indicadores_nao_aparecem_no_detalhe_publico(self):  # RN23 / RN17
        self.balanco()
        self.assertNotIn('indicadores', AtivoDetalheSerializer(self.acao).data)

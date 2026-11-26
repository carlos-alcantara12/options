"""Dados simulados para desenvolvimento em localhost (RN12).

Os dados são fictícios: preços, balanços e informes são gerados com um gerador
determinístico. Os códigos seguem a nomenclatura de mercado, mas nada aqui representa
preço ou balanço real. A geração só roda com DEBUG ligado e tudo fica marcado com a
fonte "Simulada (localhost)", que a API sinaliza como aviso.
"""
import random
from datetime import date, timedelta
from decimal import Decimal

from django.conf import settings
from django.db import transaction

from .models import Ativo, Balanco, Cotacao, Fonte, IndicadorMacro, InformeFII, TituloTesouro

NOME_FONTE_SIMULADA = 'Simulada (localhost)'

ATIVOS_ACAO = [
    ('PETR4', 'Petrobras PN', 'Petróleo, gás e biocombustíveis'),
    ('VALE3', 'Vale ON', 'Mineração'),
    ('ITUB4', 'Itaú Unibanco PN', 'Bancos'),
    ('BBDC4', 'Bradesco PN', 'Bancos'),
    ('ABEV3', 'Ambev ON', 'Bebidas'),
]
ATIVOS_FII = [
    ('MXRF11', 'Maxi Renda', 'Híbrido'),
    ('HGLG11', 'CGHG Log', 'Logística'),
    ('KNRI11', 'Kinea Renda Imobiliária', 'Híbrido'),
]


class SimulacaoNaoPermitida(Exception):
    pass


def _fonte_simulada():
    fonte, _ = Fonte.objects.get_or_create(
        nome=NOME_FONTE_SIMULADA,
        defaults={'tipo': Fonte.Tipo.PROTOTIPO, 'url_ou_referencia': 'gerado localmente'},
    )
    return fonte


def _dias_uteis(inicio, fim):
    dia = inicio
    while dia <= fim:
        if dia.weekday() < 5:
            yield dia
        dia += timedelta(days=1)


@transaction.atomic
def simular(*, dias=5 * 365, seed=42, hoje=None):
    """Gera ativos, cotações diárias, balanços e informes simulados. Refaz os dados simulados do zero."""
    if not settings.DEBUG:
        raise SimulacaoNaoPermitida(
            'Dados simulados só podem ser gerados em ambiente local (DJANGO_DEBUG=1). RN12.'
        )

    rng = random.Random(seed)
    hoje = hoje or date.today()
    fonte = _fonte_simulada()

    # Idempotente. Em localhost, TODO o dado de mercado é fictício: apaga o existente
    # (inclusive dados de fontes reais que tenham sido carregados) e gera de novo.
    Cotacao.objects.all().delete()
    Balanco.objects.all().delete()
    InformeFII.objects.all().delete()
    IndicadorMacro.objects.all().delete()
    TituloTesouro.objects.all().delete()

    contagem = {'ativos': 0, 'cotacoes': 0, 'balancos': 0, 'informes': 0, 'macro': 0, 'titulos': 0}

    for codigo, nome, setor in ATIVOS_ACAO:
        ativo, _ = Ativo.objects.update_or_create(
            codigo=codigo,
            defaults={'tipo': Ativo.Tipo.ACAO, 'nome': nome, 'setor': setor},
        )
        contagem['ativos'] += 1
        contagem['cotacoes'] += _gerar_cotacoes(ativo, fonte, rng, hoje, dias, preco_inicial=rng.uniform(10, 60))
        contagem['balancos'] += _gerar_balancos(ativo, fonte, rng, hoje)

    for codigo, nome, setor in ATIVOS_FII:
        ativo, _ = Ativo.objects.update_or_create(
            codigo=codigo,
            defaults={'tipo': Ativo.Tipo.FII, 'nome': nome, 'setor': setor},
        )
        contagem['ativos'] += 1
        contagem['cotacoes'] += _gerar_cotacoes(ativo, fonte, rng, hoje, dias, preco_inicial=rng.uniform(80, 130))
        contagem['informes'] += _gerar_informes(ativo, fonte, rng, hoje)

    contagem['macro'] = _gerar_macro(fonte, rng, hoje, anos=max(1, dias // 365))
    contagem['titulos'] = _gerar_titulos(fonte, rng, hoje)
    return contagem


def _gerar_cotacoes(ativo, fonte, rng, hoje, dias, preco_inicial):
    preco = Decimal(str(round(preco_inicial, 2)))
    linhas = []
    for dia in _dias_uteis(hoje - timedelta(days=dias), hoje):
        variacao = Decimal(str(round(rng.gauss(0, 0.015), 4)))
        preco = max(Decimal('0.01'), (preco * (1 + variacao)).quantize(Decimal('0.0001')))
        linhas.append(Cotacao(ativo=ativo, data=dia, fechamento=preco, atraso_minutos=30,
                              simulada=True, fonte=fonte))
    Cotacao.objects.bulk_create(linhas, batch_size=1000)
    return len(linhas)


def _gerar_balancos(ativo, fonte, rng, hoje):
    criados = 0
    for ano in (hoje.year - 2, hoje.year - 1):
        Balanco.objects.create(
            ativo=ativo,
            periodo=f'{ano}-ANUAL',
            numero_acoes=rng.randint(500_000_000, 5_000_000_000),
            lucro_liquido=Decimal(rng.randint(-200, 20_000)) * Decimal('1000000'),
            patrimonio_liquido=Decimal(rng.randint(10_000, 400_000)) * Decimal('1000000'),
            divida_liquida=Decimal(rng.randint(0, 300_000)) * Decimal('1000000'),
            dividendos_pagos=Decimal(rng.randint(0, 15_000)) * Decimal('1000000'),
            fonte=fonte,
            atualizado_em=date(ano + 1, 3, 31),
        )
        criados += 1
    return criados


def _gerar_informes(ativo, fonte, rng, hoje):
    criados = 0
    for meses_atras in range(12):
        ano = hoje.year
        mes = hoje.month - meses_atras
        while mes <= 0:
            mes += 12
            ano -= 1
        InformeFII.objects.create(
            ativo=ativo,
            mes_referencia=f'{ano}-{mes:02d}',
            valor_patrimonial_cota=Decimal(str(round(rng.uniform(80, 130), 4))),
            dividend_yield_mes=Decimal(str(round(rng.uniform(0.5, 1.1), 4))),
            vacancia=Decimal(str(round(rng.uniform(2, 12), 4))),
            patrimonio_liquido=Decimal(rng.randint(200, 3000)) * Decimal('1000000'),
            fonte=fonte,
        )
        criados += 1
    return criados


def _gerar_macro(fonte, rng, hoje, anos):
    """Selic, CDI e IPCA simulados, um ponto por mês (fictícios)."""
    criados = 0
    selic = Decimal(str(round(rng.uniform(9.0, 14.0), 2)))
    inicio = hoje.replace(year=hoje.year - anos, day=1)
    mes = inicio
    while mes <= hoje:
        if rng.random() < 0.2:  # reuniões: a Selic muda de vez em quando
            selic = max(Decimal('2.00'), selic + Decimal(str(rng.choice([-0.5, -0.25, 0.25, 0.5]))))
        cdi = selic - Decimal('0.10')
        ipca = Decimal(str(round(max(-0.2, rng.gauss(0.4, 0.15)), 2)))
        IndicadorMacro.objects.create(nome='selic', data_referencia=mes, valor=selic, fonte=fonte)
        IndicadorMacro.objects.create(nome='cdi', data_referencia=mes, valor=cdi, fonte=fonte)
        IndicadorMacro.objects.create(nome='ipca', data_referencia=mes, valor=ipca, fonte=fonte)
        criados += 3
        mes = (mes.replace(day=28) + timedelta(days=4)).replace(day=1)
    return criados


def _gerar_titulos(fonte, rng, hoje):
    """Títulos do Tesouro Direto simulados, todos na data de referência de hoje (fictícios)."""
    titulos = [
        ('Tesouro Selic 2029', TituloTesouro.Tipo.POS_FIXADO, hoje.year + 3, Decimal('0.10')),
        ('Tesouro IPCA+ 2035', TituloTesouro.Tipo.INFLACAO, hoje.year + 9, Decimal('6.20')),
        ('Tesouro Prefixado 2027', TituloTesouro.Tipo.PREFIXADO, hoje.year + 1, Decimal('13.20')),
    ]
    for nome, tipo, ano_venc, taxa in titulos:
        TituloTesouro.objects.create(
            nome=nome,
            tipo=tipo,
            vencimento=date(ano_venc, 1, 1),
            taxa=taxa,
            preco_unitario=Decimal(str(round(rng.uniform(800, 4000), 2))),
            data_referencia=hoje,
            fonte=fonte,
        )
    return len(titulos)

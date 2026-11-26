"""Consultas e cálculos de dados de mercado (RN07 a RN21)."""
from dataclasses import dataclass
from decimal import Decimal

from .models import Ativo, IndicadorMacro, InformeFII, TituloTesouro

MSG_ATIVO_NAO_ENCONTRADO = 'Ativo não encontrado.'  # RN16
MSG_SEM_BALANCO = 'Sem balanço disponível para este ativo (RN15).'
MSG_SEM_ANUAL = 'Sem balanço anual (lucro e dividendos de 12 meses) disponível.'


class AtivoNaoEncontrado(Exception):
    pass


@dataclass
class IndicadorValor:
    """Um indicador da RN19. `valor` é None quando não pode ser calculado (RN13, RN14)."""
    codigo: str
    nome: str
    valor: Decimal | None
    formula: str
    motivo: str | None = None


# ---------- Consultas ----------

def buscar_ativo(codigo):
    ativo = Ativo.objects.filter(codigo__iexact=codigo.strip()).first()
    if ativo is None:
        raise AtivoNaoEncontrado(MSG_ATIVO_NAO_ENCONTRADO)
    return ativo


def listar_ativos(*, tipo=None, busca=None):
    qs = Ativo.objects.all()
    if tipo:
        qs = qs.filter(tipo=tipo)
    if busca:
        termo = busca.strip()
        qs = qs.filter(codigo__icontains=termo) | qs.filter(nome__icontains=termo)
    return qs.distinct()


def ultima_cotacao(ativo):
    return ativo.cotacoes.select_related('fonte').order_by('-data').first()


def ultimo_balanco(ativo):
    """Último balanço, trimestral ou anual. Usado para patrimônio e dívida (posição na data)."""
    return ativo.balancos.select_related('fonte').order_by('-atualizado_em', '-id').first()


def ultimo_balanco_anual(ativo):
    """Último balanço anual. Usado para lucro e dividendos, que são de 12 meses (RN19)."""
    return (
        ativo.balancos.select_related('fonte')
        .filter(periodo__endswith='ANUAL')
        .order_by('-atualizado_em', '-id')
        .first()
    )


def ultimo_informe_fii(ativo):
    return ativo.informes_fii.select_related('fonte').order_by('-mes_referencia', '-id').first()


def indicadores_macro_atuais():
    """Último valor de Selic, CDI e IPCA (RN10)."""
    resultado = []
    for nome in IndicadorMacro.Nome.values:
        registro = (
            IndicadorMacro.objects.filter(nome=nome)
            .select_related('fonte').order_by('-data_referencia').first()
        )
        if registro is not None:
            resultado.append(registro)
    return resultado


def titulos_tesouro_atuais():
    """Títulos da data de referência mais recente (RN18)."""
    ultima = TituloTesouro.objects.order_by('-data_referencia').values_list('data_referencia', flat=True).first()
    if ultima is None:
        return TituloTesouro.objects.none()
    return TituloTesouro.objects.filter(data_referencia=ultima).select_related('fonte')


# ---------- Indicadores fundamentalistas (RN19, com login) ----------

def _nd(codigo, nome, formula, motivo):
    return IndicadorValor(codigo=codigo, nome=nome, valor=None, formula=formula, motivo=motivo)


def indicadores_acao(ativo):
    """P/L, P/VP, dividend yield, ROE e dívida líquida/patrimônio, com fórmula e motivo quando n/d.

    Lucro e dividendos vêm do último balanço anual (12 meses). Patrimônio, dívida e
    número de ações vêm do último balanço, que é a posição mais recente.
    """
    balanco = ultimo_balanco(ativo)
    if balanco is None:
        return [
            _nd('pl', 'P/L', 'Preço ÷ lucro por ação', MSG_SEM_BALANCO),
            _nd('pvp', 'P/VP', 'Preço ÷ valor patrimonial por ação', MSG_SEM_BALANCO),
            _nd('dy', 'Dividend yield', 'Dividendos anuais ÷ valor de mercado', MSG_SEM_BALANCO),
            _nd('roe', 'ROE', 'Lucro líquido ÷ patrimônio líquido', MSG_SEM_BALANCO),
            _nd('divida_pl', 'Dívida líquida / patrimônio', 'Dívida líquida ÷ patrimônio líquido', MSG_SEM_BALANCO),
        ]

    anual = ultimo_balanco_anual(ativo)
    cotacao = ultima_cotacao(ativo)
    preco = cotacao.fechamento if cotacao else None
    acoes = balanco.numero_acoes
    pl = balanco.patrimonio_liquido
    divida = balanco.divida_liquida
    lucro = anual.lucro_liquido if anual else None
    dividendos = anual.dividendos_pagos if anual else None
    valor_mercado = preco * acoes if (preco is not None and acoes) else None

    sem_mercado = None if valor_mercado is not None else 'Falta cotação ou número de ações para calcular o valor de mercado.'
    sem_anual = None if anual is not None else MSG_SEM_ANUAL
    resultados = []

    # P/L (RN14: lucro negativo ou zero vira n/d com explicação)
    if sem_mercado or sem_anual:
        resultados.append(_nd('pl', 'P/L', 'Preço ÷ lucro por ação', sem_mercado or sem_anual))
    elif lucro is None:
        resultados.append(_nd('pl', 'P/L', 'Preço ÷ lucro por ação', 'Lucro não informado no balanço anual.'))
    elif lucro <= 0:
        resultados.append(_nd(
            'pl', 'P/L', 'Preço ÷ lucro por ação',
            'Lucro negativo ou zero: o P/L não tem significado nesse caso (RN14).',
        ))
    else:
        resultados.append(IndicadorValor('pl', 'P/L', valor_mercado / lucro, 'Preço ÷ lucro por ação'))

    # P/VP
    if sem_mercado:
        resultados.append(_nd('pvp', 'P/VP', 'Preço ÷ valor patrimonial por ação', sem_mercado))
    elif pl is None or pl <= 0:
        resultados.append(_nd('pvp', 'P/VP', 'Preço ÷ valor patrimonial por ação',
                              'Patrimônio líquido não informado ou negativo.'))
    else:
        resultados.append(IndicadorValor('pvp', 'P/VP', valor_mercado / pl, 'Preço ÷ valor patrimonial por ação'))

    # Dividend yield
    formula_dy = 'Dividendos anuais ÷ valor de mercado'
    if sem_mercado or sem_anual:
        resultados.append(_nd('dy', 'Dividend yield', formula_dy, sem_mercado or sem_anual))
    elif dividendos is None:
        resultados.append(_nd('dy', 'Dividend yield', formula_dy, 'Dividendos não informados no balanço anual.'))
    else:
        resultados.append(IndicadorValor('dy', 'Dividend yield', dividendos / valor_mercado, formula_dy))

    # ROE
    formula_roe = 'Lucro líquido anual ÷ patrimônio líquido'
    if sem_anual:
        resultados.append(_nd('roe', 'ROE', formula_roe, sem_anual))
    elif lucro is None or pl is None or pl <= 0:
        resultados.append(_nd('roe', 'ROE', formula_roe,
                              'Lucro não informado, ou patrimônio líquido ausente ou negativo.'))
    else:
        resultados.append(IndicadorValor('roe', 'ROE', lucro / pl, formula_roe))

    # Dívida líquida / patrimônio
    if divida is None or pl is None or pl <= 0:
        resultados.append(_nd('divida_pl', 'Dívida líquida / patrimônio',
                              'Dívida líquida ÷ patrimônio líquido',
                              'Dívida ou patrimônio líquido não informado, ou patrimônio negativo.'))
    else:
        resultados.append(IndicadorValor('divida_pl', 'Dívida líquida / patrimônio',
                                         divida / pl, 'Dívida líquida ÷ patrimônio líquido'))
    return resultados

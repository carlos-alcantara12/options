"""Ingestão de Selic, CDI e IPCA pela API pública do Banco Central (SGS). RN10."""
import json
import urllib.parse
import urllib.request
from datetime import date, datetime
from decimal import Decimal

from ..models import Fonte, IndicadorMacro

URL_SGS = 'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?{query}'

# Código da série no SGS -> nome do indicador.
# Atenção às unidades: 11 e 12 são taxas DIÁRIAS (% ao dia); por isso não são usadas.
SERIES = {
    432: IndicadorMacro.Nome.SELIC,  # Meta Selic, % ao ano
    4389: IndicadorMacro.Nome.CDI,   # CDI anualizado (base 252), % ao ano
    433: IndicadorMacro.Nome.IPCA,   # IPCA, variação % no mês
}


def buscar_serie(codigo, inicio, fim):
    """Devolve a lista [{'data': 'dd/mm/aaaa', 'valor': '13.75'}, ...] da série."""
    query = urllib.parse.urlencode({
        'formato': 'json',
        'dataInicial': inicio.strftime('%d/%m/%Y'),
        'dataFinal': fim.strftime('%d/%m/%Y'),
    })
    url = URL_SGS.format(codigo=codigo, query=query)
    with urllib.request.urlopen(url, timeout=30) as resposta:  # noqa: S310 (URL fixa, https)
        return json.loads(resposta.read().decode('utf-8'))


def ingerir(inicio, fim, buscar=buscar_serie):
    """Grava ou atualiza as séries. Devolve a quantidade de registros processados."""
    fonte, _ = Fonte.objects.get_or_create(
        nome='Banco Central',
        defaults={'tipo': Fonte.Tipo.PUBLICA, 'url_ou_referencia': 'https://api.bcb.gov.br/dados/serie/'},
    )
    total = 0
    for codigo, nome in SERIES.items():
        for linha in buscar(codigo, inicio, fim):
            data_ref = datetime.strptime(linha['data'], '%d/%m/%Y').date()
            IndicadorMacro.objects.update_or_create(
                nome=nome,
                data_referencia=data_ref,
                defaults={'valor': Decimal(linha['valor']), 'fonte': fonte},
            )
            total += 1
    return total

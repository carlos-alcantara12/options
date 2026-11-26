from datetime import date
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from .ingestao import bcb
from .models import Fonte, IndicadorMacro


def buscar_falso(codigo, inicio, fim):
    dados = {
        432: [{'data': '19/11/2026', 'valor': '14.50'}, {'data': '20/11/2026', 'valor': '14.50'}],
        4389: [{'data': '19/11/2026', 'valor': '14.40'}],
        433: [{'data': '01/10/2026', 'valor': '0.25'}],
    }
    return dados[codigo]


class IngestaoLocalTests(TestCase):
    @override_settings(DEBUG=True)
    def test_comando_recusa_em_localhost(self):  # em localhost só dados fictícios
        with self.assertRaises(CommandError):
            call_command('ingerir_bcb', '--anos', '1', stdout=StringIO())
        self.assertEqual(IndicadorMacro.objects.count(), 0)


class IngestaoBCBTests(TestCase):
    def test_grava_series_com_fonte(self):
        total = bcb.ingerir(date(2026, 1, 1), date(2026, 11, 26), buscar=buscar_falso)
        self.assertEqual(total, 4)
        self.assertEqual(IndicadorMacro.objects.filter(nome='selic').count(), 2)
        self.assertEqual(Fonte.objects.get(nome='Banco Central').tipo, Fonte.Tipo.PUBLICA)

    def test_reexecutar_nao_duplica(self):  # idempotência por (nome, data)
        bcb.ingerir(date(2026, 1, 1), date(2026, 11, 26), buscar=buscar_falso)
        bcb.ingerir(date(2026, 1, 1), date(2026, 11, 26), buscar=buscar_falso)
        self.assertEqual(IndicadorMacro.objects.count(), 4)
        self.assertEqual(IndicadorMacro.objects.get(nome='ipca').valor, Decimal('0.25'))

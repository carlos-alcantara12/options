from django.db import models

from .ativo import Ativo
from .fonte import Fonte


class Balanco(models.Model):
    """Dados da CVM de uma ação por período (RN08, RN19)."""

    ativo = models.ForeignKey(
        Ativo, on_delete=models.CASCADE, related_name='balancos',
        limit_choices_to={'tipo': Ativo.Tipo.ACAO},
    )
    periodo = models.CharField(max_length=10)  # ex.: 2026-T3 ou 2025-ANUAL
    # Número de ações do período (CVM). Necessário para P/L, P/VP e dividend yield (RN19).
    numero_acoes = models.PositiveBigIntegerField(null=True, blank=True)
    # Só os campos usados pelos indicadores da RN19 (decisão validada em modelo.md).
    lucro_liquido = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    patrimonio_liquido = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    divida_liquida = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    dividendos_pagos = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    fonte = models.ForeignKey(Fonte, on_delete=models.PROTECT, related_name='balancos')
    atualizado_em = models.DateField()  # data da coleta

    class Meta:
        verbose_name = 'balanço'
        verbose_name_plural = 'balanços'
        constraints = [
            models.UniqueConstraint(fields=['ativo', 'periodo'], name='balanco_unico_por_periodo'),
        ]

    def __str__(self):
        return f'{self.ativo} · {self.periodo}'

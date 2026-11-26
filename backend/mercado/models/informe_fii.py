from django.db import models

from .ativo import Ativo
from .fonte import Fonte


class InformeFII(models.Model):
    """Dados mensais de um fundo imobiliário, publicados na CVM (RN09)."""

    ativo = models.ForeignKey(
        Ativo, on_delete=models.CASCADE, related_name='informes_fii',
        limit_choices_to={'tipo': Ativo.Tipo.FII},
    )
    mes_referencia = models.CharField(max_length=7)  # ex.: 2026-10
    valor_patrimonial_cota = models.DecimalField(max_digits=20, decimal_places=4, null=True, blank=True)
    dividend_yield_mes = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    vacancia = models.DecimalField(max_digits=7, decimal_places=4, null=True, blank=True)
    patrimonio_liquido = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    fonte = models.ForeignKey(Fonte, on_delete=models.PROTECT, related_name='informes_fii')

    class Meta:
        verbose_name = 'informe mensal de FII'
        verbose_name_plural = 'informes mensais de FII'
        constraints = [
            models.UniqueConstraint(fields=['ativo', 'mes_referencia'], name='informe_unico_por_mes'),
        ]

    def __str__(self):
        return f'{self.ativo} · {self.mes_referencia}'

from django.db import models

from .fonte import Fonte


class IndicadorMacro(models.Model):
    """Séries públicas de Selic, CDI e IPCA (RN10)."""

    class Nome(models.TextChoices):
        SELIC = 'selic', 'Selic'
        CDI = 'cdi', 'CDI'
        IPCA = 'ipca', 'IPCA'

    nome = models.CharField(max_length=10, choices=Nome.choices)
    data_referencia = models.DateField()
    valor = models.DecimalField(max_digits=12, decimal_places=6)
    fonte = models.ForeignKey(Fonte, on_delete=models.PROTECT, related_name='indicadores_macro')

    class Meta:
        verbose_name = 'indicador macroeconômico'
        verbose_name_plural = 'indicadores macroeconômicos'
        ordering = ['nome', '-data_referencia']
        constraints = [
            models.UniqueConstraint(fields=['nome', 'data_referencia'], name='indicador_unico_por_data'),
        ]

    def __str__(self):
        return f'{self.get_nome_display()} · {self.data_referencia:%d/%m/%Y}'

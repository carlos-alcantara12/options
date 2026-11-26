from django.db import models

from .ativo import Ativo
from .fonte import Fonte


class Cotacao(models.Model):
    """Fechamento diário de um ativo (RN11, RN12). Sem cotação intradiária."""

    ativo = models.ForeignKey(Ativo, on_delete=models.CASCADE, related_name='cotacoes')
    data = models.DateField()
    fechamento = models.DecimalField(max_digits=20, decimal_places=4)
    atraso_minutos = models.PositiveSmallIntegerField(default=30)  # 30 no MVP (etapa 2)
    # True enquanto a fonte for simulada: impede publicar dado fictício sem marcação (RN12).
    simulada = models.BooleanField(default=True)
    fonte = models.ForeignKey(Fonte, on_delete=models.PROTECT, related_name='cotacoes')

    class Meta:
        verbose_name = 'cotação'
        verbose_name_plural = 'cotações'
        ordering = ['-data']
        constraints = [
            models.UniqueConstraint(fields=['ativo', 'data'], name='cotacao_unica_por_dia'),
        ]

    def __str__(self):
        return f'{self.ativo} · {self.data:%d/%m/%Y}'

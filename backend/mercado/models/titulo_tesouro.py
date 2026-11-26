from django.db import models

from .fonte import Fonte


class TituloTesouro(models.Model):
    """Títulos do Tesouro Direto (RN18)."""

    class Tipo(models.TextChoices):
        POS_FIXADO = 'pos_fixado', 'Pós-fixado'
        INFLACAO = 'inflacao', 'Inflação'
        PREFIXADO = 'prefixado', 'Prefixado'

    nome = models.CharField(max_length=150)  # ex.: Tesouro Selic 2029
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    vencimento = models.DateField()
    taxa = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    preco_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    data_referencia = models.DateField()
    fonte = models.ForeignKey(Fonte, on_delete=models.PROTECT, related_name='titulos_tesouro')

    class Meta:
        verbose_name = 'título do Tesouro Direto'
        verbose_name_plural = 'títulos do Tesouro Direto'
        ordering = ['vencimento', 'nome']
        constraints = [
            models.UniqueConstraint(
                fields=['nome', 'data_referencia'], name='titulo_unico_por_data'),
        ]

    def __str__(self):
        return f'{self.nome} · {self.data_referencia:%d/%m/%Y}'

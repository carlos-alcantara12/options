from django.db import models


class Ativo(models.Model):
    """Item negociado ou de referência: ação, FII, título do Tesouro ou índice."""

    class Tipo(models.TextChoices):
        ACAO = 'acao', 'Ação'
        FII = 'fii', 'Fundo imobiliário'
        TITULO_TESOURO = 'titulo_tesouro', 'Título do Tesouro'
        INDICE = 'indice', 'Índice'

    codigo = models.CharField(max_length=12, unique=True)  # ex.: PETR4, MXRF11, IBOV (RN16)
    tipo = models.CharField(max_length=16, choices=Tipo.choices)
    nome = models.CharField(max_length=150)
    setor = models.CharField(max_length=120, blank=True)  # ações e FII
    ativo_na_b3 = models.BooleanField(default=True)  # RN01

    class Meta:
        verbose_name = 'ativo'
        verbose_name_plural = 'ativos'
        ordering = ['codigo']

    def __str__(self):
        return self.codigo

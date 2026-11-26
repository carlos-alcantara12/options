from django.db import models


class Fonte(models.Model):
    """Origem de cada dado exibido (RN07)."""

    class Tipo(models.TextChoices):
        PUBLICA = 'publica', 'Pública'
        LICENCIADA = 'licenciada', 'Licenciada'
        PROTOTIPO = 'prototipo', 'Protótipo'

    nome = models.CharField(max_length=120)  # ex.: CVM, Banco Central, Tesouro Nacional
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    url_ou_referencia = models.CharField(max_length=500, blank=True)

    class Meta:
        verbose_name = 'fonte'
        verbose_name_plural = 'fontes'

    def __str__(self):
        return self.nome

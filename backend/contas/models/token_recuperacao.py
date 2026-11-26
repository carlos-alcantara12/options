from django.conf import settings
from django.db import models


class TokenRecuperacao(models.Model):
    """Link enviado por e-mail: confirmação de cadastro (RN25) ou recuperação de senha (RN26).
    O token em si não é guardado, só o hash."""

    class Finalidade(models.TextChoices):
        CONFIRMACAO_EMAIL = 'confirmacao_email', 'Confirmação de e-mail'
        RECUPERACAO_SENHA = 'recuperacao_senha', 'Recuperação de senha'

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tokens_recuperacao',
    )
    finalidade = models.CharField(max_length=20, choices=Finalidade.choices)
    hash_token = models.CharField(max_length=128, unique=True)
    expira_em = models.DateTimeField()  # validade curta (RN26)
    usado_em = models.DateTimeField(null=True, blank=True)  # nulo se ainda não usado

    class Meta:
        verbose_name = 'token de recuperação'
        verbose_name_plural = 'tokens de recuperação'

    def __str__(self):
        return f'Token de {self.usuario_id} (expira em {self.expira_em:%d/%m/%Y %H:%M})'

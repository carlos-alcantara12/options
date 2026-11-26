"""Regras de cadastro, confirmação de e-mail, login e recuperação de senha (RN25 a RN27)."""
import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import TokenRecuperacao, Usuario

Finalidade = TokenRecuperacao.Finalidade

# Mensagens genéricas: não revelam se o e-mail existe (diagramas/03).
MSG_LOGIN_INVALIDO = 'E-mail ou senha incorretos.'
MSG_BLOQUEADO = 'Acesso temporariamente bloqueado por excesso de tentativas. Tente mais tarde.'
MSG_NAO_CONFIRMADO = 'Confirme seu e-mail antes de entrar.'
MSG_TOKEN_INVALIDO = 'Este link é inválido ou expirou.'

# Hash usado para gastar o mesmo tempo quando o e-mail não existe (evita descobrir contas por tempo de resposta).
_HASH_FICTICIO = make_password('senha-ficticia-para-tempo-constante')


class ErroAutenticacao(Exception):
    """Login recusado. A mensagem é segura para mostrar ao usuário."""


class TokenInvalido(Exception):
    """Link de confirmação ou recuperação inválido, usado ou expirado."""


def _normalizar_email(email):
    return email.strip().lower()


def _hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _emitir_token(usuario, finalidade, validade):
    """Cria um token novo e invalida os anteriores da mesma finalidade. Devolve o token em texto puro."""
    agora = timezone.now()
    TokenRecuperacao.objects.filter(
        usuario=usuario, finalidade=finalidade, usado_em__isnull=True,
    ).update(usado_em=agora)

    token = secrets.token_urlsafe(32)
    TokenRecuperacao.objects.create(
        usuario=usuario,
        finalidade=finalidade,
        hash_token=_hash_token(token),
        expira_em=agora + validade,
    )
    return token


def _obter_token_valido(token, finalidade):
    """Localiza o token pelo hash sem marcá-lo como usado."""
    try:
        registro = TokenRecuperacao.objects.select_related('usuario').get(
            hash_token=_hash_token(token), finalidade=finalidade,
        )
    except TokenRecuperacao.DoesNotExist:
        raise TokenInvalido(MSG_TOKEN_INVALIDO)
    if registro.usado_em is not None or registro.expira_em <= timezone.now():
        raise TokenInvalido(MSG_TOKEN_INVALIDO)
    return registro


def _marcar_usado(registro):
    registro.usado_em = timezone.now()
    registro.save(update_fields=['usado_em'])


def _enviar_email(destinatario, assunto, corpo):
    send_mail(assunto, corpo, settings.DEFAULT_FROM_EMAIL, [destinatario])


# ---------- Cadastro e confirmação (RN25) ----------

@transaction.atomic
def cadastrar_usuario(*, nome, email, senha):
    """Cria a conta (senha em hash) e envia o link de confirmação. O login fica bloqueado até confirmar."""
    email = _normalizar_email(email)
    usuario = Usuario.objects.create_user(email=email, password=senha, nome=nome.strip())

    token = _emitir_token(
        usuario, Finalidade.CONFIRMACAO_EMAIL,
        timedelta(hours=settings.TOKEN_CONFIRMACAO_HORAS),
    )
    link = f'{settings.FRONTEND_URL}/confirmar-email?token={token}'
    _enviar_email(
        email,
        'Confirme seu cadastro no options',
        f'Olá, {usuario.nome}.\n\nPara confirmar seu e-mail, acesse:\n{link}\n\n'
        f'O link vale por {settings.TOKEN_CONFIRMACAO_HORAS} horas.',
    )
    return usuario


@transaction.atomic
def confirmar_email(token):
    registro = _obter_token_valido(token, Finalidade.CONFIRMACAO_EMAIL)
    usuario = registro.usuario
    usuario.email_confirmado = True
    usuario.save(update_fields=['email_confirmado'])
    _marcar_usado(registro)
    return usuario


# ---------- Login com bloqueio (RN27) ----------

def autenticar(*, email, senha):
    """Valida as credenciais. Devolve o usuário ou levanta ErroAutenticacao."""
    email = _normalizar_email(email)
    usuario = Usuario.objects.filter(email=email).first()

    if usuario is None:
        check_password(senha, _HASH_FICTICIO)  # mesmo custo de tempo de uma conta real
        raise ErroAutenticacao(MSG_LOGIN_INVALIDO)

    agora = timezone.now()
    if usuario.bloqueado_ate and usuario.bloqueado_ate > agora:
        raise ErroAutenticacao(MSG_BLOQUEADO)

    if not usuario.check_password(senha) or not usuario.is_active:
        usuario.tentativas_falhas += 1
        if usuario.tentativas_falhas >= settings.LOGIN_MAX_TENTATIVAS:
            usuario.bloqueado_ate = agora + timedelta(minutes=settings.LOGIN_BLOQUEIO_MINUTOS)
            usuario.tentativas_falhas = 0
        usuario.save(update_fields=['tentativas_falhas', 'bloqueado_ate'])
        raise ErroAutenticacao(MSG_LOGIN_INVALIDO)

    if not usuario.email_confirmado:
        raise ErroAutenticacao(MSG_NAO_CONFIRMADO)

    # Login bem-sucedido zera as tentativas (RN27).
    usuario.tentativas_falhas = 0
    usuario.bloqueado_ate = None
    usuario.save(update_fields=['tentativas_falhas', 'bloqueado_ate'])
    return usuario


# ---------- Recuperação de senha (RN26) ----------

def solicitar_recuperacao_senha(*, email):
    """Envia o link se a conta existir. A resposta é sempre a mesma, para não revelar contas."""
    usuario = Usuario.objects.filter(email=_normalizar_email(email), is_active=True).first()
    if usuario is None:
        return
    token = _emitir_token(
        usuario, Finalidade.RECUPERACAO_SENHA,
        timedelta(minutes=settings.TOKEN_RECUPERACAO_MINUTOS),
    )
    link = f'{settings.FRONTEND_URL}/redefinir-senha?token={token}'
    _enviar_email(
        usuario.email,
        'Redefinição de senha do options',
        f'Olá, {usuario.nome}.\n\nPara criar uma nova senha, acesse:\n{link}\n\n'
        f'O link vale por {settings.TOKEN_RECUPERACAO_MINUTOS} minutos. '
        'Se você não pediu isso, ignore este e-mail.',
    )


@transaction.atomic
def redefinir_senha(*, token, nova_senha):
    registro = _obter_token_valido(token, Finalidade.RECUPERACAO_SENHA)
    usuario = registro.usuario
    usuario.set_password(nova_senha)
    usuario.tentativas_falhas = 0
    usuario.bloqueado_ate = None
    usuario.save(update_fields=['password', 'tentativas_falhas', 'bloqueado_ate'])
    _marcar_usado(registro)
    # Um link de recuperação usado invalida os outros pendentes de recuperação.
    TokenRecuperacao.objects.filter(
        usuario=usuario, finalidade=Finalidade.RECUPERACAO_SENHA, usado_em__isnull=True,
    ).update(usado_em=timezone.now())
    return usuario

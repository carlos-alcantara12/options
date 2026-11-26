from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _criar(self, email, password, **extra):
        if not email:
            raise ValueError('E-mail é obrigatório.')
        email = self.normalize_email(email)
        usuario = self.model(email=email, **extra)
        usuario.set_password(password)  # grava hash, nunca texto puro (RN25)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, password=None, **extra):
        extra.setdefault('is_staff', False)
        extra.setdefault('is_superuser', False)
        return self._criar(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        extra.setdefault('email_confirmado', True)
        return self._criar(email, password, **extra)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Pessoa que se cadastra para acessar o conteúdo com login (RN25 a RN27)."""

    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    # O campo `password` herdado de AbstractBaseUser é o senha_hash do modelo.md.
    email_confirmado = models.BooleanField(default=False)
    tentativas_falhas = models.PositiveSmallIntegerField(default=0)  # zera ao logar (RN27)
    bloqueado_ate = models.DateTimeField(null=True, blank=True)  # nulo se não bloqueado (RN27)
    criado_em = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nome']

    class Meta:
        verbose_name = 'usuário'
        verbose_name_plural = 'usuários'

    def __str__(self):
        return self.email

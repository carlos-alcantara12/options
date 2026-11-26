from datetime import timedelta
from decimal import Decimal

from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone

from . import services
from .models import TokenRecuperacao, Usuario
from .serializers import CadastroSerializer, RedefinirSenhaSerializer, UsuarioSerializer

SENHA = 'senha-forte-123'


def criar_usuario_confirmado(email='ana@example.com', senha=SENHA):
    usuario = Usuario.objects.create_user(email=email, password=senha, nome='Ana')
    usuario.email_confirmado = True
    usuario.save()
    return usuario


class CadastroTests(TestCase):
    def test_cadastro_grava_hash_e_envia_confirmacao(self):
        usuario = services.cadastrar_usuario(nome='Ana', email='  Ana@Example.COM ', senha=SENHA)

        self.assertEqual(usuario.email, 'ana@example.com')
        self.assertNotEqual(usuario.password, SENHA)  # hash, nunca texto puro (RN25)
        self.assertTrue(usuario.check_password(SENHA))
        self.assertFalse(usuario.email_confirmado)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('confirmar-email?token=', mail.outbox[0].body)

    def test_login_recusado_antes_de_confirmar_email(self):
        services.cadastrar_usuario(nome='Ana', email='ana@example.com', senha=SENHA)
        with self.assertRaises(services.ErroAutenticacao) as ctx:
            services.autenticar(email='ana@example.com', senha=SENHA)
        self.assertEqual(str(ctx.exception), services.MSG_NAO_CONFIRMADO)

    def test_confirmacao_libera_login(self):
        services.cadastrar_usuario(nome='Ana', email='ana@example.com', senha=SENHA)
        token = mail.outbox[0].body.split('token=')[1].split()[0]

        services.confirmar_email(token)
        usuario = services.autenticar(email='ana@example.com', senha=SENHA)

        self.assertTrue(usuario.email_confirmado)

    def test_token_de_confirmacao_usado_nao_vale_de_novo(self):
        services.cadastrar_usuario(nome='Ana', email='ana@example.com', senha=SENHA)
        token = mail.outbox[0].body.split('token=')[1].split()[0]
        services.confirmar_email(token)

        with self.assertRaises(services.TokenInvalido):
            services.confirmar_email(token)

    def test_serializer_rejeita_senha_fraca_e_confirmacao_divergente(self):
        fraca = CadastroSerializer(data={'nome': 'Ana', 'email': 'a@x.com', 'senha': '123',
                                         'confirmar_senha': '123'})
        self.assertFalse(fraca.is_valid())
        self.assertIn('senha', fraca.errors)

        divergente = CadastroSerializer(data={'nome': 'Ana', 'email': 'a@x.com', 'senha': SENHA,
                                              'confirmar_senha': 'outra-senha-456'})
        self.assertFalse(divergente.is_valid())
        self.assertIn('confirmar_senha', divergente.errors)

    def test_usuario_serializer_nao_expoe_senha(self):
        usuario = criar_usuario_confirmado()
        self.assertNotIn('password', UsuarioSerializer(usuario).data)


@override_settings(LOGIN_MAX_TENTATIVAS=5, LOGIN_BLOQUEIO_MINUTOS=15)
class LoginTests(TestCase):
    def test_bloqueia_apos_tentativas_erradas(self):
        usuario = criar_usuario_confirmado()
        for _ in range(5):
            with self.assertRaises(services.ErroAutenticacao):
                services.autenticar(email=usuario.email, senha='errada-999')
        usuario.refresh_from_db()
        self.assertIsNotNone(usuario.bloqueado_ate)  # RN27

    def test_bloqueio_impede_mesmo_com_senha_correta(self):
        usuario = criar_usuario_confirmado()
        usuario.bloqueado_ate = timezone.now() + timedelta(minutes=10)
        usuario.save()
        with self.assertRaises(services.ErroAutenticacao) as ctx:
            services.autenticar(email=usuario.email, senha=SENHA)
        self.assertEqual(str(ctx.exception), services.MSG_BLOQUEADO)

    def test_login_correto_zera_contador(self):
        usuario = criar_usuario_confirmado()
        for _ in range(2):
            with self.assertRaises(services.ErroAutenticacao):
                services.autenticar(email=usuario.email, senha='errada-999')
        services.autenticar(email=usuario.email, senha=SENHA)
        usuario.refresh_from_db()
        self.assertEqual(usuario.tentativas_falhas, 0)  # RN27

    def test_mensagem_igual_para_conta_inexistente_e_senha_errada(self):
        usuario = criar_usuario_confirmado()
        with self.assertRaises(services.ErroAutenticacao) as a:
            services.autenticar(email='ninguem@example.com', senha=SENHA)
        with self.assertRaises(services.ErroAutenticacao) as b:
            services.autenticar(email=usuario.email, senha='errada-999')
        self.assertEqual(str(a.exception), str(b.exception))  # mensagem genérica (diagramas/03)


class RecuperacaoSenhaTests(TestCase):
    def test_pedido_para_email_inexistente_nao_envia_nem_revela(self):
        services.solicitar_recuperacao_senha(email='ninguem@example.com')
        self.assertEqual(len(mail.outbox), 0)

    def test_redefinicao_com_token_valido(self):
        usuario = criar_usuario_confirmado()
        services.solicitar_recuperacao_senha(email=usuario.email)
        token = mail.outbox[0].body.split('token=')[1].split()[0]

        services.redefinir_senha(token=token, nova_senha='outra-senha-456')

        usuario.refresh_from_db()
        self.assertTrue(usuario.check_password('outra-senha-456'))
        self.assertFalse(usuario.check_password(SENHA))

    def test_token_de_recuperacao_nao_pode_ser_reutilizado(self):
        usuario = criar_usuario_confirmado()
        services.solicitar_recuperacao_senha(email=usuario.email)
        token = mail.outbox[0].body.split('token=')[1].split()[0]
        services.redefinir_senha(token=token, nova_senha='outra-senha-456')

        with self.assertRaises(services.TokenInvalido):
            services.redefinir_senha(token=token, nova_senha='terceira-senha-789')

    def test_token_expirado_e_rejeitado(self):
        usuario = criar_usuario_confirmado()
        services.solicitar_recuperacao_senha(email=usuario.email)
        token = mail.outbox[0].body.split('token=')[1].split()[0]
        TokenRecuperacao.objects.update(expira_em=timezone.now() - timedelta(minutes=1))

        with self.assertRaises(services.TokenInvalido):
            services.redefinir_senha(token=token, nova_senha='outra-senha-456')

    def test_senha_fraca_na_redefinicao_nao_consome_o_token(self):
        usuario = criar_usuario_confirmado()
        services.solicitar_recuperacao_senha(email=usuario.email)
        token = mail.outbox[0].body.split('token=')[1].split()[0]

        dados = RedefinirSenhaSerializer(data={'token': token, 'nova_senha': '123', 'confirmar_senha': '123'})
        self.assertFalse(dados.is_valid())  # a view valida antes de chamar o service
        # Sem chamar o service, o token continua válido.
        services.redefinir_senha(token=token, nova_senha='outra-senha-456')

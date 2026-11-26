from django.core import mail
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Usuario

SENHA = 'senha-forte-123'


class ContasAPITests(TestCase):
    def setUp(self):
        cache.clear()  # o limitador de requisições guarda contagens no cache entre testes
        self.api = APIClient()

    def _cadastrar_e_confirmar(self, email='ana@example.com'):
        self.api.post('/api/contas/cadastro/', {
            'nome': 'Ana', 'email': email, 'senha': SENHA, 'confirmar_senha': SENHA,
        }, format='json')
        token = mail.outbox[-1].body.split('token=')[1].split()[0]
        self.api.post('/api/contas/confirmar-email/', {'token': token}, format='json')
        return token

    def test_cadastro_retorna_201_sem_senha(self):
        resposta = self.api.post('/api/contas/cadastro/', {
            'nome': 'Ana', 'email': 'ana@example.com', 'senha': SENHA, 'confirmar_senha': SENHA,
        }, format='json')
        self.assertEqual(resposta.status_code, 201)
        self.assertNotIn('password', resposta.content.decode())

    def test_cadastro_com_senha_divergente_retorna_400(self):
        resposta = self.api.post('/api/contas/cadastro/', {
            'nome': 'Ana', 'email': 'ana@example.com', 'senha': SENHA, 'confirmar_senha': 'outra-senha-456',
        }, format='json')
        self.assertEqual(resposta.status_code, 400)

    def test_login_antes_de_confirmar_retorna_401(self):
        self.api.post('/api/contas/cadastro/', {
            'nome': 'Ana', 'email': 'ana@example.com', 'senha': SENHA, 'confirmar_senha': SENHA,
        }, format='json')
        resposta = self.api.post('/api/contas/login/', {'email': 'ana@example.com', 'senha': SENHA},
                                 format='json')
        self.assertEqual(resposta.status_code, 401)
        self.assertIn('Confirme', resposta.json()['detail'])

    def test_fluxo_completo_cadastro_login_me_logout(self):
        self._cadastrar_e_confirmar()

        login = self.api.post('/api/contas/login/', {'email': 'ana@example.com', 'senha': SENHA}, format='json')
        self.assertEqual(login.status_code, 200)

        me = self.api.get('/api/contas/me/')
        self.assertEqual(me.json()['email'], 'ana@example.com')

        self.assertEqual(self.api.post('/api/contas/logout/').status_code, 204)
        self.assertIn(self.api.get('/api/contas/me/').status_code, (401, 403))

    def test_me_sem_login_e_negado(self):
        self.assertIn(self.api.get('/api/contas/me/').status_code, (401, 403))

    def test_login_errado_retorna_mensagem_generica(self):
        self._cadastrar_e_confirmar()
        resposta = self.api.post('/api/contas/login/', {'email': 'ana@example.com', 'senha': 'errada-999'},
                                 format='json')
        self.assertEqual(resposta.status_code, 401)
        self.assertEqual(resposta.json()['detail'], 'E-mail ou senha incorretos.')

    def test_recuperacao_responde_igual_para_conta_inexistente(self):
        a = self.api.post('/api/contas/recuperar-senha/', {'email': 'ninguem@example.com'}, format='json')
        self._cadastrar_e_confirmar()
        b = self.api.post('/api/contas/recuperar-senha/', {'email': 'ana@example.com'}, format='json')
        self.assertEqual(a.status_code, 202)
        self.assertEqual(a.json(), b.json())  # sem enumeração

    def test_redefinicao_pela_api_e_login_com_nova_senha(self):
        self._cadastrar_e_confirmar()
        self.api.post('/api/contas/recuperar-senha/', {'email': 'ana@example.com'}, format='json')
        token = mail.outbox[-1].body.split('token=')[1].split()[0]

        resposta = self.api.post('/api/contas/redefinir-senha/', {
            'token': token, 'nova_senha': 'nova-senha-456', 'confirmar_senha': 'nova-senha-456',
        }, format='json')
        self.assertEqual(resposta.status_code, 200)

        login = self.api.post('/api/contas/login/', {'email': 'ana@example.com', 'senha': 'nova-senha-456'},
                              format='json')
        self.assertEqual(login.status_code, 200)

    def test_token_invalido_retorna_400(self):
        resposta = self.api.post('/api/contas/confirmar-email/', {'token': 'nao-existe'}, format='json')
        self.assertEqual(resposta.status_code, 400)

    def test_bloqueio_retorna_401_mesmo_com_senha_correta(self):
        self._cadastrar_e_confirmar()
        for _ in range(5):
            self.api.post('/api/contas/login/', {'email': 'ana@example.com', 'senha': 'errada-999'}, format='json')
        # O limite de 5 logins por minuto (throttle) também dispara aqui. Limpamos o cache
        # para testar o bloqueio da conta (RN27) isoladamente.
        cache.clear()
        resposta = self.api.post('/api/contas/login/', {'email': 'ana@example.com', 'senha': SENHA}, format='json')
        self.assertEqual(resposta.status_code, 401)
        self.assertIn('bloqueado', resposta.json()['detail'])
        self.assertEqual(Usuario.objects.get().tentativas_falhas, 0)

from django.contrib.auth import login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from . import services
from .serializers import (
    CadastroSerializer,
    ConfirmarEmailSerializer,
    LoginSerializer,
    RedefinirSenhaSerializer,
    SolicitarRecuperacaoSerializer,
    UsuarioSerializer,
)

MSG_PEDIDO_RECUPERACAO = 'Se o e-mail estiver cadastrado, você receberá um link para criar uma nova senha.'


def _erro(mensagem, codigo=status.HTTP_400_BAD_REQUEST):
    return Response({'detail': mensagem}, status=codigo)


class CadastroView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'cadastro'

    def post(self, request):
        serializer = CadastroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dados = serializer.validated_data
        usuario = services.cadastrar_usuario(nome=dados['nome'], email=dados['email'], senha=dados['senha'])
        return Response(
            {'detail': 'Cadastro criado. Enviamos um link de confirmação para o seu e-mail.',
             'usuario': UsuarioSerializer(usuario).data},
            status=status.HTTP_201_CREATED,
        )


class ConfirmarEmailView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'confirmacao'

    def post(self, request):
        serializer = ConfirmarEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            usuario = services.confirmar_email(serializer.validated_data['token'])
        except services.TokenInvalido as exc:
            return _erro(str(exc))
        return Response({'detail': 'E-mail confirmado. Agora você pode entrar.',
                         'usuario': UsuarioSerializer(usuario).data})


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            usuario = services.autenticar(**serializer.validated_data)
        except services.ErroAutenticacao as exc:
            return _erro(str(exc), status.HTTP_401_UNAUTHORIZED)
        login(request, usuario, backend='django.contrib.auth.backends.ModelBackend')
        return Response(UsuarioSerializer(usuario).data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UsuarioSerializer(request.user).data)


class SolicitarRecuperacaoView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'recuperacao'

    def post(self, request):
        serializer = SolicitarRecuperacaoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.solicitar_recuperacao_senha(**serializer.validated_data)
        # Mesma resposta exista ou não a conta (sem enumeração).
        return Response({'detail': MSG_PEDIDO_RECUPERACAO}, status=status.HTTP_202_ACCEPTED)


class RedefinirSenhaView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'recuperacao'

    def post(self, request):
        serializer = RedefinirSenhaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.redefinir_senha(
                token=serializer.validated_data['token'],
                nova_senha=serializer.validated_data['nova_senha'],
            )
        except services.TokenInvalido as exc:
            return _erro(str(exc))
        return Response({'detail': 'Senha redefinida. Faça login com a nova senha.'})


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CsrfView(APIView):
    """Entrega o cookie CSRF que o frontend precisa enviar nos POST autenticados (logout, etc.)."""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(status=status.HTTP_204_NO_CONTENT)

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Usuario


class UsuarioSerializer(serializers.ModelSerializer):
    """Dados do usuário expostos pela API. Nunca inclui senha, hash ou token."""

    class Meta:
        model = Usuario
        fields = ['id', 'nome', 'email', 'email_confirmado', 'criado_em']
        read_only_fields = fields


class CadastroSerializer(serializers.Serializer):
    nome = serializers.CharField(min_length=2, max_length=120)
    email = serializers.EmailField(max_length=254)
    senha = serializers.CharField(write_only=True, trim_whitespace=False, style={'input_type': 'password'})
    confirmar_senha = serializers.CharField(write_only=True, trim_whitespace=False, style={'input_type': 'password'})

    def validate_email(self, valor):
        valor = valor.strip().lower()
        if Usuario.objects.filter(email=valor).exists():
            # Mensagem explícita por simplicidade no MVP. Ver risco de enumeração no relatório de revisão.
            raise serializers.ValidationError('Já existe uma conta com este e-mail.')
        return valor

    def validate_senha(self, valor):
        validate_password(valor)
        return valor

    def validate(self, dados):
        if dados['senha'] != dados['confirmar_senha']:
            raise serializers.ValidationError({'confirmar_senha': 'As senhas não coincidem.'})
        return dados


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    senha = serializers.CharField(write_only=True, trim_whitespace=False, style={'input_type': 'password'})


class ConfirmarEmailSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=200)


class SolicitarRecuperacaoSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class RedefinirSenhaSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=200)
    nova_senha = serializers.CharField(write_only=True, trim_whitespace=False, style={'input_type': 'password'})
    confirmar_senha = serializers.CharField(write_only=True, trim_whitespace=False, style={'input_type': 'password'})

    def validate_nova_senha(self, valor):
        validate_password(valor)
        return valor

    def validate(self, dados):
        if dados['nova_senha'] != dados['confirmar_senha']:
            raise serializers.ValidationError({'confirmar_senha': 'As senhas não coincidem.'})
        return dados

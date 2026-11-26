from django.contrib import admin

from .models import TokenRecuperacao, Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('email', 'nome', 'email_confirmado', 'is_active', 'criado_em')
    search_fields = ('email', 'nome')
    list_filter = ('email_confirmado', 'is_active')
    readonly_fields = ('criado_em', 'tentativas_falhas', 'bloqueado_ate')


@admin.register(TokenRecuperacao)
class TokenRecuperacaoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'finalidade', 'expira_em', 'usado_em')
    list_filter = ('finalidade',)
    readonly_fields = ('hash_token',)

from django.contrib import admin

from .models import Ativo, Balanco, Cotacao, Fonte, IndicadorMacro, InformeFII, TituloTesouro


@admin.register(Fonte)
class FonteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'tipo')


@admin.register(Ativo)
class AtivoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'tipo', 'ativo_na_b3')
    search_fields = ('codigo', 'nome')
    list_filter = ('tipo',)


@admin.register(Balanco)
class BalancoAdmin(admin.ModelAdmin):
    list_display = ('ativo', 'periodo', 'atualizado_em', 'fonte')
    list_filter = ('periodo',)
    search_fields = ('ativo__codigo',)


@admin.register(InformeFII)
class InformeFIIAdmin(admin.ModelAdmin):
    list_display = ('ativo', 'mes_referencia', 'fonte')
    search_fields = ('ativo__codigo',)


@admin.register(Cotacao)
class CotacaoAdmin(admin.ModelAdmin):
    list_display = ('ativo', 'data', 'fechamento', 'simulada', 'fonte')
    list_filter = ('simulada',)
    search_fields = ('ativo__codigo',)


@admin.register(IndicadorMacro)
class IndicadorMacroAdmin(admin.ModelAdmin):
    list_display = ('nome', 'data_referencia', 'valor', 'fonte')
    list_filter = ('nome',)


@admin.register(TituloTesouro)
class TituloTesouroAdmin(admin.ModelAdmin):
    list_display = ('nome', 'tipo', 'vencimento', 'data_referencia', 'fonte')
    list_filter = ('tipo',)

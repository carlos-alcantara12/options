from rest_framework import serializers

from . import services
from .models import Ativo, Balanco, Cotacao, Fonte, IndicadorMacro, InformeFII, TituloTesouro

AVISO_SIMULADA = 'Cotação simulada (protótipo). Não representa preço real.'  # RN12
AVISO_SIMULADO_LOCAL = 'Dados simulados (ambiente local). Não representam dados reais de mercado.'  # RN12
AVISO_ATRASO = 'Cotação com atraso de {minutos} minutos (RN11).'


class FonteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fonte
        fields = ['nome', 'tipo', 'url_ou_referencia']


class AtivoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ativo
        fields = ['id', 'codigo', 'nome', 'tipo', 'setor', 'ativo_na_b3']


class CotacaoSerializer(serializers.ModelSerializer):
    fonte = FonteSerializer(read_only=True)
    aviso = serializers.SerializerMethodField()

    class Meta:
        model = Cotacao
        fields = ['data', 'fechamento', 'atraso_minutos', 'simulada', 'fonte', 'aviso']

    def get_aviso(self, obj):
        if obj.simulada:
            return AVISO_SIMULADA
        return AVISO_ATRASO.format(minutos=obj.atraso_minutos)


class BalancoSerializer(serializers.ModelSerializer):
    fonte = FonteSerializer(read_only=True)

    class Meta:
        model = Balanco
        fields = [
            'periodo', 'atualizado_em', 'numero_acoes', 'lucro_liquido', 'patrimonio_liquido',
            'divida_liquida', 'dividendos_pagos', 'fonte',
        ]


class InformeFIISerializer(serializers.ModelSerializer):
    fonte = FonteSerializer(read_only=True)

    class Meta:
        model = InformeFII
        fields = [
            'mes_referencia', 'valor_patrimonial_cota', 'dividend_yield_mes',
            'vacancia', 'patrimonio_liquido', 'fonte',
        ]


class IndicadorMacroSerializer(serializers.ModelSerializer):
    nome = serializers.CharField(source='get_nome_display')
    fonte = FonteSerializer(read_only=True)

    class Meta:
        model = IndicadorMacro
        fields = ['nome', 'data_referencia', 'valor', 'fonte']


class TituloTesouroSerializer(serializers.ModelSerializer):
    fonte = FonteSerializer(read_only=True)

    class Meta:
        model = TituloTesouro
        fields = ['nome', 'tipo', 'vencimento', 'taxa', 'preco_unitario', 'data_referencia', 'fonte']


class IndicadorValorSerializer(serializers.Serializer):
    codigo = serializers.CharField()
    nome = serializers.CharField()
    valor = serializers.DecimalField(max_digits=30, decimal_places=6, allow_null=True)
    formula = serializers.CharField()
    motivo = serializers.CharField(allow_null=True)


class AtivoDetalheSerializer(serializers.ModelSerializer):
    """Página do ativo. Sem login: cotação e dados básicos (RN17).
    Os indicadores da RN19 são de outro endpoint, exigindo login (RN23)."""

    cotacao = serializers.SerializerMethodField()
    balanco = serializers.SerializerMethodField()
    informe_fii = serializers.SerializerMethodField()
    aviso = serializers.SerializerMethodField()

    class Meta:
        model = Ativo
        fields = ['id', 'codigo', 'nome', 'tipo', 'setor', 'ativo_na_b3',
                  'cotacao', 'balanco', 'informe_fii', 'aviso']

    def get_cotacao(self, obj):
        cotacao = services.ultima_cotacao(obj)
        return CotacaoSerializer(cotacao).data if cotacao else None

    def get_balanco(self, obj):
        balanco = services.ultimo_balanco(obj)
        return BalancoSerializer(balanco).data if balanco else None

    def get_informe_fii(self, obj):
        informe = services.ultimo_informe_fii(obj)
        return InformeFIISerializer(informe).data if informe else None

    def get_aviso(self, obj):
        # RN12: qualquer dado simulado sinaliza o aviso, mesmo que o restante seja real.
        if self._tem_dado_simulado(obj):
            return AVISO_SIMULADO_LOCAL
        # RN15: ativo sem balanço mostra só os dados disponíveis, com aviso.
        if obj.tipo == Ativo.Tipo.ACAO and services.ultimo_balanco(obj) is None:
            return services.MSG_SEM_BALANCO
        return None

    def _tem_dado_simulado(self, obj):
        cotacao = services.ultima_cotacao(obj)
        if cotacao is not None and cotacao.simulada:
            return True
        balanco = services.ultimo_balanco(obj)
        if balanco is not None and balanco.fonte.tipo == Fonte.Tipo.PROTOTIPO:
            return True
        informe = services.ultimo_informe_fii(obj)
        return informe is not None and informe.fonte.tipo == Fonte.Tipo.PROTOTIPO


class IndicadoresAcaoSerializer(serializers.Serializer):
    """Indicadores da RN19 (exige login, RN23)."""

    codigo = serializers.CharField(source='ativo.codigo')
    indicadores = serializers.SerializerMethodField()

    def get_indicadores(self, obj):
        return IndicadorValorSerializer(obj['indicadores'], many=True).data

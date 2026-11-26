from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import Ativo, Fonte
from .serializers import (
    AVISO_SIMULADO_LOCAL,
    AtivoDetalheSerializer,
    AtivoSerializer,
    IndicadorMacroSerializer,
    IndicadorValorSerializer,
    TituloTesouroSerializer,
)

# RN24: aviso em toda resposta com dados.
AVISO_LEGAL = (
    'Conteúdo informativo, não constitui recomendação de investimento. '
    'Não há oferta de compra ou venda.'
)


def _com_aviso(dados):
    return {**dados, 'aviso_legal': AVISO_LEGAL}


def _com_aviso_simulado(dados, registros):
    """RN12: se algum registro vier de fonte simulada, a resposta avisa."""
    if any(r.fonte.tipo == Fonte.Tipo.PROTOTIPO for r in registros):
        return {**dados, 'aviso_simulado': AVISO_SIMULADO_LOCAL}
    return dados


class AtivoListView(ListAPIView):
    """Lista de ativos. Público (RN17)."""
    permission_classes = [AllowAny]
    serializer_class = AtivoSerializer

    def get_queryset(self):
        tipo = self.request.query_params.get('tipo')
        busca = self.request.query_params.get('busca')
        return services.listar_ativos(tipo=tipo, busca=busca)

    def list(self, request, *args, **kwargs):
        resposta = super().list(request, *args, **kwargs)
        return Response(_com_aviso({'resultados': resposta.data}))


class AtivoDetailView(APIView):
    """Página do ativo: cotação, último balanço ou informe e dados básicos. Público (RN17)."""
    permission_classes = [AllowAny]

    def get(self, request, codigo):
        try:
            ativo = services.buscar_ativo(codigo)
        except services.AtivoNaoEncontrado as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(_com_aviso(AtivoDetalheSerializer(ativo).data))


class IndicadoresAcaoView(APIView):
    """Indicadores fundamentalistas da RN19. Exige login (RN19, RN23)."""
    permission_classes = [IsAuthenticated]

    def get(self, request, codigo):
        try:
            ativo = services.buscar_ativo(codigo)
        except services.AtivoNaoEncontrado as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        if ativo.tipo != Ativo.Tipo.ACAO:
            return Response(
                {'detail': 'Indicadores fundamentalistas são calculados apenas para ações.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        indicadores = services.indicadores_acao(ativo)
        return Response(_com_aviso({
            'codigo': ativo.codigo,
            'indicadores': IndicadorValorSerializer(indicadores, many=True).data,
        }))


class IndicadoresMacroView(APIView):
    """Selic, CDI e IPCA mais recentes, com fonte e data (RN10). Público."""
    permission_classes = [AllowAny]

    def get(self, request):
        registros = services.indicadores_macro_atuais()
        dados = IndicadorMacroSerializer(registros, many=True).data
        return Response(_com_aviso_simulado(_com_aviso({'resultados': dados}), registros))


class TesouroView(APIView):
    """Títulos do Tesouro Direto da data mais recente (RN18). Público."""
    permission_classes = [AllowAny]

    def get(self, request):
        registros = services.titulos_tesouro_atuais()
        dados = TituloTesouroSerializer(registros, many=True).data
        return Response(_com_aviso_simulado(_com_aviso({'resultados': dados}), registros))

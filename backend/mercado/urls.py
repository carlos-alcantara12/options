from django.urls import path

from . import views

app_name = 'mercado'

urlpatterns = [
    path('ativos/', views.AtivoListView.as_view(), name='ativos'),
    path('ativos/<str:codigo>/', views.AtivoDetailView.as_view(), name='ativo-detalhe'),
    path('ativos/<str:codigo>/indicadores/', views.IndicadoresAcaoView.as_view(), name='ativo-indicadores'),
    path('macro/', views.IndicadoresMacroView.as_view(), name='macro'),
    path('tesouro/', views.TesouroView.as_view(), name='tesouro'),
]

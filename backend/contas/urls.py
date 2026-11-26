from django.urls import path

from . import views

app_name = 'contas'

urlpatterns = [
    path('cadastro/', views.CadastroView.as_view(), name='cadastro'),
    path('confirmar-email/', views.ConfirmarEmailView.as_view(), name='confirmar-email'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('me/', views.MeView.as_view(), name='me'),
    path('csrf/', views.CsrfView.as_view(), name='csrf'),
    path('recuperar-senha/', views.SolicitarRecuperacaoView.as_view(), name='recuperar-senha'),
    path('redefinir-senha/', views.RedefinirSenhaView.as_view(), name='redefinir-senha'),
]

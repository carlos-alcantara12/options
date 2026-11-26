from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/contas/', include('contas.urls')),
    path('api/mercado/', include('mercado.urls')),
]

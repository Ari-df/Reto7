from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('lista_eventos'), name='home'),
    path('eventos/', include('eventos.urls')),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
]
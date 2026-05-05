from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Autenticación
    path('login/', auth_views.LoginView.as_view(template_name='eventos/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('registro/', views.registro_usuario, name='registro'),
    
    # Eventos
    path('', views.lista_eventos, name='lista_eventos'),
    path('evento/<int:evento_id>/', views.detalle_evento, name='detalle_evento'),
    path('evento/crear/', views.crear_evento, name='crear_evento'),
    path('evento/<int:evento_id>/editar/', views.editar_evento, name='editar_evento'),
    path('evento/<int:evento_id>/eliminar/', views.eliminar_evento, name='eliminar_evento'),
    
    # Registros
    path('evento/<int:evento_id>/registrar/', views.registrar_usuario_evento, name='registrar_usuario_evento'),
    path('evento/<int:evento_id>/cancelar/', views.cancelar_registro, name='cancelar_registro'),
    path('mis-eventos/', views.mis_eventos, name='mis_eventos'),
    path('mis-eventos-organizados/', views.mis_eventos_organizados, name='mis_eventos_organizados'),
    
    # Consultas
    path('consultas/', views.consultas_avanzadas, name='consultas_avanzadas'),
]
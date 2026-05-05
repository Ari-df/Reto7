from django.contrib import admin
from .models import Evento, RegistroEvento
from django.contrib.auth.models import User

class RegistroEventoInline(admin.TabularInline):
    model = RegistroEvento
    extra = 0
    readonly_fields = ['fecha_registro']

@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'fecha_inicio', 'fecha_fin', 'ubicacion', 'capacidad_maxima', 'cupos_disponibles']
    list_filter = ['fecha_inicio', 'ubicacion']
    search_fields = ['titulo', 'descripcion']
    inlines = [RegistroEventoInline]
    readonly_fields = ['fecha_creacion']

@admin.register(RegistroEvento)
class RegistroEventoAdmin(admin.ModelAdmin):
    list_display = ['evento', 'usuario', 'fecha_registro', 'asistio']
    list_filter = ['asistio', 'fecha_registro']
    search_fields = ['evento__titulo', 'usuario__username']

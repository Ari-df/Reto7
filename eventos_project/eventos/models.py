from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Evento(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    ubicacion = models.CharField(max_length=300)
    capacidad_maxima = models.IntegerField(default=100)
    organizador = models.ForeignKey(User, on_delete=models.CASCADE, related_name='eventos_organizados')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.titulo
    
    @property
    def cupos_disponibles(self):
        registrados = self.registros.count()
        return self.capacidad_maxima - registrados
    
    @property
    def esta_activo(self):
        return timezone.now() < self.fecha_fin

class Usuario(User):
    """Extensión del modelo User (opcional, o usar User directamente)"""
    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.CharField(max_length=300, blank=True)
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}" if self.first_name else self.username
    
    def eventos_inscritos(self):
        """Eventos a los que está registrado"""
        return Evento.objects.filter(registros__usuario=self)
    
    def total_eventos_inscritos(self):
        return self.eventos_inscritos().count()

class RegistroEvento(models.Model):
    """Modelo para registrar usuarios en eventos"""
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='registros')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='registros')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    asistio = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['evento', 'usuario']  # Evita registros duplicados
        ordering = ['-fecha_registro']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.evento.titulo}"

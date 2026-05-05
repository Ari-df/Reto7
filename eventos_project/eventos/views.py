from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from .models import Evento, RegistroEvento
from datetime import datetime
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login
from .forms import RegistroUsuarioForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect

# Vistas públicas
def lista_eventos(request):
    eventos = Evento.objects.filter(
        fecha_inicio__gte=timezone.now()
    ).order_by('fecha_inicio')
    
    # Crear una lista de eventos con un atributo adicional 'cupos_disponibles_temp'
    eventos_con_cupos = []
    for evento in eventos:
        registrados = evento.registros.count()
        # No asignes a evento.cupos_disponibles, crea un nuevo atributo
        evento.cupos_temp = evento.capacidad_maxima - registrados
        eventos_con_cupos.append(evento)
    
    return render(request, 'eventos/lista_eventos.html', {'eventos': eventos_con_cupos})

def detalle_evento(request, evento_id):
    """Detalle de un evento específico"""
    evento = get_object_or_404(Evento, id=evento_id)
    usuario_registrado = False
    
    if request.user.is_authenticated:
        usuario_registrado = RegistroEvento.objects.filter(
            evento=evento, 
            usuario=request.user
        ).exists()
    
    total_registrados = evento.registros.count()
    
    context = {
        'evento': evento,
        'usuario_registrado': usuario_registrado,
        'total_registrados': total_registrados,
        'cupos_disponibles': evento.capacidad_maxima - total_registrados,
    }
    return render(request, 'eventos/detalle_evento.html', context)

# Vistas protegidas (requieren login)
@login_required
def crear_evento(request):
    """Crear un nuevo evento"""
    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        descripcion = request.POST.get('descripcion')
        fecha_inicio = request.POST.get('fecha_inicio')
        fecha_fin = request.POST.get('fecha_fin')
        ubicacion = request.POST.get('ubicacion')
        capacidad_maxima = request.POST.get('capacidad_maxima')
        
        try:
            evento = Evento.objects.create(
                titulo=titulo,
                descripcion=descripcion,
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
                ubicacion=ubicacion,
                capacidad_maxima=capacidad_maxima,
                organizador=request.user
            )
            messages.success(request, f'Evento "{titulo}" creado exitosamente')
            return redirect('detalle_evento', evento_id=evento.id)
        except Exception as e:
            messages.error(request, f'Error al crear evento: {str(e)}')
    
    return render(request, 'eventos/crear_evento.html')

@login_required
def registrar_usuario_evento(request, evento_id):
    """Registrar usuario actual en un evento"""
    evento = get_object_or_404(Evento, id=evento_id)
    
    # Verificar si ya está registrado
    if RegistroEvento.objects.filter(evento=evento, usuario=request.user).exists():
        messages.warning(request, 'Ya estás registrado en este evento')
        return redirect('detalle_evento', evento_id=evento.id)
    
    # Verificar cupos disponibles
    total_registrados = evento.registros.count()
    if total_registrados >= evento.capacidad_maxima:
        messages.error(request, 'No hay cupos disponibles para este evento')
        return redirect('detalle_evento', evento_id=evento.id)
    
    # Registrar usuario
    RegistroEvento.objects.create(evento=evento, usuario=request.user)
    messages.success(request, f'Te has registrado exitosamente en "{evento.titulo}"')
    return redirect('detalle_evento', evento_id=evento.id)

@login_required
def cancelar_registro(request, evento_id):
    """Cancelar registro de usuario en evento"""
    evento = get_object_or_404(Evento, id=evento_id)
    registro = RegistroEvento.objects.filter(evento=evento, usuario=request.user)
    
    if registro.exists():
        registro.delete()
        messages.success(request, f'Has cancelado tu registro en "{evento.titulo}"')
    else:
        messages.warning(request, 'No estás registrado en este evento')
    
    return redirect('detalle_evento', evento_id=evento.id)

@login_required
def mis_eventos(request):
    """Mostrar eventos donde el usuario está registrado"""
    registros = RegistroEvento.objects.filter(usuario=request.user).select_related('evento')
    return render(request, 'eventos/mis_eventos.html', {'registros': registros})

@login_required
def mis_eventos_organizados(request):
    """Mostrar eventos organizados por el usuario"""
    eventos = Evento.objects.filter(organizador=request.user).order_by('-fecha_inicio')
    return render(request, 'eventos/mis_eventos_organizados.html', {'eventos': eventos})

@login_required
def editar_evento(request, evento_id):
    """Editar un evento existente"""
    evento = get_object_or_404(Evento, id=evento_id, organizador=request.user)
    
    if request.method == 'POST':
        evento.titulo = request.POST.get('titulo')
        evento.descripcion = request.POST.get('descripcion')
        evento.fecha_inicio = request.POST.get('fecha_inicio')
        evento.fecha_fin = request.POST.get('fecha_fin')
        evento.ubicacion = request.POST.get('ubicacion')
        evento.capacidad_maxima = request.POST.get('capacidad_maxima')
        evento.save()
        messages.success(request, 'Evento actualizado exitosamente')
        return redirect('detalle_evento', evento_id=evento.id)
    
    return render(request, 'eventos/editar_evento.html', {'evento': evento})

@login_required
def eliminar_evento(request, evento_id):
    """Eliminar un evento"""
    evento = get_object_or_404(Evento, id=evento_id, organizador=request.user)
    
    if request.method == 'POST':
        titulo = evento.titulo
        evento.delete()
        messages.success(request, f'Evento "{titulo}" eliminado exitosamente')
        return redirect('lista_eventos')
    
    return render(request, 'eventos/eliminar_evento.html', {'evento': evento})

# Consultas avanzadas (para la consola o vistas específicas)
def consultas_avanzadas(request):
    """Vista para mostrar consultas avanzadas (opcional)"""
    # ¿Cuántos usuarios están registrados en un evento específico?
    eventos_con_conteo = Evento.objects.annotate(
        total_registros=Count('registros')
    ).order_by('-total_registros')
    
    # ¿Cuántos eventos se están llevando a cabo este mes?
    ahora = timezone.now()
    eventos_mes = Evento.objects.filter(
        fecha_inicio__year=ahora.year,
        fecha_inicio__month=ahora.month
    ).count()
    
    # ¿Quiénes son los usuarios más activos?
    usuarios_activos = User.objects.annotate(
        total_registros=Count('registros')
    ).filter(total_registros__gt=0).order_by('-total_registros')[:5]
    
    # ¿Cuántos eventos ha organizado un usuario en particular?
    # (Se muestra en la lista de usuarios)
    
    context = {
        'eventos_con_conteo': eventos_con_conteo,
        'eventos_mes': eventos_mes,
        'usuarios_activos': usuarios_activos,
    }
    return render(request, 'eventos/consultas.html', context)

def registrar_usuario(request):
    """Registro de nuevos usuarios"""
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Iniciar sesión automáticamente después de registrarse
            auth_login(request, user)
            messages.success(request, f'¡Bienvenido {user.username}! Te has registrado exitosamente.')
            return redirect('lista_eventos')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = RegistroUsuarioForm()
    
    return render(request, 'eventos/registro.html', {'form': form})

def registro_usuario(request):
    if request.method == 'POST':
        username = request.POST['username']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        
        if password1 != password2:
            messages.error(request, 'Las contraseñas no coinciden')
            return render(request, 'eventos/registro.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'El usuario ya existe')
            return render(request, 'eventos/registro.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'El correo ya está registrado')
            return render(request, 'eventos/registro.html')
        
        user = User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password1
        )
        
        messages.success(request, '¡Registro exitoso! Ahora puedes iniciar sesión.')
        return redirect('login')
    
    return render(request, 'eventos/registro.html')
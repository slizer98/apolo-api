# users/views.py
from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import (
    Membresia, Contacto, Domiciliacion,
    Suscripcion, Pago, Biometria,
    Acceso, Asistencia, RegistroWebhook
)
from .serializers import (
    UsuarioSerializer, MembresiaSerializer,
    ContactoSerializer, DomiciliacionSerializer,
    SuscripcionSerializer, PagoSerializer,
    BiometriaSerializer, AccesoSerializer,
    AsistenciaSerializer, RegistroWebhookSerializer
)
from .permissions import EsAdmin, EsPropioOAdmin

Usuario = get_user_model()


class UsuarioViewSet(viewsets.ModelViewSet):
    """
    CRUD completo de usuarios.
    Sólo accesible a admins.
    """
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated, EsAdmin]


class MembresiaViewSet(viewsets.ModelViewSet):
    """
    Listado y gestión de planes de membresía.
    Cualquier usuario autenticado puede verlos.
    """
    queryset = Membresia.objects.all()
    serializer_class = MembresiaSerializer
    permission_classes = [IsAuthenticated]


class ContactoViewSet(viewsets.ModelViewSet):
    """
    CRUD de contactos.
    El usuario sólo ve/edita sus propios contactos.
    Admin ve todos.
    """
    serializer_class = ContactoSerializer
    permission_classes = [IsAuthenticated, EsPropioOAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.es_administrador:
            return Contacto.objects.all()
        return Contacto.objects.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class DomiciliacionViewSet(viewsets.ModelViewSet):
    """
    Gestión de métodos domiciliados (tarjeta, cuenta).
    Cada usuario solo ve los suyos; admin ve todos.
    """
    serializer_class = DomiciliacionSerializer
    permission_classes = [IsAuthenticated, EsPropioOAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.es_administrador:
            return Domiciliacion.objects.all()
        return Domiciliacion.objects.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class SuscripcionViewSet(viewsets.ModelViewSet):
    """
    Suscripciones activas/pasadas.
    Admin CRUD completo; usuario sólo las suyas.
    """
    serializer_class = SuscripcionSerializer
    permission_classes = [IsAuthenticated, EsPropioOAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.es_administrador:
            return Suscripcion.objects.all()
        return Suscripcion.objects.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class PagoViewSet(viewsets.ModelViewSet):
    """
    Histórico de pagos.
    Admin ve todos; usuario sólo los suyos.
    """
    serializer_class = PagoSerializer
    permission_classes = [IsAuthenticated, EsPropioOAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.es_administrador:
            return Pago.objects.all()
        return Pago.objects.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class BiometriaViewSet(viewsets.ModelViewSet):
    """
    Plantillas biométricas.
    Admin ve todos; usuario sólo los suyos.
    """
    serializer_class = BiometriaSerializer
    permission_classes = [IsAuthenticated, EsPropioOAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.es_administrador:
            return Biometria.objects.all()
        return Biometria.objects.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class AccesoViewSet(viewsets.ModelViewSet):
    """
    Intentos de acceso (huella, tarjeta…).
    Admin ve todos; usuario sólo los suyos.
    """
    serializer_class = AccesoSerializer
    permission_classes = [IsAuthenticated, EsPropioOAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.es_administrador:
            return Acceso.objects.all()
        return Acceso.objects.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class AsistenciaViewSet(viewsets.ModelViewSet):
    """
    Registro de entrada/salida.
    Admin ve todos; usuario sólo los suyos.
    """
    serializer_class = AsistenciaSerializer
    permission_classes = [IsAuthenticated, EsPropioOAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.es_administrador:
            return Asistencia.objects.all()
        return Asistencia.objects.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class RegistroWebhookViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Sólo lectura de los webhooks recibidos,
    estrictamente para administración/trazabilidad.
    """
    queryset = RegistroWebhook.objects.all()
    serializer_class = RegistroWebhookSerializer
    permission_classes = [IsAuthenticated, EsAdmin]

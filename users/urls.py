# users/urls.py
from rest_framework.routers import DefaultRouter
from django.urls import path, include

from .views import (
    UsuarioViewSet, MembresiaViewSet, ContactoViewSet,
    DomiciliacionViewSet, SuscripcionViewSet, PagoViewSet,
    BiometriaViewSet, AccesoViewSet, AsistenciaViewSet,
    RegistroWebhookViewSet
)


router = DefaultRouter()
router.register(r'usuarios', UsuarioViewSet, basename='usuario')
router.register(r'membresias', MembresiaViewSet, basename='membresia')
router.register(r'contactos', ContactoViewSet, basename='contacto')
router.register(r'domiciliaciones', DomiciliacionViewSet, basename='domiciliacion')
router.register(r'suscripciones', SuscripcionViewSet, basename='suscripcion')
router.register(r'pagos', PagoViewSet, basename='pago')
router.register(r'biometrias', BiometriaViewSet, basename='biometria')
router.register(r'accesos', AccesoViewSet, basename='acceso')
router.register(r'asistencias', AsistenciaViewSet, basename='asistencia')
router.register(r'webhooks', RegistroWebhookViewSet, basename='registrowebhook')


urlpatterns = [
    path('', include(router.urls)),
]

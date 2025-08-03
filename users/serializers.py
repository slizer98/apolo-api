# users/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Membresia, Contacto, Domiciliacion,
    Suscripcion, Pago, Biometria, Acceso,
    Asistencia, RegistroWebhook
)

Usuario = get_user_model()


class MembresiaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Membresia
        fields = [
            'id', 'nombre', 'descripcion',
            'duracion_dias', 'precio', 'activo',
            'creado', 'actualizado'
        ]


class UsuarioSerializer(serializers.ModelSerializer):
    # Para evitar exponer el password en texto claro
    password = serializers.CharField(write_only=True, required=True)
    # Incluir grupos (roles) como lista de strings
    roles = serializers.SlugRelatedField(
        many=True,
        slug_field='name',
        source='groups',
        read_only=True
    )

    class Meta:
        model = Usuario
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'telefono', 'fecha_nacimiento', 'genero',
            'direccion', 'membresia', 'estado',
            'fecha_inicio', 'fecha_fin', 'ultima_entrada',
            'roles', 'password',
            'creado', 'actualizado'
        ]
        read_only_fields = ['fecha_fin', 'ultima_entrada']

    def create(self, validated_data):
        # Extraemos el password para setearlo correctamente
        pwd = validated_data.pop('password')
        user = super().create(validated_data)
        user.set_password(pwd)
        user.save()
        return user

    def update(self, instance, validated_data):
        # Permitimos cambiar password si viene
        pwd = validated_data.pop('password', None)
        user = super().update(instance, validated_data)
        if pwd:
            user.set_password(pwd)
            user.save()
        return user


class ContactoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contacto
        fields = [
            'id', 'nombre', 'relacion',
            'telefono', 'correo', 'es_emergencia',
            'creado', 'actualizado'
        ]


class DomiciliacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domiciliacion
        # No exponemos token ni datos sensibles
        exclude = ['token_autorizacion']
        read_only_fields = [
            'customer_id', 'metodo_pago_id',
            'autorizado', 'fecha_autorizacion'
        ]


class SuscripcionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Suscripcion
        fields = [
            'id', 'membresia', 'fecha_inicio', 'fecha_fin',
            'estado', 'metodo', 'domiciliacion',
            'siguiente_cobro', 'ultimo_intento_cobro',
            'external_id', 'plano_externo',
            'creado', 'actualizado'
        ]
        read_only_fields = ['fecha_fin', 'siguiente_cobro']


class PagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pago
        fields = [
            'id', 'membresia', 'monto', 'fecha',
            'metodo', 'estado', 'referencia',
            'suscripcion', 'external_id',
            'respuesta_raw', 'creado', 'actualizado'
        ]
        read_only_fields = ['external_id', 'respuesta_raw']


class BiometriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Biometria
        fields = ['id', 'tipo', 'activo', 'creado', 'actualizado']


class AccesoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Acceso
        fields = [
            'id', 'tipo', 'dispositivo',
            'exito', 'referencia_biometria',
            'descripcion', 'creado', 'actualizado'
        ]


class AsistenciaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asistencia
        fields = [
            'id', 'fecha_hora_entrada', 'fecha_hora_salida',
            'acceso_entrada', 'acceso_salida',
            'creado', 'actualizado'
        ]


class RegistroWebhookSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistroWebhook
        fields = [
            'id', 'proveedor', 'evento_id',
            'tipo_evento', 'payload', 'encabezados',
            'procesado', 'procesado_en', 'error',
            'creado', 'actualizado'
        ]
        read_only_fields = ['procesado', 'procesado_en']

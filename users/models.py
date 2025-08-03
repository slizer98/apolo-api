from datetime import timedelta
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class TiempoModelo(models.Model):
    creado = models.DateTimeField("creado", auto_now_add=True)
    actualizado = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        abstract = True


class Membresia(TiempoModelo):
    nombre = models.CharField("nombre", max_length=50, unique=True)
    descripcion = models.TextField("descripción", blank=True)
    duracion_dias = models.PositiveIntegerField("duración (días)", help_text="Duración de la membresía en días")
    precio = models.DecimalField("precio", max_digits=10, decimal_places=2)
    activo = models.BooleanField("activa", default=True)

    class Meta:
        verbose_name = "membresía"
        verbose_name_plural = "membresías"

    def __str__(self):
        return self.nombre


class Usuario(AbstractUser, TiempoModelo):
    ESTADO_CHOICES = [
        ('activo', 'Activo'),
        ('suspendido', 'Suspendido'),
        ('cancelado', 'Cancelado'),
    ]

    GENERO_CHOICES = [
        ('masculino', 'Masculino'),
        ('femenino', 'Femenino'),
        ('otro', 'Otro'),
        ('prefiero_no_decir', 'Prefiero no decir'),
    ]

    membresia = models.ForeignKey(
        Membresia,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="usuarios",
        verbose_name="membresía"
    )
    estado = models.CharField("estado", max_length=20, choices=ESTADO_CHOICES, default='activo')
    fecha_inicio = models.DateField("fecha de inicio", null=True, blank=True)
    fecha_fin = models.DateField("fecha de fin", null=True, blank=True)
    telefono = models.CharField("teléfono", max_length=30, blank=True)
    fecha_nacimiento = models.DateField("fecha de nacimiento", null=True, blank=True)
    genero = models.CharField("género", max_length=30, choices=GENERO_CHOICES, blank=True)
    direccion = models.TextField("dirección", blank=True)
    ultima_entrada = models.DateTimeField("última entrada", null=True, blank=True)

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def __str__(self):
        nombre = self.get_full_name() or self.username
        return f"{nombre} ({self.username})"

    def calcular_fecha_fin(self):
        if self.membresia and self.fecha_inicio:
            return self.fecha_inicio + timedelta(days=self.membresia.duracion_dias)
        return None

    def save(self, *args, **kwargs):
        if self.membresia and self.fecha_inicio:
            self.fecha_fin = self.calcular_fecha_fin()
        super().save(*args, **kwargs)

    # Helpers de roles usando grupos de Django
    def pertenece_a_grupo(self, nombre_grupo: str) -> bool:
        return self.groups.filter(name=nombre_grupo).exists()

    @property
    def es_administrador(self):
        return self.is_staff or self.pertenece_a_grupo("Administrador")

    @property
    def es_entrenador(self):
        return self.pertenece_a_grupo("Entrenador")

    @property
    def es_cliente(self):
        return self.pertenece_a_grupo("Cliente")


class Contacto(TiempoModelo):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='contactos',
        on_delete=models.CASCADE,
        verbose_name="usuario"
    )
    nombre = models.CharField("nombre", max_length=100)
    relacion = models.CharField("relación", max_length=100, blank=True)
    telefono = models.CharField("teléfono", max_length=30, blank=True)
    correo = models.EmailField("correo electrónico", blank=True)
    es_emergencia = models.BooleanField("es contacto de emergencia", default=False)

    class Meta:
        verbose_name = "contacto"
        verbose_name_plural = "contactos"

    def __str__(self):
        tipo = "Emergencia" if self.es_emergencia else "Normal"
        return f"{self.nombre} ({tipo}) de {self.usuario.username}"


class Domiciliacion(TiempoModelo):
    TIPO_CHOICES = [
        ('cuenta_bancaria', 'Cuenta bancaria'),
        ('tarjeta', 'Tarjeta'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='domiciliaciones',
        on_delete=models.CASCADE,
        verbose_name="usuario"
    )
    tipo = models.CharField("tipo", max_length=30, choices=TIPO_CHOICES)
    proveedor = models.CharField("proveedor", max_length=50, help_text="Ej. stripe, openpay, conekta")
    customer_id = models.CharField("customer_id del proveedor", max_length=150, blank=True, null=True)
    metodo_pago_id = models.CharField("método de pago ID", max_length=150, blank=True, null=True)
    nombre_banco = models.CharField("nombre del banco", max_length=100, blank=True)
    titular = models.CharField("titular", max_length=150)
    ultimos4 = models.CharField("últimos 4 dígitos", max_length=4, blank=True)
    fecha_expiracion = models.CharField("fecha de expiración", max_length=10, blank=True)
    token_autorizacion = models.CharField(
        "token de autorización", max_length=255,
        help_text="Token seguro proporcionado por el proveedor de domiciliación (no guardar datos sensibles en claro)"
    )
    autorizado = models.BooleanField("autorizado", default=False)
    fecha_autorizacion = models.DateTimeField("fecha de autorización", null=True, blank=True)
    activo = models.BooleanField("activo", default=True)

    class Meta:
        verbose_name = "domiciliación"
        verbose_name_plural = "domiciliaciones"

    def __str__(self):
        return f"{self.usuario.username} - {self.get_tipo_display()} ({self.proveedor})"


class Suscripcion(TiempoModelo):
    ESTADO_CHOICES = [
        ('activa', 'Activa'),
        ('vencida', 'Vencida'),
        ('cancelada', 'Cancelada'),
        ('pendiente', 'Pendiente'),
    ]
    METODO_CHOICES = [
        ('domiciliado', 'Domiciliado'),
        ('manual', 'Manual'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='suscripciones',
        on_delete=models.CASCADE,
        verbose_name="usuario"
    )
    membresia = models.ForeignKey(
        Membresia,
        on_delete=models.PROTECT,
        verbose_name="membresía"
    )
    fecha_inicio = models.DateField("fecha de inicio")
    fecha_fin = models.DateField("fecha de fin", null=True, blank=True)
    estado = models.CharField("estado", max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    metodo = models.CharField("método", max_length=30, choices=METODO_CHOICES, default='manual')
    domiciliacion = models.ForeignKey(
        Domiciliacion,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name="domiciliación",
        related_name='suscripciones'
    )
    siguiente_cobro = models.DateField("siguiente cobro", null=True, blank=True)
    ultimo_intento_cobro = models.DateTimeField("último intento de cobro", null=True, blank=True)
    external_id = models.CharField(
        "ID externo de suscripción", max_length=150, blank=True, null=True,
        help_text="ID de la suscripción en la pasarela (ej. stripe_subscription_id)"
    )
    plano_externo = models.CharField(
        "plan externo", max_length=150, blank=True, null=True,
        help_text="Identificador del plan/membresía en la pasarela"
    )

    class Meta:
        verbose_name = "suscripción"
        verbose_name_plural = "suscripciones"

    def __str__(self):
        return f"{self.usuario.username} - {self.membresia.nombre} ({self.estado})"

    def calcular_fecha_fin(self):
        if self.fecha_inicio and self.membresia:
            return self.fecha_inicio + timedelta(days=self.membresia.duracion_dias)
        return None

    def guardar_siguiente_cobro(self):
        if self.estado == 'activa' and self.fecha_fin:
            self.siguiente_cobro = self.fecha_fin

    def save(self, *args, **kwargs):
        if not self.fecha_fin and self.fecha_inicio and self.membresia:
            self.fecha_fin = self.calcular_fecha_fin()
        if self.estado == 'activa' and not self.siguiente_cobro:
            self.guardar_siguiente_cobro()
        super().save(*args, **kwargs)


class Pago(TiempoModelo):
    METODO_CHOICES = [
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('otro', 'Otro'),
    ]
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('completado', 'Completado'),
        ('fallido', 'Fallido'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='pagos',
        on_delete=models.CASCADE,
        verbose_name="usuario"
    )
    membresia = models.ForeignKey(
        Membresia,
        on_delete=models.PROTECT,
        verbose_name="membresía"
    )
    monto = models.DecimalField("monto", max_digits=10, decimal_places=2)
    fecha = models.DateTimeField("fecha", default=timezone.now)
    metodo = models.CharField("método de pago", max_length=30, choices=METODO_CHOICES)
    estado = models.CharField("estado", max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    referencia = models.CharField("referencia", max_length=100, blank=True, null=True)
    suscripcion = models.ForeignKey(
        Suscripcion,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='pagos',
        verbose_name="suscripción"
    )
    external_id = models.CharField(
        "ID externo de pago", max_length=150, blank=True, null=True,
        help_text="ID de la transacción en la pasarela (ej. charge id)"
    )
    respuesta_raw = models.JSONField(
        "respuesta cruda", null=True, blank=True,
        help_text="Payload completo que vino del webhook para auditoría"
    )

    class Meta:
        verbose_name = "pago"
        verbose_name_plural = "pagos"

    def __str__(self):
        return f"Pago de {self.usuario.username} - {self.monto} ({self.estado})"


class Biometria(TiempoModelo):
    TIPO_CHOICES = [
        ('huella', 'Huella digital'),
        ('facial', 'Reconocimiento facial'),
        ('otro', 'Otro'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='biometrias',
        on_delete=models.CASCADE,
        verbose_name="usuario"
    )
    tipo = models.CharField("tipo", max_length=30, choices=TIPO_CHOICES)
    plantilla = models.BinaryField(
        "plantilla",
        help_text="Plantilla biométrica encriptada/segura. No almacenar en claro si es sensible."
    )
    activo = models.BooleanField("activo", default=True)

    class Meta:
        verbose_name = "biometría"
        verbose_name_plural = "biometrías"

    def __str__(self):
        return f"{self.usuario.username} - {self.get_tipo_display()}"


class Acceso(TiempoModelo):
    TIPO_INGRESO = [
        ('biometrico', 'Biométrico'),
        ('tarjeta', 'Tarjeta'),
        ('codigo', 'Código'),
        ('manual', 'Manual'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='accesos',
        on_delete=models.CASCADE,
        verbose_name="usuario"
    )
    tipo = models.CharField("tipo de ingreso", max_length=30, choices=TIPO_INGRESO)
    dispositivo = models.CharField("dispositivo", max_length=150, blank=True)
    exito = models.BooleanField("éxito", default=False)
    referencia_biometria = models.ForeignKey(
        Biometria,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name="referencia biométrica"
    )
    descripcion = models.TextField("descripción", blank=True)

    class Meta:
        verbose_name = "acceso"
        verbose_name_plural = "accesos"

    def __str__(self):
        estado = "OK" if self.exito else "FALLIDO"
        return f"{self.usuario.username} - {self.get_tipo_display()} ({estado}) en {self.creado.strftime('%Y-%m-%d %H:%M')}"


class Asistencia(TiempoModelo):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='asistencias',
        on_delete=models.CASCADE,
        verbose_name="usuario"
    )
    fecha_hora_entrada = models.DateTimeField("entrada")
    fecha_hora_salida = models.DateTimeField("salida", null=True, blank=True)
    acceso_entrada = models.ForeignKey(
        Acceso,
        null=True,
        blank=True,
        related_name='asistencias_como_entrada',
        on_delete=models.SET_NULL,
        verbose_name="acceso de entrada"
    )
    acceso_salida = models.ForeignKey(
        Acceso,
        null=True,
        blank=True,
        related_name='asistencias_como_salida',
        on_delete=models.SET_NULL,
        verbose_name="acceso de salida"
    )

    class Meta:
        verbose_name = "asistencia"
        verbose_name_plural = "asistencias"

    def __str__(self):
        return f"Asistencia de {self.usuario.username} el {self.fecha_hora_entrada.strftime('%Y-%m-%d %H:%M')}"


class RegistroWebhook(TiempoModelo):
    proveedor = models.CharField("proveedor", max_length=50)  # stripe, openpay, etc.
    evento_id = models.CharField("ID del evento", max_length=200, unique=True)
    tipo_evento = models.CharField("tipo de evento", max_length=150)
    payload = models.JSONField("payload")
    encabezados = models.JSONField("encabezados", blank=True, null=True)
    procesado = models.BooleanField("procesado", default=False)
    procesado_en = models.DateTimeField("procesado en", null=True, blank=True)
    error = models.TextField("error", blank=True)

    class Meta:
        verbose_name = "registro de webhook"
        verbose_name_plural = "registros de webhook"

    def __str__(self):
        return f"{self.proveedor} - {self.tipo_evento} ({self.evento_id})"

# users/permissions.py
from rest_framework import permissions

class EsAdmin(permissions.BasePermission):
    """
    Permite sólo a administradores (is_staff o miembros del grupo 'Administrador').
    Usar en endpoints que sólo el admin debe tocar.
    """
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and 
            user.is_authenticated and 
            (user.is_staff or user.pertenece_a_grupo("Administrador"))
        )


class EsPropioOAdmin(permissions.BasePermission):
    """
    Permite a un usuario ver/editar su propio recurso, o a un admin.
    Usar como permission_classes o en get_object_permissions.
    """
    def has_object_permission(self, request, view, obj):
        user = request.user
        # primero, los admins
        if user.is_staff or user.pertenece_a_grupo("Administrador"):
            return True
        # luego, si el objeto tiene atributo 'usuario', comparamos
        if hasattr(obj, 'usuario'):
            return obj.usuario == user
        # si el objeto es el mismo usuario (p. ej. perfil), comparamos instancias
        return obj == user

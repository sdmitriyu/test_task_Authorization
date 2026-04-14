from rest_framework import permissions
from django.contrib.auth.models import AnonymousUser


def has_permission(user, codename):
    """
    Проверяет, есть ли у пользователя разрешение с указанным codename.
    """
    # Если пользователь не авторизован — сразу отказ
    if not user or isinstance(user, AnonymousUser):
        return False
    
    # Проверяем разрешение через роли
    return user.roles.filter(permissions__codename=codename).exists()


def HasPermission(codename):
    """
    Фабрика permission-классов для DRF.
    """
    class PermissionClass(permissions.BasePermission):
        def has_permission(self, request, view):
            return has_permission(request.user, codename)
    
    return PermissionClass
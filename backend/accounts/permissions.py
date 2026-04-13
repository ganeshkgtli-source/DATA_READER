from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ["ADMIN", "SUPER_ADMIN"]


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.role == "SUPER_ADMIN"


class IsTradingUser(BasePermission):
    def has_permission(self, request, view):
        return request.user.role == "USER"
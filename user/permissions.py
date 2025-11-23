from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnUserOrIsStaffOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if view.action == "create":
            return request.user.is_staff
        return True

    def has_object_permission(self, request, view, obj):
        user_obj = request.user
        return (
                obj == user_obj
                or request.method in SAFE_METHODS
                or user_obj.is_staff
        )

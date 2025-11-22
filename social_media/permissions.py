from rest_framework.permissions import BasePermission, SAFE_METHODS


class RetrievePostFollowingUsers(BasePermission):
    def has_object_permission(self, request, view, obj):
        user_obj = request.user
        if user_obj.is_authenticated:
            return (
                obj.profile.user in user_obj.profile.following_users.all()
                or user_obj == obj.profile.user
            )
        return False


class IsOwnPostOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        user_obj = request.user
        # return obj.profile.user == user_obj or request.method in SAFE_METHODS
        return True

class IsOwnCommentOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        user_obj = request.user
        return (obj.post.profile.user == user_obj
                or request.method in SAFE_METHODS)


class IsOwnProfileOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        user_obj = request.user
        return obj.user == user_obj or request.method in SAFE_METHODS


class IsOwnImageOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return view.action != "create"

    def has_object_permission(self, request, view, obj):
        user_obj = request.user
        return (obj.post.profile.user == user_obj
                or request.method in SAFE_METHODS)


class IsStaffUpdateTag(BasePermission):
    def has_permission(self, request, view):
        if view.action == "create":
            return False
        return request.user.is_staff or view.action not in (
            "update",
            "partial_update",
            "destroy",
        )

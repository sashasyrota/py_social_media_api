from rest_framework.permissions import BasePermission


class RetrievePostFollowingUsers(BasePermission):
    def has_object_permission(self, request, view, obj):
        user_obj = request.user
        return obj.profile.user in user_obj.profile.following_users.all() or user_obj == obj.profile.user

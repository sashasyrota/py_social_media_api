from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView

from user.permissions import IsOwnUserOrIsStaffOrReadOnly
from user.serializers import (
    UserSerializer,
    UserListSerializer,
    EmailTokenObtainPairSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = get_user_model().objects.all()

    def get_serializer_class(self):
        if self.action in ("create", "update"):
            return UserSerializer
        return UserListSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny(),]
        return [IsOwnUserOrIsStaffOrReadOnly(),]


class EmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer

from rest_framework import viewsets

from social_media.models import Profile
from social_media.serializers import ProfileSerializer
from user.models import User
from user.serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    queryset = User.objects.all()

    # def perform_create(self, serializer):
    #     profile_obj = Profile.object.create()
    #     serializer.save(profile)
    #
    #

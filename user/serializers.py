from django.contrib.auth import get_user_model
from rest_framework import serializers

from social_media.models import Profile
from user.models import User


class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "first_name", "last_name", "email")


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "first_name", "last_name", "username", "password")
        read_only_fields = ("id", "is_staff")
        extra_kwargs = {
            "password": {
                "write_only": True,
                "min_length": 6,
                "style": {"input_type": "password"}
            }
        }

    def create(self, validated_data):
        user_model = get_user_model().objects.create_user(**validated_data)
        Profile.objects.create(user=user_model)
        return user_model
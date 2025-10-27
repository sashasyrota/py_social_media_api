from django.contrib.auth import get_user_model
from rest_framework import serializers

from social_media.models import Profile, Post, Comment


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ("id", "bio", "follow_users", "photo")

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        if request and 'follow_users' in fields:
            fields['follow_users'].child_relation.queryset = fields['follow_users'].child_relation.queryset.exclude(pk=request.user.id)
        return fields


class ProfileListSerializer(serializers.ModelSerializer):
    first_name = serializers.SlugRelatedField(read_only=True, source="user", slug_field="first_name")
    last_name = serializers.SlugRelatedField(read_only=True, source="user", slug_field="last_name")
    username = serializers.SlugRelatedField(read_only=True, source="user", slug_field="username")
    class Meta:
        model = Profile
        fields = ("id", "first_name", "last_name", "username", "photo")


class ProfileRetrieveSerializer(ProfileListSerializer):
    class Meta:
        model = Profile
        fields = ("id", "first_name", "last_name", "username", "photo", "bio", "follow_users")


class PostListSerializer(serializers.ModelSerializer):
    comments = serializers.SlugRelatedField(slug_field="text_comment", read_only=True, many=True)
    class Meta:
        model = Post
        fields = ("id", "profile", "text", "likes", "dislikes", "comments")


class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("id", "profile", "text")


class PostUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("id", "profile", "text", "likes", "dislikes")

    def validate(self, attrs):
        if attrs["likes"] and attrs["dislikes"]:
            raise serializers.ValidationError("Like and dislike cannot be at the same time")
        return attrs


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("id", "text_comment", "post")

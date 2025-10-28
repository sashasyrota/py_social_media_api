from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.fields import ListField

from social_media.models import Profile, Post, Comment


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ("id", "bio", "follow_users", "photo")

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        if request and 'follow_users' in fields:
            profile_id = request.parser_context["kwargs"]["pk"]
            retrieve_profile = Profile.objects.get(pk=profile_id)
            fields['follow_users'].child_relation.queryset = fields['follow_users'].child_relation.queryset.exclude(pk=request.user.id).filter(pk=retrieve_profile.user.id)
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
        fields = ("id", "first_name", "last_name", "username", "photo", "bio", "follow_users", "posts")


class PostListSerializer(serializers.ModelSerializer):
    count_likes = serializers.IntegerField()
    count_dislikes = serializers.IntegerField()
    comments = serializers.SlugRelatedField(slug_field="text_comment", read_only=True, many=True)
    class Meta:
        model = Post
        fields = ("id", "profile", "text", "count_likes", "count_dislikes", "comments")


class PostRetrieveSerializer(PostListSerializer):
    class Meta:
        model = Post
        fields = ("id", "profile", "text", "count_likes", "like", "count_dislikes", "dislike", "comments")


class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("id", "text", "image")


class PostLikeDislikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("id", "like", "dislike")


    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        if request and 'like' in fields:
            fields['like'].child_relation.queryset = fields['like'].child_relation.queryset.filter(pk=request.user.profile.id)
        if request and 'dislike' in fields:
            fields['dislike'].child_relation.queryset = fields['dislike'].child_relation.queryset.filter(pk=request.user.profile.id)
        return fields


    def validate(self, attrs):
        request = self.context.get("request")
        profile = request.user.profile
        if profile in attrs["like"] and profile in attrs["dislike"]:
            raise serializers.ValidationError("Like and dislike cannot be at the same time")
        return attrs


class PostUpdateSerializer(PostLikeDislikeSerializer):
    class Meta:
        model = Post
        fields = ("id", "text", "like", "dislike")


class PostImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("id", "image")

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("id", "text_comment", "post")

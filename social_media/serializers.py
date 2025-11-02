from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from py_social_media_api import settings
from social_media.models import Profile, Post, Comment, ImagePost, Hashtag


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ("id", "bio", "following_users", "photo")

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        if request and 'following_users' in fields:
            fields['following_users'].child_relation.queryset = fields['following_users'].child_relation.queryset.exclude(pk=request.user.id)
        return fields


class ProfileListSerializer(serializers.ModelSerializer):
    first_name = serializers.SlugRelatedField(read_only=True, source="user", slug_field="first_name")
    last_name = serializers.SlugRelatedField(read_only=True, source="user", slug_field="last_name")
    username = serializers.SlugRelatedField(read_only=True, source="user", slug_field="username")
    class Meta:
        model = Profile
        fields = ("id", "first_name", "last_name", "username", "photo")


class UserFollowListSerializer(serializers.ModelSerializer):
    model = settings.AUTH_USER_MODEL
    fields = ("username",)


class ProfileRetrieveSerializer(ProfileListSerializer):
    followers = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = ("id", "first_name", "last_name", "username", "photo", "bio", "following_users", "posts", "followers")

    def get_followers(self, obj):
        return [profile.user_id for profile in obj.user.profiles.all()]


class ImagePostSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImagePost
        fields = ("image",)


class PostSerializer(serializers.ModelSerializer):
    image_post = ImagePostSerializer()


class PostListSerializer(serializers.ModelSerializer):
    count_likes = serializers.IntegerField()
    count_dislikes = serializers.IntegerField()
    comments = serializers.SlugRelatedField(slug_field="text_comment", read_only=True, many=True)
    image_post = ImagePostSerializer(many=True)
    tag = serializers.SlugRelatedField(slug_field="name", read_only=True, many=True)
    class Meta:
        model = Post
        fields = ("id", "profile", "text", "count_likes", "count_dislikes", "comments", "image_post", "tag")


class PostRetrieveSerializer(PostListSerializer):
    class Meta:
        model = Post
        fields = ("id", "profile", "text", "count_likes", "like", "count_dislikes", "dislike", "comments", "tag")


class PostCreateSerializer(PostSerializer):
    class Meta:
        model = Post
        fields = ("id", "text", "tag", "image_post")

    def create(self, validated_data):
        with transaction.atomic():
            image_post_data = validated_data.pop('image_post')
            post = Post.objects.create(**validated_data)
            ImagePost.objects.create(post=post, **image_post_data)
            return post


# class PostLikeDislikeSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Post
#         fields = ("id", "like", "dislike")


class PostUpdateSerializer(PostSerializer):
    class Meta:
        model = Post
        fields = ("id", "text", "like", "dislike", "tag")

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

    # def update(self, instance, validated_data):
    #     with transaction.atomic():
    #         image_post_data = validated_data.pop('image_post')
    #         print(image_post_data)
    #         super().update(instance, validated_data)
    #         ImagePost.objects.create(post=instance, **image_post_data)
    #         return instance


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("id", "text_comment", "post")


class HashtagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hashtag
        fields = ("id", "name")
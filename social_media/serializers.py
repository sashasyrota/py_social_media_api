from rest_framework import serializers

from py_social_media_api import settings
from social_media.models import Profile, Post, Comment, Hashtag, ImagePost


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ("id", "bio", "following_users", "photo")

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if self.instance:  # FOR SWAGGER DOCS
            if self.instance.user != request.user:
                fields.pop("following_users")
        if request and "following_users" in fields:
            fields["following_users"].child_relation.queryset = fields[
                "following_users"
            ].child_relation.queryset.exclude(pk=request.user.id)
        return fields


class ProfileListSerializer(serializers.ModelSerializer):
    first_name = serializers.SlugRelatedField(
        read_only=True, source="user", slug_field="first_name"
    )
    last_name = serializers.SlugRelatedField(
        read_only=True, source="user", slug_field="last_name"
    )
    email = serializers.SlugRelatedField(
        read_only=True, source="user", slug_field="email"
    )

    class Meta:
        model = Profile
        fields = ("id", "first_name", "last_name", "email", "photo")


class UserFollowListSerializer(serializers.ModelSerializer):
    model = settings.AUTH_USER_MODEL
    fields = ("email",)


class ProfileRetrieveSerializer(ProfileListSerializer):
    followers = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = (
            "id",
            "first_name",
            "last_name",
            "photo",
            "bio",
            "following_users",
            "posts",
            "followers",
        )

    def get_followers(self, obj):
        return [profile.user_id for profile in obj.user.profiles.all()]


class ProfileRetrieveLikesDislikesSerializer(ProfileRetrieveSerializer):
    likes_to_posts = serializers.PrimaryKeyRelatedField(
        many=True, source="like", read_only=True
    )
    dislikes_to_posts = serializers.PrimaryKeyRelatedField(
        many=True, source="dislike", read_only=True
    )

    class Meta:
        model = Profile
        fields = (
            "id",
            "first_name",
            "last_name",
            "email",
            "photo",
            "bio",
            "following_users",
            "posts",
            "followers",
            "likes_to_posts",
            "dislikes_to_posts",
        )


class ImagePostSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImagePost
        fields = ("image",)


class ImagePostListSerializer(serializers.ModelSerializer):

    class Meta:
        model = ImagePost
        fields = ("id", "image", "post")

    def create(self, validated_data):
        post_obj = self.initial_data.pop("post_obj")[0]
        instance = ImagePost.objects.create(post=post_obj, **validated_data)
        return instance


class PostSerializer(serializers.ModelSerializer):
    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request and "like" in fields:
            fields["like"].child_relation.queryset = fields[
                "like"
            ].child_relation.queryset.filter(pk=request.user.profile.id)
        if request and "dislike" in fields:
            fields["dislike"].child_relation.queryset = fields[
                "dislike"
            ].child_relation.queryset.filter(pk=request.user.profile.id)
        return fields

    def validate(self, attrs):
        request = self.context.get("request")
        profile = request.user.profile
        if profile in attrs["like"] and profile in attrs["dislike"]:
            raise serializers.ValidationError(
                "Like and dislike cannot be at the same time"
            )
        return attrs


class PostListSerializer(serializers.ModelSerializer):
    count_likes = serializers.IntegerField()
    count_dislikes = serializers.IntegerField()
    comments = serializers.SlugRelatedField(
        slug_field="text_comment", read_only=True, many=True
    )
    tag = serializers.SlugRelatedField(
        slug_field="name",
        read_only=True,
        many=True
    )

    class Meta:
        model = Post
        fields = (
            "id",
            "profile",
            "text",
            "count_likes",
            "count_dislikes",
            "comments",
            "tag",
        )


class PostRetrieveSerializer(PostListSerializer):
    image = ImagePostSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "profile",
            "text",
            "count_likes",
            "like",
            "count_dislikes",
            "dislike",
            "comments",
            "tag",
            "image",
        )


class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("id", "text", "tag", "created_date_time")


class PostUpdateSerializer(PostSerializer):
    class Meta:
        model = Post
        fields = ("id", "text", "like", "dislike", "tag")


class PostLikeDislikeSerializer(PostSerializer):
    class Meta:
        model = Post
        fields = ("id", "like", "dislike")


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("id", "text_comment", "post")


class HashtagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hashtag
        fields = ("id", "name", "posts")

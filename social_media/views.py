from django.db.models.aggregates import Count
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from social_media.models import Profile, Post, Comment, Hashtag, ImagePost
from social_media.serializers import (
    ProfileSerializer,
    PostListSerializer,
    PostCreateSerializer,
    PostUpdateSerializer,
    CommentSerializer,
    ProfileListSerializer,
    ProfileRetrieveSerializer,
    PostRetrieveSerializer,
    ImagePostSerializer,
    HashtagSerializer,
    ImagePostListSerializer,
    PostLikeDislikeSerializer,
    ProfileRetrieveLikesDislikesSerializer,
)
from social_media.tasks import post_create
from social_media.permissions import (
    RetrievePostFollowingUsers,
    IsOwnCommentOrReadOnly,
    IsOwnProfileOrReadOnly,
    IsOwnImageOrReadOnly,
    IsStaffUpdateTag,
)


class ProfileViewSet(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet,
):
    serializer_class = ProfileSerializer
    queryset = Profile.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnProfileOrReadOnly]

    def get_serializer_class(self):
        if self.action == "list":
            return ProfileListSerializer
        elif (self.action == "retrieve"
              and self.get_object().user == self.request.user):
            return ProfileRetrieveLikesDislikesSerializer
        elif self.action == "retrieve":
            return ProfileRetrieveSerializer
        return ProfileSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        queryset = Profile.objects.all()
        query_param = self.request.query_params.get("email")
        if query_param:
            return queryset.filter(user__email__icontains=query_param)

        return queryset

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="email",
                description="filter by email",
                required=False,
                type=str,
            )
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request)


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()

    @action(methods=["POST"], detail=True, url_path="upload-image")
    def upload_image(self, request, pk=None):
        post_obj = self.get_object()
        request_data = request.data
        request_data["post_obj"] = post_obj
        serializer = self.get_serializer(data=request_data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=["POST"], detail=True, url_path="create-tag")
    def create_tag(self, request, pk=None):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_serializer_class(self):

        if self.action == "create":
            return PostCreateSerializer
        elif self.action == "upload_image":
            return ImagePostSerializer
        elif self.action == "create_tag":
            return HashtagSerializer
        elif (
            self.action in ("update", "partial_update")
            and self.request.user != self.get_object().profile.user
        ):
            return PostLikeDislikeSerializer
        elif self.action in ("update", "partial_update"):
            return PostUpdateSerializer
        elif self.action == "retrieve":
            return PostRetrieveSerializer
        return PostListSerializer

    def get_queryset(self):
        queryset = Post.objects.all().annotate(
            count_likes=Count("like"), count_dislikes=Count("dislike")
        )
        tag = self.request.query_params.get("tag")
        if self.action == "list" and tag:
            return queryset.filter(tag__name__icontains=tag)
        return queryset

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="tag",
                description="filter by tag",
                required=False,
                type=str,
            )
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request)

    def perform_create(self, serializer):
        data = serializer.data
        profile_id = self.request.user.profile.id
        future_datetime = data["created_date_time"]
        post_create.apply_async(args=(data, profile_id), eta=future_datetime)

    def get_permissions(self):
        if self.action == "create":
            return [
                IsAuthenticated(),
            ]
        elif self.action in ("update", "partial_update"):
            return [
                RetrievePostFollowingUsers(),
            ]
        return [
            AllowAny(),
        ]


class ImagePostViewSet(viewsets.ModelViewSet):
    queryset = ImagePost.objects.all()
    serializer_class = ImagePostListSerializer
    permission_classes = [
        IsOwnImageOrReadOnly,
    ]


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnCommentOrReadOnly]


class HashtagViewSet(viewsets.ModelViewSet):
    queryset = Hashtag.objects.all()
    serializer_class = HashtagSerializer
    permission_classes = [
        IsStaffUpdateTag,
    ]

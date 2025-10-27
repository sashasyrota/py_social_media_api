from django.db.models.aggregates import Count
from rest_framework import viewsets, mixins
from rest_framework.viewsets import GenericViewSet

from social_media.models import Profile, Post, Comment
from social_media.serializers import ProfileSerializer, PostListSerializer, PostCreateSerializer, PostUpdateSerializer, \
    CommentSerializer, ProfileListSerializer, ProfileRetrieveSerializer


class ProfileViewSet(mixins.CreateModelMixin,
                   mixins.RetrieveModelMixin,
                   mixins.UpdateModelMixin,
                   mixins.DestroyModelMixin,
                   mixins.ListModelMixin,
                   GenericViewSet):
    serializer_class = ProfileSerializer
    queryset = Profile.objects.all()

    def get_serializer_class(self):
        if self.action == "list":
            return ProfileListSerializer
        elif self.action == "retrieve":
            return ProfileRetrieveSerializer
        return ProfileSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()

    def get_serializer_class(self):
        if self.action == "create":
            return PostCreateSerializer
        elif self.action == "update":
            return PostUpdateSerializer
        return PostListSerializer


    def get_queryset(self):
        if self.action in ("list", "retrieve"):
            return Post.objects.all().annotate(num_likes=Count("likes"), num_dislikes=Count("dislikes"))
        return Post.objects.all()


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer

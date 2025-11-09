import os

from celery import shared_task
from django.contrib.auth import get_user_model

from social_media.models import Profile
from social_media.serializers import PostCreateSerializer

os.environ.setdefault("FORKED_BY_MULTIPROCESSING", "1")


@shared_task
def post_create(data, profile_id):
    serializer = PostCreateSerializer(data=data)
    serializer.is_valid(raise_exception=True)
    profile = Profile.objects.get(pk=profile_id)
    serializer.save(profile=profile)

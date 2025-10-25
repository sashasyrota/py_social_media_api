from django.db import models
from django.db.models import CASCADE

from py_social_media_api import settings
from py_social_media_api.settings import AUTH_USER_MODEL


class Profile(models.Model):
    bio = models.CharField(max_length=255)
    follow_users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="profiles")
    photo = models.ImageField()
    user = models.OneToOneField(AUTH_USER_MODEL, on_delete=CASCADE, related_name="profile")


class Post(models.Model):
    profile = models.ForeignKey(Profile, related_name="posts", on_delete=models.CASCADE)
    text = models.TextField(max_length=10000)
    likes = models.ForeignKey(Profile, related_name="likes", on_delete=models.CASCADE)
    dislikes = models.ForeignKey(Profile, related_name="dislikes", on_delete=models.CASCADE)
    comment = models.TextField(max_length=2000)

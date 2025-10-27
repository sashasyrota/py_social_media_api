import os

from django.db import models
from django.db.models import CASCADE, Q
from django.db.models.constraints import CheckConstraint

from py_social_media_api import settings
from py_social_media_api.settings import AUTH_USER_MODEL


def get_upload_path(instance, filename):
    return os.path.join("images", "photo", str(instance.pk) , filename)


class Profile(models.Model):
    bio = models.CharField(max_length=255, blank=True)
    follow_users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="profiles", blank=True)
    photo = models.ImageField(null=True, blank=True, upload_to=get_upload_path)
    user = models.OneToOneField(AUTH_USER_MODEL, on_delete=CASCADE, related_name="profile")

    def __str__(self):
        return f"{self.user}"


class Post(models.Model):
    profile = models.ForeignKey(Profile, related_name="posts", on_delete=models.CASCADE)
    text = models.TextField(max_length=10000)
    likes = models.BooleanField(null=True, blank=True)
    dislikes = models.BooleanField(null=True, blank=True)

    def __str__(self):
        return f"post id: {self.id}, profile: {self.profile.user}"



class Comment(models.Model):
    post = models.ForeignKey(Post, related_name="comments", on_delete=models.CASCADE)
    text_comment = models.TextField(max_length=2000, null=True, blank=True)

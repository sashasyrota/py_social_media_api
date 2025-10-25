from django.db import models

from py_social_media_api import settings


class Profile(models.Model):
    bio = models.CharField(max_length=255)
    follow_users = models.ManyToManyField(settings.AUTH_USER_MODEL)
    photo = models.ImageField()


class Post(models.Model):
    profile = models.ForeignKey(Profile, related_name="posts", on_delete=models.CASCADE)
    text = models.TextField(max_length=10000)
    likes = models.ForeignKey(Profile, related_name="likes", on_delete=models.CASCADE)
    dislikes = models.ForeignKey(Profile, related_name="dislikes", on_delete=models.CASCADE)
    comment = models.TextField(max_length=2000)

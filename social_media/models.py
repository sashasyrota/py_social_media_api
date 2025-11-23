import os

from django.db import models
from django.db.models import CASCADE

from py_social_media_api import settings
from py_social_media_api.settings import AUTH_USER_MODEL


def get_upload_path_photo(instance, filename):
    return os.path.join("photo", str(instance.pk), filename)


def get_upload_path_image(instance, filename):
    return os.path.join("image", str(instance.post.pk), filename)


class Profile(models.Model):
    bio = models.CharField(max_length=255, blank=True)
    following_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="profiles", blank=True
    )
    photo = models.ImageField(
        null=True,
        blank=True,
        upload_to=get_upload_path_photo
    )
    user = models.OneToOneField(
        AUTH_USER_MODEL, on_delete=CASCADE, related_name="profile"
    )

    def __str__(self):
        return f"{self.user}"


class Hashtag(models.Model):
    name = models.CharField(max_length=64)

    def __str__(self):
        return self.name


class Post(models.Model):
    profile = models.ForeignKey(
        Profile,
        related_name="posts",
        on_delete=models.CASCADE
    )
    text = models.TextField(max_length=10000)
    like = models.ManyToManyField(Profile, related_name="like", blank=True)
    dislike = models.ManyToManyField(
        Profile,
        related_name="dislike",
        blank=True
    )
    tag = models.ManyToManyField(
        Hashtag,
        related_name="posts",
        blank=True
    )
    created_date_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"post id: {self.id}, profile: {self.profile.user}"


class ImagePost(models.Model):
    post = models.ForeignKey(
        Post, related_name="image", null=True, on_delete=models.CASCADE
    )
    image = models.ImageField(
        null=True, blank=True, upload_to=get_upload_path_image
    )


class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        related_name="comments",
        on_delete=models.CASCADE
    )
    text_comment = models.TextField(max_length=2000, null=True, blank=True)

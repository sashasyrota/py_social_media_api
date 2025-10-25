from django.db import models

class Profile(models.Model):
    Bio = models.CharField(max_length=255)
    Follow_users = models.ManyToManyField(User)
    Photo = models.ImageField()


class Post(models.Model):
    Profile = models.ForeignKey(Profile, related_name="posts", on_delete=models.CASCADE)
    Text = models.TextField(max_length=10000)
    Likes = models.ForeignKey(Profile, related_name="likes", on_delete=models.CASCADE)
    Dislikes = models.ForeignKey(Profile, related_name="dislikes", on_delete=models.CASCADE)
    Comment = models.TextField(max_length=2000)

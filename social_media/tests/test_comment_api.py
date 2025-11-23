from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Profile, Post, Comment
from social_media.serializers import CommentSerializer
from social_media.tests.test_post_api import post_sample
from social_media.tests.test_profile_api import user_model, profile_model

COMMENT_URL = reverse("social_media:comment-list")


def comment_detail_url(pk: int):
    return reverse("social_media:comment-detail", args=(pk,))


def comment_sample(**kwargs):
    return Comment.objects.create(**kwargs)


class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test", password="test",
            first_name="test", last_name="test"
        )
        self.profile = Profile.objects.create(
            user=self.user, bio="test"
        )
        self.post = post_sample(profile=self.profile, text="test_text")
        self.comment = comment_sample(
            text_comment="test_text", post=self.post
        )

    def test_only_get_request_available(self):
        comments = Comment.objects.all()
        serializer = CommentSerializer(comments, many=True)
        result_list = self.client.get(COMMENT_URL)
        result_retrieve = self.client.get(
            comment_detail_url(self.comment.id)
        )
        result_create = self.client.post(COMMENT_URL)
        result_update = self.client.put(
            comment_detail_url(self.comment.id)
        )
        result_partial_update = self.client.patch(
            comment_detail_url(self.comment.id)
        )
        result_destroy = self.client.delete(
            comment_detail_url(self.comment.id)
        )
        self.assertEqual(result_list.data, serializer.data)
        self.assertEqual(result_list.status_code, status.HTTP_200_OK)
        self.assertEqual(
            result_create.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(result_retrieve.status_code, status.HTTP_200_OK)
        self.assertEqual(
            result_update.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_destroy.status_code, status.HTTP_403_FORBIDDEN
        )


class AuthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test", password="test",
            first_name="test", last_name="test"
        )
        self.profile = profile_model(user=self.user, bio="test")
        self.client.force_authenticate(user=self.user)
        self.post = Post.objects.create(profile=self.profile, text="test_text")
        self.comment = comment_sample(text_comment="test_text", post=self.post)

    def test_update_own_image_post(self):
        result_update = self.client.put(
            comment_detail_url(self.comment.id),
            data={"text_comment": "test_comment12", "post": self.post.id}
        )
        result_partial_update = self.client.patch(
            comment_detail_url(self.comment.id),
            data={"text_comment": "test_comment12"}
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            result_partial_update.status_code, status.HTTP_200_OK
        )

    def test_update_other_image_post_denied(self):
        user1 = user_model(
            email="test1@test.test", password="test1",
            first_name="test1", last_name="test1"
        )
        profile1 = profile_model(user=user1, bio="test1")
        post1 = post_sample(profile=profile1, text="test_text1")
        comment1 = comment_sample(
            text_comment="test_text1", post=post1
        )
        result_update = self.client.put(
            comment_detail_url(comment1.id),
            data={"text_comment": "test_test1", "post": post1}
        )
        result_partial_update = self.client.patch(
            comment_detail_url(comment1.id),
            data={"text_comment": "test_comment12"}
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code, status.HTTP_403_FORBIDDEN
        )

    def test_destroy_own_image_post(self):
        result_destroy = self.client.delete(
            comment_detail_url(self.comment.id)
        )
        self.assertEqual(
            result_destroy.status_code, status.HTTP_204_NO_CONTENT
        )

    def test_destroy_other_post_denied(self):
        user1 = user_model(
            email="test1@test.test", password="test1",
            first_name="test1", last_name="test1"
        )
        profile1 = profile_model(user=user1, bio="test1")
        post1 = post_sample(profile=profile1, text="test_text1")
        comment1 = comment_sample(text_comment="test_text1", post=post1)
        result_destroy = self.client.delete(comment_detail_url(comment1.id))
        self.assertEqual(result_destroy.status_code, status.HTTP_403_FORBIDDEN)

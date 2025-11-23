from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Profile, Post, Hashtag
from social_media.serializers import HashtagSerializer
from social_media.tests.test_post_api import post_sample
from social_media.tests.test_profile_api import user_model, profile_model

HASHTAG_URL = reverse("social_media:hashtag-list")


def hashtag_detail_url(pk: int):
    return reverse(
        "social_media:hashtag-detail", args=(pk,)
    )


def hashtag_sample(**kwargs):
    return Hashtag.objects.create(**kwargs)


class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test", password="test",
            first_name="test", last_name="test"
        )
        self.profile = Profile.objects.create(user=self.user, bio="test")
        self.post = post_sample(profile=self.profile, text="test_text")
        self.hashtag = hashtag_sample(name="test")

    def test_only_get_request_available(self):
        hashtags = Hashtag.objects.all()
        serializer = HashtagSerializer(hashtags, many=True)
        result_list = self.client.get(HASHTAG_URL)
        result_retrieve = self.client.get(hashtag_detail_url(self.hashtag.id))
        result_create = self.client.post(HASHTAG_URL)
        result_update = self.client.put(hashtag_detail_url(self.hashtag.id))
        result_partial_update = self.client.patch(
            hashtag_detail_url(self.hashtag.id)
        )
        result_destroy = self.client.delete(
            hashtag_detail_url(self.hashtag.id)
        )
        self.assertEqual(serializer.data, result_list.data)
        self.assertEqual(
            result_list.status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            result_create.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_retrieve.status_code, status.HTTP_200_OK
        )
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
        self.post = Post.objects.create(
            profile=self.profile, text="test_text"
        )
        self.hashtag = hashtag_sample(name="test")

    def test_update_hashtag_is_staff_required(self):
        result_update = self.client.put(
            hashtag_detail_url(self.hashtag.id),
            data={"name": "test_hashtag"}
        )
        result_partial_update = self.client.patch(
            hashtag_detail_url(self.hashtag.id),
            data={"name": "test_comment12"}
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code, status.HTTP_403_FORBIDDEN
        )

    def test_destroy_hashtag_is_staff_required(self):
        result_destroy = self.client.delete(
            hashtag_detail_url(self.hashtag.id)
        )
        self.assertEqual(result_destroy.status_code, status.HTTP_403_FORBIDDEN)


class IsStaffTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test", password="test",
            first_name="test", last_name="test", is_staff=True
        )
        self.profile = profile_model(user=self.user, bio="test")
        self.client.force_authenticate(user=self.user)
        self.post = Post.objects.create(profile=self.profile, text="test_text")
        self.hashtag = hashtag_sample(name="test")

    def test_update_hashtag(self):
        result_update = self.client.put(
            hashtag_detail_url(self.hashtag.id),
            data={"name": "test_hashtag"}
        )
        result_partial_update = self.client.patch(
            hashtag_detail_url(self.hashtag.id),
            data={"name": "test_comment12"}
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            result_partial_update.status_code, status.HTTP_200_OK
        )

    def test_destroy_hashtag(self):
        result_destroy = self.client.delete(
            hashtag_detail_url(self.hashtag.id)
        )
        self.assertEqual(
            result_destroy.status_code,
            status.HTTP_204_NO_CONTENT
        )

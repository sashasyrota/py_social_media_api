from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Profile, Post, ImagePost
from social_media.tests.test_post_api import post_sample
from social_media.tests.test_profile_api import (
    user_model,
    profile_model,
    create_default_image
)

IMAGE_POST_URL = reverse("social_media:imagepost-list")


def image_post_detail_url(pk: int):
    return reverse("social_media:imagepost-detail", args=(pk,))


def image_post_sample(**kwargs):
    return ImagePost.objects.create(**kwargs)


class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test", password="test",
            first_name="test", last_name="test"
        )
        self.profile = Profile.objects.create(user=self.user, bio="test")
        self.post = post_sample(profile=self.profile, text="test_text")
        self.image = create_default_image().name
        self.image_post = image_post_sample(
            post=self.post, image=self.image
        )
        self.image_posts = ImagePost.objects.all()

    def test_only_get_request_available(self):

        result_list = self.client.get(IMAGE_POST_URL)
        result_retrieve = self.client.get(
            image_post_detail_url(self.image_post.id)
        )
        result_create = self.client.post(IMAGE_POST_URL)
        result_update = self.client.put(
            image_post_detail_url(self.image_post.id)
        )
        result_partial_update = self.client.patch(
            image_post_detail_url(self.image_post.id)
        )
        result_destroy = self.client.delete(
            image_post_detail_url(self.image_post.id)
        )
        self.assertEqual(result_list.status_code, status.HTTP_200_OK)
        self.assertEqual(
            result_create.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(result_retrieve.status_code, status.HTTP_200_OK)
        self.assertEqual(
            result_update.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_destroy.status_code,
            status.HTTP_403_FORBIDDEN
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
        self.image = create_default_image().name
        self.image_post = image_post_sample(
            post=self.post, image=self.image
        )

    def test_update_own_image_post(self):
        image1 = create_default_image()
        result_update = self.client.put(
            image_post_detail_url(self.image_post.id),
            data={"image": image1, "post": self.post.id}
        )
        result_partial_update = self.client.patch(
            image_post_detail_url(self.image_post.id),
            data={"image": image1}
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_200_OK
        )
        self.assertNotEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_update_other_image_post_denied(self):
        user1 = user_model(
            email="test1@test.test", password="test1",
            first_name="test1", last_name="test1"
        )
        profile1 = profile_model(user=user1, bio="test1")
        post1 = post_sample(profile=profile1, text="test_text1")
        image1 = create_default_image()
        image_post1 = image_post_sample(
            post=post1, image=image1.name
        )
        result_update = self.client.put(
            image_post_detail_url(image_post1.id),
            data={"image": self.image, "post": post1}
        )
        result_partial_update = self.client.patch(
            image_post_detail_url(image_post1.id),
            data={"image": self.image}
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_destroy_own_image_post(self):
        result_destroy = self.client.delete(
            image_post_detail_url(self.image_post.id)
        )
        self.assertEqual(
            result_destroy.status_code,
            status.HTTP_204_NO_CONTENT
        )

    def test_destroy_other_post_denied(self):
        user1 = user_model(
            email="test1@test.test", password="test1",
            first_name="test1", last_name="test1"
        )
        profile1 = profile_model(user=user1, bio="test1")
        post1 = post_sample(
            profile=profile1, text="test_text1"
        )
        image1 = create_default_image()
        image_post1 = image_post_sample(
            post=post1, image=image1.name
        )
        result_destroy = self.client.delete(
            image_post_detail_url(image_post1.id)
        )
        self.assertEqual(result_destroy.status_code, status.HTTP_403_FORBIDDEN)

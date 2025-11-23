import datetime
from unittest.mock import patch

from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Profile, Post, Hashtag
from social_media.serializers import (
    PostListSerializer,
    PostRetrieveSerializer
)
from social_media.tests.test_profile_api import (
    user_model,
    profile_model,
    create_default_image
)

POST_URL = reverse("social_media:post-list")


def post_detail_url(pk: int):
    return reverse(
        "social_media:post-detail", args=(pk,)
    )


def post_sample(**kwargs):
    return Post.objects.create(**kwargs)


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
        self.post = post_sample(
            profile=self.profile, text="test_text"
        )
        self.posts = Post.objects.all()

    def test_only_get_request_available(self):
        serializer = PostListSerializer(self.posts, many=True)
        result_list = self.client.get(POST_URL)
        result_retrieve = self.client.get(
            post_detail_url(self.post.id)
        )
        result_create = self.client.post(POST_URL)
        result_update = self.client.put(
            post_detail_url(self.post.id)
        )
        result_partial_update = self.client.patch(
            post_detail_url(self.post.id)
        )
        result_destroy = self.client.delete(
            post_detail_url(self.post.id)
        )
        self.assertEqual(
            result_list.status_code, status.HTTP_200_OK
        )
        self.assertEqual(result_list.data, serializer.data)
        self.assertEqual(
            result_create.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_retrieve.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_update.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(result_destroy.status_code, status.HTTP_403_FORBIDDEN)

    def test_filter_by_tag(self):
        self.post1 = post_sample(profile=self.profile, text="test_text1")
        self.tag = Hashtag.objects.create(name="test_tag")
        self.tag.posts.set([self.post,])
        result = self.client.get(f"{POST_URL}?tag=est_t")
        result_list = self.posts.filter(tag__name__icontains="est_t")
        serializer = PostListSerializer(result_list, many=True)
        self.assertEqual(result.data, serializer.data)

    def test_likes_and_dislikes_and_comments_fields_in_list(self):
        result_list = self.client.get(POST_URL)
        for result in result_list.data:
            for field in (
                    "count_likes", "count_dislikes", "comments"
            ):
                self.assertIn(field, result)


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

    def test_retrieve_own_post_serializer(self):
        result = self.client.get(post_detail_url(self.post.id))
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        serializer = PostRetrieveSerializer(self.post)
        self.assertEqual(result.data, serializer.data)

    def test_retrieve_following_user_post_serializer(self):
        self.user1 = user_model(
            email="test1@test.test", password="test1",
            first_name="test1", last_name="test1"
        )
        self.profile1 = profile_model(user=self.user1, bio="test1")
        self.post1 = post_sample(profile=self.profile1, text="test_text1")
        self.profile.following_users.set([self.user1,])
        result = self.client.get(post_detail_url(self.post1.id))
        serializer = PostRetrieveSerializer(self.post1)
        serializer_data = serializer.data
        self.assertEqual(result.data, serializer_data)

    def test_not_following_user_post_retrieve_update_delete_denied(self):
        self.user2 = user_model(
            email="test2@test.test", password="test2",
            first_name="test2", last_name="test2"
        )
        self.profile2 = profile_model(
            user=self.user2, bio="test2"
        )
        self.post2 = post_sample(
            profile=self.profile2, text="test_text2"
        )
        result_retrieve = self.client.get(
            post_detail_url(self.post2.id)
        )
        result_update = self.client.patch(
            post_detail_url(self.post2.id),
            data={"text": "12345"}
        )
        result_delete = self.client.delete(
            post_detail_url(self.post2.id)
        )
        self.assertEqual(
            result_retrieve.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_update.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_delete.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_create_post_without_datetime(self):
        result_create = self.client.post(
            POST_URL,
            data={
                "text": "test_create_text",
                "profile": self.profile
            }
        )
        self.assertEqual(result_create.status_code, status.HTTP_201_CREATED)

    def test_create_post_with_datetime(self):
        with patch(
                "social_media.tasks.post_create.apply_async"
        ) as mock_apply_async:
            t_delta = datetime.timedelta(0, 0, 0, 0, 15)
            future_time = datetime.datetime.now() + t_delta
            result_create = self.client.post(
                POST_URL,
                data={
                    "text": "test_create_text",
                    "profile": self.profile,
                    "created_date_time": future_time
                }
            )
            self.assertEqual(
                mock_apply_async.call_args.kwargs.get("eta"),
                result_create.data["created_date_time"]
            )

    def test_update_own_post(self):
        data_update = {
            "text": "test_create_text1", "profile": self.profile
        }
        data_partial_update = {"text": "test_create_text2"}
        result_update = self.client.put(
            post_detail_url(self.post.id), data=data_update
        )
        result_partial_update = self.client.patch(
            post_detail_url(self.post.id), data=data_partial_update
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            result_partial_update.status_code, status.HTTP_200_OK
        )

    def test_update_other_post_denied(self):
        user1 = user_model(
            email="test1@test.test", password="test1",
            first_name="test1", last_name="test1"
        )
        profile1 = profile_model(user=user1, bio="test1")
        post1 = post_sample(profile=profile1, text="test_text1")
        data_update = {"text": "test_create_text1"}
        data_partial_update = {"text": "test_create_text2"}
        result_update = self.client.put(
            post_detail_url(post1.id), data=data_update
        )
        result_partial_update = self.client.patch(
            post_detail_url(post1.id), data=data_partial_update
        )
        self.assertEqual(
            result_update.status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_destroy_own_post(self):
        self.client.force_authenticate(user=self.user)
        result_destroy = self.client.delete(
            post_detail_url(self.post.id)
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
        post1 = post_sample(profile=profile1, text="test_text1")
        result_destroy = self.client.delete(post_detail_url(post1.id))
        self.assertEqual(result_destroy.status_code, status.HTTP_403_FORBIDDEN)

    def test_image_field_in_post_retrieve(self):
        result_retrieve = self.client.get(post_detail_url(self.post.id))
        self.assertIn("image", result_retrieve.data)

    def test_upload_image_post(self):
        image = create_default_image()
        result = self.client.post(
            f"{post_detail_url(self.post.id)}upload-image/",
            data={"image": image}
        )
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        self.assertTrue(result.data.get("image"))

    def test_tag_create_action(self):
        result = self.client.post(
            f"{post_detail_url(self.post.id)}create-tag/",
            data={"name": "Test_tag"}
        )
        self.assertEqual(result.status_code, status.HTTP_200_OK)

import tempfile

from PIL import Image
from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model


from social_media.models import Profile
from social_media.serializers import (
    ProfileListSerializer,
    ProfileRetrieveSerializer
)


def create_default_image():
    ntf = tempfile.NamedTemporaryFile(suffix=".jpg")
    img = Image.new("RGB", (10, 10))
    img.save(ntf, format="JPEG")
    ntf.seek(0)
    return ntf


PROFILE_URL = reverse("social_media:profile-list")


def user_model(
        email: str, password: str,
        first_name: str, last_name: str, **kwargs
):
    return get_user_model().objects.create(
        email=email, password=password,
        first_name=first_name, last_name=last_name,
        **kwargs
    )


def profile_detail_url(pk: int):
    return reverse("social_media:profile-detail", args=(pk,))


def profile_model(user: get_user_model(), bio: str, **kwargs):
    return Profile.objects.create(user=user, bio=bio, **kwargs)


class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test",
            password="test",
            first_name="test",
            last_name="test"
        )
        self.profile = Profile.objects.create(
            user=self.user, bio="test"
        )

    def test_only_get_request_available(self):
        profiles = Profile.objects.all()
        serializer = ProfileListSerializer(profiles, many=True)
        result_list = self.client.get(PROFILE_URL)
        result_create = self.client.post(PROFILE_URL)
        result_retrieve = self.client.get(
            profile_detail_url(self.profile.id)
        )
        result_update = self.client.put(
            profile_detail_url(self.profile.id),
            data={"bio": "testnew", "user": self.user}
        )
        result_partial_update = self.client.patch(
            profile_detail_url(self.profile.id),
            data={"bio": "testnew"}
        )
        result_destroy = self.client.delete(
            profile_detail_url(self.profile.id)
        )
        self.assertEqual(result_list.status_code, status.HTTP_200_OK)
        self.assertEqual(result_list.data, serializer.data)
        self.assertEqual(result_create.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(result_retrieve.status_code, status.HTTP_200_OK)
        self.assertEqual(result_update.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(result_destroy.status_code, status.HTTP_403_FORBIDDEN)

    def test_filter_by_email(self):
        self.user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        self.profile1 = profile_model(user=self.user1, bio="test1")
        result_with_query = self.client.get(f"{PROFILE_URL}?email=est1@")
        result_list = Profile.objects.filter(user__email__icontains="est1@")
        serializer = ProfileListSerializer(result_list, many=True)
        self.assertEqual(result_with_query.data, serializer.data)

    def test_following_users_and_followers_fields_in_retrieve(self):
        result_retrieve = self.client.get(profile_detail_url(self.profile.id))
        for field in ("following_users", "followers"):
            self.assertIn(field, result_retrieve.data)


class AuthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test",
            password="test",
            first_name="test",
            last_name="test"
        )
        self.profile = profile_model(user=self.user, bio="test")
        self.client.force_authenticate(user=self.user)

    def test_retrieve_own_profile_serializer(self):
        result = self.client.get(profile_detail_url(self.profile.id))
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        serializer = ProfileRetrieveSerializer(self.profile)
        self.assertEqual(result.data, serializer.data)

    def test_retrieve_other_profile_serializer(self):
        self.user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        self.profile1 = profile_model(user=self.user1, bio="test1")
        result = self.client.get(profile_detail_url(self.profile1.id))
        serializer = ProfileRetrieveSerializer(self.profile1)
        serializer_data = serializer.data
        serializer_data.pop("likes_to_posts")
        serializer_data.pop("dislikes_to_posts")
        self.assertEqual(result.data, serializer_data)

    def test_create_profile_required(self):
        result_create = self.client.post(PROFILE_URL)
        self.assertEqual(
            result_create.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def test_update_partial_update_own_profile(self):
        data = {"bio": "testnew", "user": self.user}
        result_update = self.client.put(
            profile_detail_url(self.profile.id), data=data
        )
        result_partial_update = self.client.patch(
            profile_detail_url(self.profile.id), data=data
        )
        self.assertEqual(result_update.status_code, status.HTTP_200_OK)
        self.assertEqual(result_partial_update.status_code, status.HTTP_200_OK)

    def test_update_other_profile_denied(self):
        self.user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        self.profile1 = profile_model(
            user=self.user1,
            bio="test1"
        )
        result_update = self.client.put(
            profile_detail_url(self.profile1.id),
            data={"bio": "testnew", "user": self.user1}
        )
        result_partial_update = self.client.patch(
            profile_detail_url(self.profile1.id),
            data={"bio": "testnew"}
        )
        self.assertEqual(
            result_update.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_destroy_profile_with_user(self):
        self.client.force_authenticate(user=self.user)
        result_destroy = self.client.delete(
            profile_detail_url(self.profile.id)
        )
        self.assertEqual(
            result_destroy.status_code,
            status.HTTP_204_NO_CONTENT
        )
        self.assertNotIn(self.user, get_user_model().objects.all())

    def test_destroy_other_profile_denied(self):
        self.user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        self.profile1 = profile_model(
            user=self.user1,
            bio="test1"
        )
        result_destroy = self.client.delete(
            profile_detail_url(self.profile1.id)
        )
        self.assertEqual(result_destroy.status_code, status.HTTP_403_FORBIDDEN)

    def test_likes_dislikes_to_posts(self):
        self.user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        self.profile1 = profile_model(
            user=self.user1,
            bio="test1"
        )
        result_retrieve_my_profile = self.client.get(
            profile_detail_url(self.profile.id)
        )
        for field in ("likes_to_posts", "dislikes_to_posts"):
            self.assertIn(field, result_retrieve_my_profile.data)

    def test_check_following_user_queryset_exclude_current_user(self):
        self.user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        self.profile1 = profile_model(
            user=self.user1, bio="test1"
        )
        result_retrieve_my_profile = self.client.put(
            profile_detail_url(self.profile.id)
        )
        field_queryset = (
            result_retrieve_my_profile
            .data.serializer
            .fields["following_users"]
            .child_relation.queryset.all()
        )
        self.assertNotIn(self.user, field_queryset)

    def test_photo_field_profile_serializer(self):
        result = self.client.put(profile_detail_url(self.profile.id))
        self.assertIn("photo", result.data)

    def test_photo_upload_update(self):
        photo = create_default_image()
        result = self.client.patch(
            profile_detail_url(self.profile.id),
            {"photo": photo}, format="multipart"
        )
        self.assertTrue(result.data["photo"])

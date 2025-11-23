from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Profile
from social_media.tests.test_profile_api import user_model
from user.serializers import UserSerializer

USER_URL = reverse("user:user-list")


def user_detail_url(pk: int):
    return reverse("user:user-detail", args=(pk,))


class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test",
            password="test",
            first_name="test",
            last_name="test"
        )

    def test_email_instead_login_field(self):
        result = self.client.post(USER_URL)
        fields = result.data.serializer.fields
        for field in ("email", "password"):
            self.assertIn(field, fields)
        self.assertNotIn("login", fields)

    def test_post_serializer_fields(self):
        serializer = UserSerializer()
        result = self.client.post(USER_URL)
        fields = result.data.serializer.fields
        self.assertEqual(dict(serializer.fields).keys(), dict(fields).keys())

    def test_retrieve_user(self):
        result = self.client.get(user_detail_url(self.user.pk))
        self.assertEqual(result.status_code, status.HTTP_200_OK)

    def test_update_user_denied(self):
        result_update = self.client.put(
            user_detail_url(self.user.pk),
            data={
                "email": "test@test.test",
                "password": "test1",
                "first_name": "test",
                "last_name": "test"}
        )
        result_partial_update = self.client.patch(
            user_detail_url(self.user.pk),
            data={"password": "test1"}
        )
        self.assertEqual(
            result_update.status_code,
            status.HTTP_403_FORBIDDEN)

        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_delete_user_denied(self):
        result_update = self.client.delete(user_detail_url(self.user.pk))
        self.assertEqual(result_update.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_user_with_profile(self):
        result_create = self.client.post(
            USER_URL,
            data={
                "email": "testtest@test.test",
                "password": "testtest1"
            }
        )
        user_id = result_create.data["id"]
        user = get_user_model().objects.get(pk=user_id)
        profile = Profile.objects.get(user__id=user_id)
        self.assertEqual(result_create.status_code, status.HTTP_201_CREATED)
        self.assertEqual(profile, user.profile)


class AuthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test",
            password="test",
            first_name="test",
            last_name="test"
        )
        self.client.force_authenticate(user=self.user)

    def test_retrieve_user(self):
        result = self.client.get(user_detail_url(self.user.pk))
        self.assertEqual(result.status_code, status.HTTP_200_OK)

    def test_update_user(self):
        result_update = self.client.put(
            user_detail_url(self.user.pk),
            data={
                "email":  "test@test.test",
                "password": "test1test",
                "first_name": "test",
                "last_name": "test"}
        )
        result_partial_update = self.client.patch(
            user_detail_url(self.user.pk),
            data={"password": "test1"}
        )
        self.assertEqual(result_update.status_code, status.HTTP_200_OK)
        self.assertEqual(result_partial_update.status_code, status.HTTP_200_OK)

    def test_delete_user(self):
        result_update = self.client.delete(user_detail_url(self.user.pk))
        self.assertEqual(result_update.status_code, status.HTTP_204_NO_CONTENT)

    def test_update_other_user_denied(self):
        user1 = user_model(
            email="test1@test.test",
            password="test1", first_name="test1",
            last_name="test1"
        )
        result_update = self.client.put(
            user_detail_url(user1.pk),
            data={
                "email": "test@test.test",
                "password": "test1test",
                "first_name": "test",
                "last_name": "test"}
        )
        result_partial_update = self.client.patch(
            user_detail_url(user1.pk),
            data={"password": "test1"}
        )
        self.assertEqual(
            result_update.status_code,
            status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(
            result_partial_update.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_delete_user_denied(self):
        user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        result_update = self.client.delete(user_detail_url(user1.pk))
        self.assertEqual(result_update.status_code, status.HTTP_403_FORBIDDEN)


class IsAdminTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = user_model(
            email="test@test.test",
            password="test",
            first_name="test",
            last_name="test",
            is_staff=True
        )
        self.client.force_authenticate(user=self.user)

    def test_update_other_user(self):
        user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        result_update = self.client.put(
            user_detail_url(user1.pk),
            data={
                "email": "test2@test.test",
                "password": "test2test",
                "first_name": "test2",
                "last_name": "test2"
            }
            )
        result_partial_update = self.client.patch(
            user_detail_url(user1.pk), data={"password": "test2"}
        )
        self.assertEqual(result_update.status_code, status.HTTP_200_OK)
        self.assertEqual(result_partial_update.status_code, status.HTTP_200_OK)

    def test_delete_user(self):
        user1 = user_model(
            email="test1@test.test",
            password="test1",
            first_name="test1",
            last_name="test1"
        )
        result_update = self.client.delete(user_detail_url(user1.pk))
        self.assertEqual(result_update.status_code, status.HTTP_204_NO_CONTENT)

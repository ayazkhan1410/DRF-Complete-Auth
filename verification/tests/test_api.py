import re

from django.core import mail
from django.core.cache import cache
from rest_framework.test import APITestCase

from verification.models import CustomUser as User

BASE = "/api/user/"
PASSWORD = "testpassword@123"
NEW_PASSWORD = "newpassword@123"


class AuthApiTestCase(APITestCase):

    def setUp(self):
        cache.clear()  # request limits are counted in the cache
        self.user = User.objects.create_user(
            email="user@example.com", name="Test User", password=PASSWORD
        )

    def post(self, path, data):
        return self.client.post(BASE + path, data, format="json")

    def sign_in(self):
        token = self.post("login/", {"email": self.user.email, "password": PASSWORD}).json()["token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token['access']}")

    def test_register_without_tc(self):
        response = self.post("register/", {
            "name": "New", "email": "new@example.com", "password": PASSWORD, "password2": PASSWORD,
        })
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.get(email="new@example.com").check_password(PASSWORD))

    def test_register_rejects_weak_mismatched_and_repeated(self):
        good = {"name": "New", "email": "new@example.com", "password": PASSWORD, "password2": PASSWORD}
        for change in (
            {"password": "short", "password2": "short"},
            {"password2": NEW_PASSWORD},
            {"email": self.user.email},
        ):
            with self.subTest(change=change):
                self.assertEqual(self.post("register/", {**good, **change}).status_code, 400)

    def test_login(self):
        good = self.post("login/", {"email": self.user.email, "password": PASSWORD})
        bad = self.post("login/", {"email": self.user.email, "password": "wrong"})
        self.assertEqual((good.status_code, bad.status_code), (200, 401))
        self.assertNotIn("password", good.content.decode())

    def test_profile_needs_login_and_hides_password_hash(self):
        self.assertEqual(self.client.get(BASE + "profile/").status_code, 401)
        self.sign_in()
        response = self.client.get(BASE + "profile/")
        self.assertEqual(response.json()["profile"], {
            "id": self.user.id, "name": "Test User", "email": "user@example.com",
        })
        self.assertNotIn(self.user.password, response.content.decode())

    def test_change_password_needs_the_old_one(self):
        self.sign_in()
        data = {"old_password": "wrong", "password": NEW_PASSWORD, "password2": NEW_PASSWORD}
        self.assertEqual(self.post("change-password/", data).status_code, 400)
        data["old_password"] = PASSWORD
        self.assertEqual(self.post("change-password/", data).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))

    def test_reset_link_works_once(self):
        self.assertEqual(self.post("rest-password/", {"email": self.user.email}).status_code, 200)
        path = re.search(r"password-rest/[\w-]+/[\w-]+/", mail.outbox[0].body).group()
        data = {"password": NEW_PASSWORD, "password2": NEW_PASSWORD}
        self.assertEqual(self.post(path, data).status_code, 201)
        self.assertEqual(self.post(path, data).status_code, 400)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))

    def test_reset_does_not_reveal_which_emails_exist(self):
        known = self.post("rest-password/", {"email": self.user.email})
        unknown = self.post("rest-password/", {"email": "nobody@example.com"})
        self.assertEqual((known.status_code, known.content), (unknown.status_code, unknown.content))
        self.assertEqual(len(mail.outbox), 1)

    def test_bad_reset_link(self):
        data = {"password": NEW_PASSWORD, "password2": NEW_PASSWORD}
        for path in ("password-rest/abc/token/", "password-rest/OTk5/token/", "password-rest/___/token/"):
            with self.subTest(path=path):
                self.assertEqual(self.post(path, data).status_code, 400)

    def test_repeated_logins_are_limited(self):
        codes = [
            self.post("login/", {"email": self.user.email, "password": "wrong"}).status_code
            for _ in range(11)
        ]
        self.assertEqual(codes, [401] * 10 + [429])

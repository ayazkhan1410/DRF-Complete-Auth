from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework.test import APITestCase

from verification.models import CustomUser as User
from verification.serializers import *

class RegistrationFormSerializerTestCase(APITestCase):
    
    def test_registration(self):
        data = {
            "name": "testname",
            "email": "testmail@gmail.com",
            "password": "testpassword@123",
            "password2": "testpassword@123",
            "tc": True
        }
        serializer = RegistrationFormSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.errors, {})

class LoginFormSerializerTestCase(APITestCase):
    
    def test_login(self):
        data = {
            "email": "testmail@gmail.com",
            "password": "testpassword@123"
        }
        serializer = LoginFormSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.errors, {})

class ProfileSerializerTestCase(APITestCase):
    
    def test_profile_never_includes_password(self):
        user = User.objects.create_user(
            email="testmail@gmail.com", name="testname", password="testpassword@123"
        )
        self.assertEqual(
            ProfileSerializer(user).data,
            {"id": user.id, "name": "testname", "email": "testmail@gmail.com"},
        )

class ChangePasswordSerializerTestCase(APITestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            email="testmail@gmail.com",
            name="testname",
            password="oldpassword@123",
            tc=True
        )

    def test_change_password(self):
        data = {
            "old_password": "oldpassword@123",
            "password": "newpassword@123",
            "password2": "newpassword@123"
        }
        serializer = ChangePasswordSerializer(data=data, context={'user': self.user})
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.errors, {})

class RestPasswordSerializerTestCase(APITestCase):
    
    def setUp(self):
        # Creating a test user
        self.user = User.objects.create_user(
            email="testmail@gmail.com",
            name="testname",
            password="testpassword@123",
            tc=True
        )

    def test_reset_password(self):
        data = {
            "email": "testmail@gmail.com"
        }
        serializer = RestPasswordSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)  
        self.assertEqual(serializer.errors, {})

class PasswordRestSerializerTestCase(APITestCase):
    
    def setUp(self):
        # Creating a test user
        self.user = User.objects.create_user(
            email="testmail@gmail.com",
            name="testname",
            password="testpassword@123",
            tc=True
        )
    
    def test_password_reset(self):
        data = {
            "password": "newpassword@123",
            "password2": "newpassword@123"
        }
        context = {
            "uid": urlsafe_base64_encode(force_bytes(self.user.id)),
            "token": PasswordResetTokenGenerator().make_token(self.user),
        }
        serializer = PasswordRestSerializer(data=data, context=context)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.errors, {})

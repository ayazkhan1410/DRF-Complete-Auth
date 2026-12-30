from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers

from .helpers import Helper
from .models import CustomUser as User

SPECIAL_CHARS = set("!@#$%^&*()-_+={}[]|\\:;\"'<>,.?/`~")


def validate_password_pair(password, password2):
    """Check that both passwords match and meet the password rules."""
    if password != password2:
        raise serializers.ValidationError("Password doesn't match")
    if password.isdigit():
        raise serializers.ValidationError("Password must contain at least one letter.")
    if len(password) < 8:
        raise serializers.ValidationError("Password must be at least 8 characters long.")
    if not SPECIAL_CHARS.intersection(password):
        raise serializers.ValidationError("Password must contain at least one special character.")


class PasswordPairSerializer(serializers.Serializer):
    """A new password typed twice."""
    password = serializers.CharField(style={'input_type': 'password'}, write_only=True)
    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    def validate(self, data):
        validate_password_pair(data['password'], data['password2'])
        return data


class RegistrationFormSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    class Meta:
        model = User
        fields = ['name', 'email', 'password', 'password2', 'tc']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate(self, data):
        validate_password_pair(data['password'], data.pop('password2'))
        return data

    # The custom user model needs its own manager to hash the password
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginFormSerializer(serializers.Serializer):
    # A plain field, so the model's unique check does not reject existing emails
    email = serializers.EmailField(max_length=255)
    password = serializers.CharField(style={'input_type': 'password'}, write_only=True)


class ProfileSerializer(serializers.ModelSerializer):
    # Never add the password here: it would expose the stored hash
    class Meta:
        model = User
        fields = ["id", "name", "email"]


class ChangePasswordSerializer(PasswordPairSerializer):
    old_password = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    def validate_old_password(self, value):
        if not self.context['user'].check_password(value):
            raise serializers.ValidationError("Old password is not correct.")
        return value

    def save(self):
        user = self.context['user']
        user.set_password(self.validated_data['password'])
        user.save()
        return user


class RestPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=255)

    def save(self):
        """Email a reset link. Unknown emails are ignored, so callers cannot test which ones exist."""
        user = User.objects.filter(email=self.validated_data['email'], is_active=True).first()
        if user is None:
            return
        uid = urlsafe_base64_encode(force_bytes(user.id))
        token = PasswordResetTokenGenerator().make_token(user)
        Helper.send_custom_email({
            "subject": "Reset Password",
            "body": f"Reset your password here: {settings.PASSWORD_RESET_URL}/{uid}/{token}/",
            "to_email": user.email,
        })


class PasswordRestSerializer(PasswordPairSerializer):

    def validate(self, data):
        data = super().validate(data)
        try:
            user = User.objects.get(id=int(urlsafe_base64_decode(self.context['uid']).decode()))
        except (KeyError, TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError("Token is expired or invalid")
        if not PasswordResetTokenGenerator().check_token(user, self.context.get('token')):
            raise serializers.ValidationError("Token is expired or invalid")
        self.user = user
        return data

    def save(self):
        self.user.set_password(self.validated_data['password'])
        self.user.save()
        return self.user

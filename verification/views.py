from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .renderers import UserRenderers
from .serializers import (
    ChangePasswordSerializer,
    LoginFormSerializer,
    PasswordRestSerializer,
    ProfileSerializer,
    RegistrationFormSerializer,
    RestPasswordSerializer,
)


# Generate Token Manually
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class RegistrationFormView(APIView):
    # Custom Json Renderer
    renderer_classes = [UserRenderers]
    throttle_scope = 'auth'

    def post(self, request, format=None):
        serializer = RegistrationFormSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "token": get_tokens_for_user(user),
            "Message": "Registration Successful",
        }, status=status.HTTP_201_CREATED)


class LoginFormView(APIView):
    renderer_classes = [UserRenderers]
    throttle_scope = 'auth'

    def post(self, request, format=None):
        serializer = LoginFormSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(**serializer.validated_data)
        if user is None:
            return Response({
                "errors": {'non_field_errors': ['Email or Password is not valid']}
            }, status=status.HTTP_401_UNAUTHORIZED)
        return Response({
            "token": get_tokens_for_user(user),
            "Message": "Login Successful",
        }, status=status.HTTP_200_OK)


class ProfileView(APIView):
    renderer_classes = [UserRenderers]
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        return Response({
            "profile": ProfileSerializer(request.user).data
        }, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    renderer_classes = [UserRenderers]
    permission_classes = [IsAuthenticated]
    throttle_scope = 'auth'

    def post(self, request, format=None):
        serializer = ChangePasswordSerializer(data=request.data, context={"user": request.user})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"Message": "Password Changed Successful"}, status=status.HTTP_200_OK)


class RestPasswordView(APIView):
    renderer_classes = [UserRenderers]
    throttle_scope = 'auth'

    def post(self, request, format=None):
        serializer = RestPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"Msg": "If the email is registered, a reset link has been sent"})


class PasswordRestView(APIView):
    renderer_classes = [UserRenderers]
    throttle_scope = 'auth'

    def post(self, request, uid, token, format=None):
        serializer = PasswordRestSerializer(data=request.data, context={"uid": uid, "token": token})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"Message": "password Changed"}, status=status.HTTP_201_CREATED)

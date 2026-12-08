
import random

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import RegisterSerializer
from .models import OTPVerification,StudentProfile
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import AccessToken


def generate_otp(user):
    OTPVerification.objects.filter(
        user=user,
        is_verified=False
    ).delete()

    otp = str(random.randint(100000, 999999))

    OTPVerification.objects.create(
        user=user,
        otp=otp
    )

    return otp


class RegisterView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            otp = generate_otp(user)

            print("Student OTP:", otp)

            return Response(
                {"message": "Registration successful. Check terminal for OTP."},
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class VerifyOTPView(APIView):

    def post(self, request):
        phone_number = request.data.get('phone_number')
        otp = request.data.get('otp')

        try:
            profile = StudentProfile.objects.get(
                phone_number=phone_number
            )

            otp_record = OTPVerification.objects.filter(
                user=profile.user,
                otp=otp,
                is_verified=False
            ).latest('created_at')

        except (StudentProfile.DoesNotExist, OTPVerification.DoesNotExist):
            return Response(
                {"message": "Invalid phone number or OTP"},
                status=status.HTTP_400_BAD_REQUEST
            )

        otp_record.is_verified = True
        otp_record.save()

        profile.is_verified = True
        profile.save()

        profile.user.is_active = True
        profile.user.save()

        return Response(
            {"message": "OTP verified successfully. Account activated."},
            status=status.HTTP_200_OK
        )


class LoginView(APIView):

    def post(self, request):
        login_value = request.data.get('login')
        password = request.data.get('password')

        try:
            if '@' in login_value:
                user = User.objects.get(email=login_value)
            else:
                profile = StudentProfile.objects.get(
                    phone_number=login_value
                )
                user = profile.user

        except (User.DoesNotExist, StudentProfile.DoesNotExist):
            return Response(
                {"message": "Invalid email or phone number"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not user.check_password(password):
            return Response(
                {"message": "Incorrect password"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not user.is_active:
            return Response(
                {"message": "Please verify your mobile number first"},
                status=status.HTTP_403_FORBIDDEN
            )

        token = AccessToken.for_user(user)

        return Response({
            "message": "Login successful",
            "token": str(token)
        }, status=status.HTTP_200_OK)


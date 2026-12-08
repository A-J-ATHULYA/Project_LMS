
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import StudentProfile


class RegisterSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(max_length=15)
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number', 'password', 'confirm_password']

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match")
        return data

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        phone_number = validated_data.pop('phone_number')
        password = validated_data.pop('password')

        user = User.objects.create_user(
            password=password,
            is_active=False,
            **validated_data
        )

        StudentProfile.objects.create(
            user=user,
            phone_number=phone_number
        )

        return user


class StudentProfileSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = StudentProfile
        fields = [
            'email',
            'phone_number',
            'is_verified',
            'student_class'
        ]
        read_only_fields = ['email', 'phone_number', 'is_verified']
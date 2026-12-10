
from rest_framework import serializers
from .models import User


class RegisterSerializer(serializers.Serializer):
    admission_number = serializers.CharField(max_length=30)
    name = serializers.CharField(max_length=150,write_only=True)
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    def validate_admission_number(self, value):
        value = value.strip()

        if User.objects.filter(admission_number__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this admission number already exists."
            )

        return value

    def validate_username(self, value):
        value = value.strip()

        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "This username is already taken."
            )

        return value

    def create(self, validated_data):
        name = validated_data.pop("name")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            first_name=name,
            password=password,
            role=User.Role.REPORTER,
            **validated_data
        )

        return user

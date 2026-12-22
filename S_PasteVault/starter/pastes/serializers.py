from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Paste, Comment

class RegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3, max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_username(self, username):
        if get_user_model().objects.filter(username=username).exists():
            raise serializers.ValidationError('Username already exists.')
        return username

    def create(self, validated_data):
        return get_user_model().objects.create_user(**validated_data)

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

class PasteWriteSerializer(serializers.ModelSerializer):
    OWNERSHIP_FIELDS = {"id", "author", "author_id", "created_at"}
    class Meta:
        model = Paste
        fields = ['title', 'content', 'visibility', 'expires_at']

    def validate_content(self, value):
        if not (1 <= len(value) <= 20000):
            raise serializers.ValidationError('Content must contain 1–20,000 characters.')
        return value

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError('Title is required.')
        return value
    def validate(self, attrs):
        sent = self.OWNERSHIP_FIELDS & set(self.initial_data.keys())
        if sent:
            raise serializers.ValidationError({field:"Changing this field is not allowed" for field in sent})
        return attrs
class PasteResponseSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(read_only=True)
    class Meta:
        model = Paste
        fields = ['id', 'author_id', 'title', 'content', 'visibility', 'expires_at', 'created_at', 'updated_at']
        read_only_fields = fields

class CommentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['body']
    def validate_body(self, value):
        if not (1 <= len(value) <= 1000):
            raise serializers.ValidationError('Comment must contain 1–1,000 characters.')
        return value

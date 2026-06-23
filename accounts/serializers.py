from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, Notification


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ['id','username','email','first_name','last_name','role','date_joined']
        read_only_fields = ['id','date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model  = User
        fields = ['username','email','first_name','last_name','password','password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Les mots de passe ne correspondent pas.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Notification
        fields = ['id','message','notif_type','is_read','created_at']

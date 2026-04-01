from rest_framework import serializers
from .models import User, BrokerCredential


# ================= REGISTER =================
class RegisterSerializer(serializers.ModelSerializer):
    client_id = serializers.CharField()
    api_key = serializers.CharField()
    api_secret = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'phone',
            'password',
            'terms_accepted',
            'client_id',
            'api_key',
            'api_secret'
        ]

    def validate(self, data):
        if not data.get('terms_accepted'):
            raise serializers.ValidationError("Accept terms and conditions")
        return data

    def create(self, validated_data):

        # 🔹 Extract broker data
        client_id = validated_data.pop('client_id')
        api_key = validated_data.pop('api_key')
        api_secret = validated_data.pop('api_secret')

        # 🔹 Create user (proper way)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            phone=validated_data['phone'],
            password=validated_data['password'],
        )

        user.terms_accepted = validated_data['terms_accepted']
        user.save()

        # 🔹 Save broker credentials (DO NOT HASH api_secret)
        BrokerCredential.objects.create(
            user=user,
            client_id=client_id,
            api_key=api_key,
            api_secret=api_secret
        )

        return user


# ================= LOGIN =================
class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()
    password = serializers.CharField()


class DhanTokenSerializer(serializers.Serializer):
    access_token = serializers.CharField()



class UserDashboardSerializer(serializers.ModelSerializer):
    client_id = serializers.SerializerMethodField()
    api_key = serializers.SerializerMethodField()
    api_secret = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'client_id', 'api_key', 'api_secret']

    def get_client_id(self, obj):
        try:
            return obj.brokercredential.client_id
        except:
            return None

    def get_api_key(self, obj):
        try:
            return obj.brokercredential.api_key   # ✅ REAL VALUE
        except:
            return None

    def get_api_secret(self, obj):
        try:
            return obj.brokercredential.api_secret   # ✅ REAL VALUE
        except:
            return None
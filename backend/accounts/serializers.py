from rest_framework import serializers
from .models import BrokerSession, User, BrokerCredential


# ================= REGISTER =================

class RegisterSerializer(serializers.ModelSerializer):
    client_id = serializers.CharField(required=False, allow_blank=True)
    api_key = serializers.CharField(required=False, allow_blank=True)
    api_secret = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'phone',
            'password',
            'terms_accepted',
            'role',
            'client_id',
            'api_key',
            'api_secret'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'role': {'required': False}
        }

    def validate(self, data):
        if not data.get('terms_accepted'):
            raise serializers.ValidationError("Accept terms and conditions")

        role = data.get('role', 'USER')

        # Broker creds mandatory only for USER
        if role == "USER":
            required_fields = ['client_id', 'api_key', 'api_secret']

            for field in required_fields:
                if not data.get(field):
                    raise serializers.ValidationError(
                        {field: f"{field} is required for USER accounts"}
                    )

        return data

    def create(self, validated_data):
        role = validated_data.pop('role', 'USER')

        client_id = validated_data.pop('client_id', None)
        api_key = validated_data.pop('api_key', None)
        api_secret = validated_data.pop('api_secret', None)

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            phone=validated_data['phone'],
            password=validated_data['password'],
            role=role
        )

        user.terms_accepted = validated_data['terms_accepted']
        user.save()

        if role == "USER":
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
        

class CreateAdminSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "phone",
            "password"
        ]

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            phone=validated_data["phone"],
            password=validated_data["password"],
            role="ADMIN",
            is_active=True,
            is_email_verified=True
        )

class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "phone",
            "role",
            "is_active",
            "is_email_verified",
            "date_joined"
        ]

class SuperAdminUserDetailSerializer(serializers.ModelSerializer):
    broker_credentials = serializers.SerializerMethodField()
    subscription = serializers.SerializerMethodField()
    broker_session = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "phone",
            "role",
            "is_active",
            "is_email_verified",
            "date_joined",
            "broker_credentials",
            "subscription",
            "broker_session",
        ]

    def get_broker_credentials(self, obj):
        try:
            broker = obj.brokercredential
            return {
                "client_id": broker.client_id,
                "api_key": broker.api_key,
                "api_secret": broker.api_secret
            }
        except:
            return None

    def get_subscription(self, obj):
        try:
            sub = obj.subscription
            return {
                "plan": sub.plan,
                "active": sub.active,
                "expiry_date": sub.expiry_date
            }
        except:
            return None

    def get_broker_session(self, obj):
        session = BrokerSession.objects.filter(
            user=obj
        ).order_by("-id").first()

        if not session:
            return None

        return {
            "client_id": session.client_id,
            "access_token_present": bool(session.access_token),
            "expires_at": session.expires_at,
            "dhan_client_id": session.dhan_client_id,
            "dhan_client_name": session.dhan_client_name,
            "dhan_client_ucc": session.dhan_client_ucc,
            "power_of_attorney": session.power_of_attorney
        }
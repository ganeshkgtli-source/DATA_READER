from rest_framework import serializers
from .models import (
    BrokerSession,
    User,
    BrokerCredential,
    Strategy,
    StrategyCondition
)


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
    

class StrategyConditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StrategyCondition
        fields = [
            "id",
            "condition_type",
            "field_name",
            "operator",
            "value",
            "range_start",
            "range_end",
            "order"
        ]

    def validate(self, data):
        operator = data.get("operator")

        if operator == "RANGE":
            if data.get("range_start") is None or data.get("range_end") is None:
                raise serializers.ValidationError(
                    "RANGE operator requires range_start and range_end"
                )

            if data["range_start"] >= data["range_end"]:
                raise serializers.ValidationError(
                    "range_start must be less than range_end"
                )

            data["value"] = None

        else:
            if data.get("value") is None:
                raise serializers.ValidationError(
                    "Value required for non-range operators"
                )

            data["range_start"] = None
            data["range_end"] = None

        return data
class StrategySerializer(serializers.ModelSerializer):
    conditions = StrategyConditionSerializer(many=True)

    class Meta:
        model = Strategy
        fields = [
            "id",
            "name",
            "symbol",
            "entry_time",
            "exit_time",
            "is_active",
            "conditions"
        ]

    def validate(self, attrs):
        entry_time = attrs.get("entry_time")
        exit_time = attrs.get("exit_time")

        if entry_time and exit_time:
            if entry_time >= exit_time:
                raise serializers.ValidationError({
                    "exit_time": "Exit time must be after entry time"
                })

        return attrs

    def validate_conditions(self, conditions):
        entry_fields = []
        exit_fields = []

        for condition in conditions:
            field_name = condition["field_name"]
            condition_type = condition["condition_type"]
            operator = condition.get("operator")

            values_to_check = []

            # -----------------------------------
            # Collect Values
            # -----------------------------------
            if condition.get("value") not in [None, ""]:
                values_to_check.append(condition["value"])

            if condition.get("range_start") not in [None, ""]:
                values_to_check.append(condition["range_start"])

            if condition.get("range_end") not in [None, ""]:
                values_to_check.append(condition["range_end"])

            # -----------------------------------
            # Integer Only for LOT_SIZE / VOLUME
            # -----------------------------------
            if field_name in ["LOT_SIZE", "VOLUME"]:
                for val in values_to_check:
                    if float(val) != int(float(val)):
                        raise serializers.ValidationError(
                            f"{field_name} must be integer only"
                        )

            # -----------------------------------
            # RANGE Validation
            # -----------------------------------
            if operator == "RANGE":
                range_start = condition.get("range_start")
                range_end = condition.get("range_end")

                if range_start in [None, ""] or range_end in [None, ""]:
                    raise serializers.ValidationError(
                        f"RANGE requires both start and end for {field_name}"
                    )

                if float(range_start) > float(range_end):
                    raise serializers.ValidationError(
                        f"Range start cannot exceed range end for {field_name}"
                    )

            # -----------------------------------
            # ENTRY Validations
            # -----------------------------------
            if condition_type == "ENTRY":

                if field_name in ["TARGET", "STOPLOSS"]:
                    raise serializers.ValidationError(
                        f"{field_name} allowed only in EXIT"
                    )

                if field_name in entry_fields:
                    raise serializers.ValidationError(
                        f"Duplicate ENTRY field: {field_name}"
                    )

                entry_fields.append(field_name)

            # -----------------------------------
            # EXIT Validations
            # -----------------------------------
            elif condition_type == "EXIT":

                if field_name in exit_fields:
                    raise serializers.ValidationError(
                        f"Duplicate EXIT field: {field_name}"
                    )

                exit_fields.append(field_name)

        return conditions

    def create(self, validated_data):
        conditions_data = validated_data.pop("conditions")

        strategy = Strategy.objects.create(**validated_data)

        for condition in conditions_data:
            StrategyCondition.objects.create(
                strategy=strategy,
                **condition
            )

        return strategy

    def update(self, instance, validated_data):
        conditions_data = validated_data.pop(
            "conditions",
            None
        )

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if conditions_data is not None:
            instance.conditions.all().delete()

            for condition in conditions_data:
                StrategyCondition.objects.create(
                    strategy=instance,
                    **condition
                )

        return instance     
    
class StrategyListSerializer(serializers.ModelSerializer):
    conditions = StrategyConditionSerializer(many=True, read_only=True)
    admin_name = serializers.CharField(
        source="admin.username",
        read_only=True
    )

    class Meta:
        model = Strategy
        fields = [
            "id",
            "name",
            "symbol",
            "admin_name",
            "entry_time",
            "exit_time",
            "is_active",
            "created_at",
            "conditions"
        ]
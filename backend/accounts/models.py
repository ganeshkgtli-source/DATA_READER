from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import timedelta
import hashlib
import uuid
# ------------------------
# 1. Custom User
# ------------------------
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, unique=True)
    terms_accepted = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    resend_count = models.IntegerField(default=0)
    resend_blocked_until = models.DateTimeField(null=True, blank=True)

    ROLE_CHOICES = (
        ("USER", "User"),
        ("ADMIN", "Admin"),
        ("SUPER_ADMIN", "Super Admin"),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="USER"
    )

    def __str__(self):
        return self.username


# ------------------------
# 2. Broker Credentials (Dhan)
# ------------------------
class BrokerCredential(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    client_id = models.CharField(max_length=50, unique=True)
    api_key = models.CharField(max_length=255)
    api_secret = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True) 
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.user.username} - Dhan"


# ------------------------
# 3. Broker Session (Token)
# ------------------------
class BrokerSession(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    client_id = models.CharField(max_length=100)
    access_token = models.TextField(null=True, blank=True)     
    # refresh_token = models.TextField(null=True, blank=True)    
    session_id = models.CharField(max_length=255, null=True, blank=True)  # 👈 ADD
    dhan_client_id = models.CharField(max_length=50, null=True, blank=True)
    dhan_client_name = models.CharField(max_length=255, null=True, blank=True)
    dhan_client_ucc = models.CharField(max_length=50, null=True, blank=True)
    power_of_attorney = models.BooleanField(default=False)
    login_state = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        null=True,
        blank=True
    )

    expires_at = models.DateTimeField()

    class Meta:
        constraints = [
        models.UniqueConstraint(
            fields=['user', 'client_id'],
            name='unique_user_client'
        )
    ]

    def __str__(self):
        return f"{self.user.username} session"


# ------------------------
# 4. Subscription
# ------------------------
class Subscription(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    plan = models.CharField(max_length=50)
    active = models.BooleanField(default=False)
    expiry_date = models.DateTimeField()

    def __str__(self):
        return f"{self.user.username} subscription"
    



class OTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True, blank=True)
    email = models.EmailField(null=True, blank=True) 
    code_hash = models.CharField(max_length=128)  # 🔐 hashed OTP
    purpose = models.CharField(max_length=20, default="password_reset")

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    is_used = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)  # 🚫 brute-force protection

    def is_valid(self):
        return not self.is_used and timezone.now() < self.expires_at

    def verify(self, raw_otp):
        hashed = hashlib.sha256(raw_otp.encode()).hexdigest()
        return self.code_hash == hashed


class Strategy(models.Model):
    admin = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="strategies"
    )

    name = models.CharField(max_length=100)

    symbol = models.CharField(max_length=50)

    entry_time = models.TimeField()
    exit_time = models.TimeField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("admin", "name")

    def __str__(self):
        return f"{self.admin.username} - {self.name}"
 
class StrategyCondition(models.Model):

    CONDITION_TYPE_CHOICES = (
        ("ENTRY", "Entry"),
        ("EXIT", "Exit"),
    )

    FIELD_CHOICES = (
        ("OPEN", "Open"),
        ("HIGH", "High"),
        ("LOW", "Low"),
        ("CLOSE", "Close"),
        ("VOLUME", "Volume"),
        ("CANDLE_COUNT", "Candle Count"),
        ("LOT_SIZE", "Lot Size"),
        ("TARGET", "Target"),
        ("STOPLOSS", "Stoploss"),
    )

    OPERATOR_CHOICES = (
        ("<", "Less Than"),
        (">", "Greater Than"),
        ("=", "Equals To"),
        ("RANGE", "Range"),
    )

    strategy = models.ForeignKey(
        Strategy,
        on_delete=models.CASCADE,
        related_name="conditions"
    )

    condition_type = models.CharField(
        max_length=10,
        choices=CONDITION_TYPE_CHOICES
    )

    field_name = models.CharField(
        max_length=20,
        choices=FIELD_CHOICES
    )

    operator = models.CharField(
        max_length=10,
        choices=OPERATOR_CHOICES
    )

    value = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True
    )

    range_start = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True
    )

    range_end = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True
    )

    order = models.PositiveIntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        if self.operator == "RANGE":
            return (
                f"{self.field_name} BETWEEN "
                f"{self.range_start}-{self.range_end}"
            )

        return (
            f"{self.field_name} "
            f"{self.operator} "
            f"{self.value}"
        )
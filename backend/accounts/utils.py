from django.utils import timezone
from datetime import timedelta
import random
import hashlib
from django.utils import timezone
from datetime import timedelta
from .models import OTP
from rest_framework_simplejwt.tokens import RefreshToken
from .models import BrokerCredential,  BrokerSession,User
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken


def is_api_key_valid(broker_credential):
    """
    Check if API key is valid within 12 months from creation.
    Returns True / False
    """

    if not broker_credential.created_at:
        return False  # safety check

    expiry_date = broker_credential.created_at + timedelta(days=365)

    return timezone.now() < expiry_date

import secrets

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }
def get_valid_broker_session(user, client_id):
    now = timezone.now()

    # 🔥 DELETE expired sessions
    BrokerSession.objects.filter(
        user=user,
        client_id=client_id,
        expires_at__lte=now
    ).delete()

    return BrokerSession.objects.filter(
        user=user,
        client_id=client_id,
        access_token__isnull=False,
        expires_at__gt=now
    ).first()


def generate_otp(user=None, email=None, purpose="email_verify"):
    otp = str(random.randint(100000, 999999))
    print("🔢 GENERATED OTP:", otp)
    print("📧 STORED EMAIL:", email)
    otp_hash = hashlib.sha256(otp.encode()).hexdigest()

    OTP.objects.create(
        user=user if user else None,
        email=email,
        code_hash=otp_hash,
        purpose=purpose,
        expires_at=timezone.now() + timedelta(minutes=5)
    )

    return otp



def blacklist_user_tokens(user):
    tokens = OutstandingToken.objects.filter(user=user)

    for token in tokens:
        BlacklistedToken.objects.get_or_create(token=token)

 
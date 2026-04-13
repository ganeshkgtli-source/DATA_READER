from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserDashboardSerializer,
    CreateAdminSerializer,
    UserListSerializer,
    SuperAdminUserDetailSerializer,
)
from .models import BrokerCredential,  BrokerSession,User
import requests
from django.utils import timezone
from datetime import datetime, time
now = timezone.now()
from .permissions import IsAdmin, IsSuperAdmin, IsTradingUser
import hashlib
import uuid
from django.shortcuts import redirect
from datetime import datetime, timedelta
from django.db import transaction
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
 
from .tasks import send_reset_email_task
from django_ratelimit.decorators import ratelimit
import random
from datetime import timedelta
from django.core.mail import send_mail
from django.db.models import Q
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model
from .models import OTP
User = get_user_model()
from rest_framework_simplejwt.tokens import RefreshToken

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from .models import OTP
from .tasks import send_otp_email
from .utils import generate_otp,get_valid_broker_session,get_tokens_for_user,blacklist_user_tokens
 

# 🔐 Helper: Generate JWT tokens



@ratelimit(key='ip', rate='5/m', block=True)
@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    try:
        email = request.data.get("email")

        # 🔥 CHECK IF USER ALREADY EXISTS
        existing_user = User.objects.filter(email=email).first()

        if existing_user:
            if existing_user.is_email_verified:
                return Response({
                    "status": "error",
                    "message": "User already exists. Please login."
                }, status=400)

            # 🔥 USER EXISTS BUT NOT VERIFIED → RESEND OTP
            OTP.objects.filter(user=existing_user, purpose="email_verify").delete()

            otp = generate_otp(
                user=existing_user,
                email=existing_user.email,
                purpose="email_verify"
            )

            send_otp_email.delay(existing_user.email, otp, "Email Verification")

            return Response({
                "status": "pending",
                "message": "Email not verified. OTP sent again.",
                "email": existing_user.email
            })
        data = request.data.copy()
        data["role"] = "USER"
        # 🔥 CREATE NEW USER
        serializer = RegisterSerializer(data=data)

        if not serializer.is_valid():
            return Response({
                "status": "error",
                "errors": serializer.errors
            }, status=400)

        user = serializer.save()
        user.is_active = False
        user.is_email_verified = False
        user.save()

        # 🔥 GENERATE OTP
        otp = generate_otp(user=user, email=user.email, purpose="email_verify")
        send_otp_email.delay(user.email, otp, "Email Verification")

        return Response({
            "status": "success",
            "message": "User registered. OTP sent to email.",
            "email": user.email
        }, status=201)

    except Exception as e:
        return Response({
            "status": "error",
            "message": str(e)
        }, status=500)

@api_view(['POST'])
def verify_email_otp(request):
    try:
        email = request.data.get("email")
        otp = request.data.get("otp")
        print("📩 VERIFY EMAIL:", email)
        print("🔑 ENTERED OTP:", otp)

        if not email or not otp:
            return Response({
                "status": "error",
                "message": "Email and OTP are required"
            }, status=400)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({
                "status": "error",
                "message": "User not found"
            }, status=404)

        otp_obj = OTP.objects.filter(
                user=user,
            email=email,
            purpose="email_verify",
            is_used=False
        ).last()
        print("🧾 DB OTP OBJECT:", otp_obj)
        if not otp_obj:
            return Response({
                "status": "error",
                "message": "No OTP found"
            }, status=400)

        if not otp_obj.is_valid():
            return Response({
                "status": "error",
                "message": "OTP expired"
            }, status=400)

        # 🔐 brute force protection
        if otp_obj.attempts >= 5:
            return Response({
                "status": "error",
                "message": "Too many attempts. Request new OTP."
            }, status=403)

        if not otp_obj.verify(otp):
            otp_obj.attempts += 1
            otp_obj.save()

            return Response({
                "status": "error",
                "message": "Invalid OTP"
            }, status=400)

        # ✅ SUCCESS
        otp_obj.is_used = True
        otp_obj.save()

        user.is_active = True
        user.is_email_verified = True
        user.save()

        # 🔥 cleanup OTPs
        OTP.objects.filter(email=email, purpose="email_verify").delete()

        # 🔥 Generate tokens AFTER verification
        tokens = get_tokens_for_user(user)

        return Response({
            "status": "success",
            "message": "Email verified successfully",
            "data": {
                "username": user.username,
                "email": user.email,
                "phone": user.phone
            },
            "tokens": tokens
        })

    except Exception as e:
        return Response({
            "status": "error",
            "message": "Something went wrong",
            "details": str(e)
        }, status=500)




@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):

    serializer = LoginSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    identifier = serializer.validated_data["identifier"]
    password = serializer.validated_data["password"]

    user = User.objects.filter(
    Q(username=identifier) |
    Q(email=identifier) |
    Q(phone=identifier)
).first()

    if not user or not user.check_password(password):
        return Response({"error": "Invalid credentials"}, status=400)
    
    if not user.is_email_verified:
        OTP.objects.filter(user=user, purpose="email_verify").delete()

        otp = generate_otp(user=user, email=user.email, purpose="email_verify")
        send_otp_email.delay(user.email, otp, "Email Verification")

        return Response({
        "error": "Email not verified. OTP sent again.",
        "email_verification_required": True,
        "email": user.email
    }, status=403)

    tokens = get_tokens_for_user(user)
    if user.role in ["ADMIN", "SUPER_ADMIN"]:
        return Response({
            "message": "Login success",
            "tokens": tokens,
            "role": user.role,
            "redirect_to": (
                "/super-admin/dashboard"
                if user.role == "SUPER_ADMIN"
                else "/admin/dashboard"
            ),
            "dhan_login_url": None
        })


    try:
        broker = BrokerCredential.objects.get(user=user)
    except BrokerCredential.DoesNotExist:
        return Response({"error": "Broker not linked"}, status=400)

    # ✅ CHECK VALID TOKEN
    session = get_valid_broker_session(user, broker.client_id)

    if session:
        print("✅ USING EXISTING TOKEN")

        return Response({
    "message": "Login success",
    "tokens": tokens,
    "role": user.role,
    "redirect_to": "/home",
    "dhan_login_url": None
})

    print("❌ NO VALID TOKEN → GENERATING DHAN LOGIN")

    # 🔥 DELETE OLD PENDING SESSION
    BrokerSession.objects.filter(
        user=user,
        client_id=broker.client_id,
        access_token__isnull=True
    ).delete()

    # 🔁 Generate consent
    url = f"https://auth.dhan.co/app/generate-consent?client_id={broker.client_id}"

    headers = {
        "app_id": broker.api_key,
        "app_secret": broker.api_secret
    }

    r = requests.post(url, headers=headers)
    data = r.json()

    if data.get("status") != "success":
        return Response({"error": "Consent failed"}, status=400)

    consent_id = data["consentAppId"]

    
     

    session, created = BrokerSession.objects.update_or_create(
    user=user,
    client_id=broker.client_id,
    defaults={
        "access_token": None,
        "expires_at": timezone.now()
    }
)


    print("✅ NEW PENDING SESSION CREATED")

    login_url = f"https://auth.dhan.co/login/consentApp-login?consentAppId={consent_id}"
   
    return Response({
    "message": "Login success",
    "tokens": tokens,
    "role": user.role,
    "redirect_to": "/home",
    "dhan_login_url": login_url
})


 
@api_view(['POST'])
def logout_view(request):
    try:
        refresh_token = request.data.get("refresh")
        token = RefreshToken(refresh_token)
        token.blacklist()

        return Response({"message": "Logged out successfully"})
    except Exception as e:
        return Response({"error": "Invalid token"}, status=400)
    
# @api_view(['GET'])
# @permission_classes([AllowAny])
# def dhan_callback(request):

#     print("CALLBACK PARAMS:", request.GET)

#     token_id = request.GET.get("tokenId")

#     if not token_id:
#         return redirect("http://localhost:5173/login")

#     # ✅ GET LATEST PENDING SESSION
#     state = request.GET.get("state")

#     if not state:
#         return redirect("http://localhost:5173/login")

#     session = BrokerSession.objects.filter(
#     login_state=state,
#     access_token__isnull=True
# ).first()

#     if not session:
#         print("❌ No pending session")
#         return redirect("http://localhost:5173/login")

#     user = session.user
#     broker = BrokerCredential.objects.get(user=user)

#     print("🔐 TOKEN ID:", token_id)

#     # 🔁 CALL DHAN API
#     url = f"https://auth.dhan.co/app/consumeApp-consent?tokenId={token_id}"

#     headers = {
#         "app_id": broker.api_key,
#         "app_secret": broker.api_secret
#     }

#     r = requests.post(url, headers=headers)

#     print("STATUS:", r.status_code)
#     print("RAW RESPONSE:", r.text)

#     if r.status_code != 200:
#         print("❌ DHAN AUTH FAILED")
#         return redirect("http://localhost:5173/login")

#     try:
#         data = r.json()
#     except:
#         print("❌ Invalid JSON")
#         return redirect("http://localhost:5173/login")

#     if "accessToken" not in data:
#         print("❌ Token missing")
#         return redirect("http://localhost:5173/login")

#     access_token = data.get("accessToken")
#     expiry = data.get("expiryTime")
#     dhan_client_id = data.get("dhanClientId")
#     dhan_client_name = data.get("dhanClientName")
#     dhan_client_ucc = data.get("dhanClientUcc")
#     poa = data.get("givenPowerOfAttorney")

#     # ✅ HANDLE EXPIRY
#     if expiry:
#         try:
#             expires_at = timezone.make_aware(
#                 datetime.fromisoformat(expiry)
#             )
#         except:
#             expires_at = timezone.now() + timedelta(hours=24)
#     else:
#         expires_at = timezone.now() + timedelta(hours=24)

#     # ✅ SAVE TOKEN
#     session.access_token = access_token
#     session.expires_at = expires_at
#     session.dhan_client_id = dhan_client_id
#     session.dhan_client_name = dhan_client_name
#     session.dhan_client_ucc = dhan_client_ucc
#     session.power_of_attorney = poa
#     session.save()

#     print("✅ TOKEN STORED SUCCESSFULLY")

#     return redirect("http://localhost:5173/home")

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsTradingUser])
def consume_dhan_token(request):
    user = request.user
    token_id = request.data.get("tokenId")

    if not token_id:
        return Response(
            {"error": "tokenId required"},
            status=400
        )

    try:
        broker = BrokerCredential.objects.get(user=user)
    except BrokerCredential.DoesNotExist:
        return Response(
            {"error": "Broker not linked"},
            status=400
        )

    # Get latest pending session for this user
    session = BrokerSession.objects.filter(
        user=user,
        access_token__isnull=True
    ).order_by("-id").first()

    if not session:
        return Response(
            {"error": "No pending broker session found"},
            status=400
        )

    # Consume token from Dhan
    url = f"https://auth.dhan.co/app/consumeApp-consent?tokenId={token_id}"

    headers = {
        "app_id": broker.api_key,
        "app_secret": broker.api_secret
    }

    try:
        r = requests.post(url, headers=headers)
        data = r.json()
    except Exception:
        return Response(
            {"error": "Failed to contact Dhan"},
            status=500
        )

    if r.status_code != 200:
        return Response(
            {
                "error": "Dhan auth failed",
                "details": data
            },
            status=400
        )

    if "accessToken" not in data:
        return Response(
            {
                "error": "Token missing in Dhan response",
                "details": data
            },
            status=400
        )

    # Parse expiry
    expiry = data.get("expiryTime")

    try:
        expires_at = timezone.make_aware(
            datetime.fromisoformat(expiry)
        )
    except Exception:
        expires_at = timezone.now() + timedelta(hours=24)

    # Save token/session data
    session.access_token = data["accessToken"]
    session.expires_at = expires_at
    session.dhan_client_id = data.get("dhanClientId")
    session.dhan_client_name = data.get("dhanClientName")
    session.dhan_client_ucc = data.get("dhanClientUcc")
    session.power_of_attorney = data.get(
        "givenPowerOfAttorney",
        False
    )

    session.save()

    return Response({
        "message": "Dhan connected successfully",
        "redirect_to": "/home"
    })
@ratelimit(key='ip', rate='3/m', block=True)
@api_view(['POST'])
@permission_classes([AllowAny])
def request_password_reset(request):
    email = request.data.get("email")

    if not email:
        return Response({"error": "Email required"}, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        # 🔐 Do NOT reveal user existence
        return Response({"message": "If email exists, reset link sent"})

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    reset_link = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}"

    send_reset_email_task.delay(user.email, reset_link)

    return Response({"message": "Reset link sent"})


@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    uid = request.data.get("uid")
    token = request.data.get("token")
    password = request.data.get("password")

    if not password:
        return Response({"error": "Password required"}, status=400)

    try:
        uid = urlsafe_base64_decode(uid).decode()
        user = User.objects.get(pk=uid)
    except:
        return Response({"error": "Invalid link"}, status=400)

    if not default_token_generator.check_token(user, token):
        return Response({"error": "Invalid or expired token"}, status=400)

    user.set_password(password)
    user.save()
    blacklist_user_tokens(user)
    return Response({"message": "Password reset successful"})

 
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    user = request.user

    old_password = request.data.get("old_password")
    new_password = request.data.get("new_password")
    confirm_password = request.data.get("confirm_password")

    if not old_password or not new_password or not confirm_password:
        return Response({"error": "All fields required"}, status=400)

    if not user.check_password(old_password):
        return Response({"error": "Old password incorrect"}, status=400)

    if new_password != confirm_password:
        return Response({"error": "Passwords do not match"}, status=400)

    user.set_password(new_password)
    user.save()
    blacklist_user_tokens(user)

    return Response({
    "message": "Password changed successfully. Please login again.",
    "force_logout": True
})



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    serializer = UserDashboardSerializer(request.user)
    return Response(serializer.data)




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_password_otp(request):
    user = request.user

    #  RATE LIMIT (max 3 OTP per 5 min)
    recent_otp_count = OTP.objects.filter(
        user=user,
        created_at__gte=timezone.now() - timedelta(minutes=5)
    ).count()

    if recent_otp_count >= 3:
        return Response({"error": "Too many OTP requests. Try later."}, status=429)

    # Generate OTP
    OTP.objects.filter(user=user, purpose="password_reset", is_used=False).delete()
    otp = generate_otp(
    user=user,
    email=user.email,
    purpose="password_reset"
)
    send_otp_email.delay(user.email, otp, "Password Reset")

    return Response({"message": "OTP sent to your email"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_otp_and_change_password(request):
    user = request.user

    otp_input = request.data.get("otp")
    new_password = request.data.get("new_password")
    confirm_password = request.data.get("confirm_password")

    # ✅ Validation
    if not otp_input or not new_password or not confirm_password:
        return Response({
            "status": "error",
            "message": "All fields required"
        }, status=400)

    if new_password != confirm_password:
        return Response({
            "status": "error",
            "message": "Passwords do not match"
        }, status=400)

    try:
        otp = OTP.objects.filter(
            user=user,
            purpose="password_reset",
            is_used=False
        ).latest("created_at")
    except OTP.DoesNotExist:
        return Response({
            "status": "error",
            "message": "No OTP found"
        }, status=400)

    # ✅ Expiry check
    if not otp.is_valid():
        return Response({
            "status": "error",
            "message": "OTP expired"
        }, status=400)

    # 🔐 Brute-force protection
    if otp.attempts >= 5:
        return Response({
            "status": "error",
            "message": "Too many attempts. Request new OTP."
        }, status=403)

    # ❌ Wrong OTP
    if not otp.verify(otp_input):
        otp.attempts += 1
        otp.save()

        return Response({
            "status": "error",
            "message": "Invalid OTP"
        }, status=400)

    # ✅ SUCCESS
    otp.is_used = True
    otp.save()

    # 🧹 Cleanup all OTPs for this purpose
    OTP.objects.filter(user=user, purpose="password_reset").delete()

    # 🔐 Change password
    user.set_password(new_password)
    user.save()

    # 🔒 Force logout everywhere
    blacklist_user_tokens(user)

    return Response({
        "status": "success",
        "message": "Password changed successfully. Please login again.",
        "force_logout": True
    })



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reveal_api_credentials(request):
    user = request.user
    password = request.data.get("password")
    if request.user.role != "USER":
        return Response({"error": "Access denied"}, status=403)

    if not password:
        return Response({"error": "Password required"}, status=400)

    if not user.check_password(password):
        return Response({"error": "Invalid password"}, status=400)

    try:
        cred = user.brokercredential
    except BrokerCredential.DoesNotExist:
        return Response({"error": "Credentials not found"}, status=404)

    # ⏱ API KEY VALIDITY (12 months)
    valid_till = cred.updated_at + timedelta(days=365)
    remaining_days = (valid_till - timezone.now()).days

    return Response({
        "client_id": cred.client_id,
        "api_key": cred.api_key,
        "api_secret": cred.api_secret,
        "valid_till": valid_till,
        "remaining_days": remaining_days
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_api_credentials(request):
    user = request.user

    password = request.data.get("password")
    api_key = request.data.get("api_key")
    api_secret = request.data.get("api_secret")

    if request.user.role != "USER":
        return Response({"error": "Access denied"}, status=403)

    if not password or not api_key or not api_secret:
        return Response({"error": "All fields are required"}, status=400)

    # 🔐 Verify password
    if not user.check_password(password):
        return Response({"error": "Invalid password"}, status=400)

    cred, created = BrokerCredential.objects.get_or_create(user=user)

    cred.api_key = api_key
    cred.api_secret = api_secret
    cred.save()

    return Response({
        "message": "API credentials updated successfully"
    })



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def access_token_status(request):
    user = request.user

    try:
        session = BrokerSession.objects.filter(
    user=user,
    access_token__isnull=False,
    expires_at__gt=timezone.now()
).order_by('-expires_at').first()
    except BrokerSession.DoesNotExist:
        return Response({"error": "No active session"}, status=404)

    now = timezone.now()

    # 🕛 End of today
    end_of_day = datetime.combine(now.date(), time(23, 59, 59))
    end_of_day = timezone.make_aware(end_of_day)

    remaining_seconds = (end_of_day - now).total_seconds()

    return Response({
        "access_token": "********",
        "expires_at": end_of_day,
        "remaining_seconds": int(remaining_seconds)
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def create_admin_user(request):
    serializer = CreateAdminSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=400
        )

    user = serializer.save()

    return Response({
        "message": "Admin created successfully",
        "admin": UserListSerializer(user).data
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def super_admin_users_list(request):
    users = User.objects.filter(role="USER").order_by("-date_joined")

    serializer = UserListSerializer(users, many=True)

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def super_admin_admins_list(request):
    admins = User.objects.filter(
        role__in=["ADMIN", "SUPER_ADMIN"]
    ).order_by("-date_joined")

    serializer = UserListSerializer(admins, many=True)

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def super_admin_user_detail(request, user_id):
    try:
        user = User.objects.get(
            id=user_id,
            role="USER"
        )
    except User.DoesNotExist:
        return Response(
            {"error": "User not found"},
            status=404
        )

    serializer = SuperAdminUserDetailSerializer(user)

    return Response(serializer.data)
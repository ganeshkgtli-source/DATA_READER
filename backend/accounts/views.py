from datetime import datetime, timedelta, time
import traceback

import requests

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import (
    urlsafe_base64_decode,
    urlsafe_base64_encode,
)

from django_ratelimit.decorators import ratelimit

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    User,
    OTP,
    Strategy,
    StrategyCondition,
    BrokerCredential,
    BrokerSession,
)
 
 
from .permissions import (
    IsAdmin,
    IsSuperAdmin,
    IsTradingUser,
)

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserDashboardSerializer,
    CreateAdminSerializer,
    UserListSerializer,
    SuperAdminUserDetailSerializer,
    StrategySerializer,
    StrategyListSerializer,
)
import traceback
from .tasks import (
    send_reset_email_task,
    send_otp_email,
)

from .utils import (
    generate_otp,
    get_valid_broker_session,
    get_tokens_for_user,
    blacklist_user_tokens,
)
 

# 🔐 Helper: Generate JWT tokens



@ratelimit(key='ip', rate='5/m', block=True)
@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    try:
        print("📥 REGISTER REQUEST DATA:", request.data)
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
            print("❌ SERIALIZER ERRORS:", serializer.errors)  # ADD THIS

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
        traceback.print_exc()

        return Response({
        "status": "error",
        "message": str(e)
    }, status=500)

@api_view(["POST"])
@permission_classes([AllowAny])
def check_user_exists(request):
    username = request.data.get("username")
    email = request.data.get("email")
    phone = request.data.get("phone")

    if User.objects.filter(username=username).exists():
        return Response({
            "exists": True,
            "field": "username",
            "message": "Username already exists. Please choose another username."
        })

    if User.objects.filter(email=email).exists():
        return Response({
            "exists": True,
            "field": "email",
            "message": "Email already exists. Please sign in or use a different email."
        })

    if User.objects.filter(phone=phone).exists():
        return Response({
            "exists": True,
            "field": "phone",
            "message": "Phone number already exists. Please use a different phone number."
        })

    return Response({
        "exists": False
    })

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
        if not otp_obj.verify(otp):
            otp_obj.attempts += 1
            otp_obj.save()

            if otp_obj.attempts >= 3:
                return Response({
            "status": "error",
            "message": "Too many attempts. Request new OTP.",
            "blocked": True
        }, status=403)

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
        OTP.objects.filter(
    email=email,
    purpose="email_verify"
).update(is_used=True)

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

from datetime import timedelta
from django.utils import timezone
@api_view(['POST'])
@permission_classes([AllowAny])
def resend_email_otp(request):
    email = request.data.get("email")

    if not email:
        return Response({"error": "Email is required"}, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

    now = timezone.now()

    # 🔥 BLOCK CHECK
    if user.resend_blocked_until and now < user.resend_blocked_until:
        remaining = int((user.resend_blocked_until - now).total_seconds())

        return Response({
            "error": "Too many resend attempts",
            "blocked": True,
            "remaining_time": remaining
        }, status=429)

    # 🔥 INCREMENT COUNT
    user.resend_count += 1

    # 🔥 LIMIT REACHED
    if user.resend_count >= 3:
        user.resend_blocked_until = now + timedelta(minutes=5)
        user.resend_count = 0
        user.save()

        return Response({
            "error": "Too many attempts. Blocked for 5 minutes.",
            "blocked": True,
            "remaining_time": 300
        }, status=429)

    user.save()

    # 🔥 MARK OLD OTP USED (NOT DELETE)
    OTP.objects.filter(
        user=user,
        purpose="email_verify",
        is_used=False
    ).update(is_used=True)

    otp = generate_otp(
        user=user,
        email=user.email,
        purpose="email_verify"
    )

    send_otp_email.delay(user.email, otp, "Email Verification")

    return Response({
        "message": "OTP resent successfully"
    })
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    print("📥 RAW REQUEST DATA:", request.data)

    serializer = LoginSerializer(data=request.data)
    serializer.is_valid()
    print(serializer.errors)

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

        otp = generate_otp(
            user=user,
            email=user.email,
            purpose="email_verify"
        )
        send_otp_email.delay(user.email, otp, "Email Verification")

        return Response({
    "message": "Email not verified. OTP sent.",
    "email_verification_required": True,
    "email": user.email
}, status=403)

    tokens = get_tokens_for_user(user)

    # -----------------------------
    # ADMIN / SUPER ADMIN
    # -----------------------------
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

    # -----------------------------
    # USER BROKER CHECK
    # -----------------------------
    try:
        broker = BrokerCredential.objects.get(user=user)
    except BrokerCredential.DoesNotExist:
        return Response({"error": "Broker not linked"}, status=400)

    # -----------------------------
    # VALID TOKEN EXISTS?
    # -----------------------------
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

    # -----------------------------
    # DELETE OLD PENDING SESSION
    # -----------------------------
    BrokerSession.objects.filter(
        user=user,
        client_id=broker.client_id,
        access_token__isnull=True
    ).delete()

    # -----------------------------
    # GENERATE DHAN CONSENT
    # -----------------------------
    url = f"https://auth.dhan.co/app/generate-consent?client_id={broker.client_id}"

    headers = {
        "app_id": broker.api_key,
        "app_secret": broker.api_secret
    }

    r = requests.post(url, headers=headers)
    data = r.json()

    if data.get("status") != "success":
        return Response({
            "error": "Consent failed",
            "details": data
        }, status=400)

    consent_id = data["consentAppId"]

    # -----------------------------
    # CREATE NEW PENDING SESSION
    # -----------------------------
    BrokerSession.objects.create(
        user=user,
        client_id=broker.client_id,
        access_token=None,
        expires_at=timezone.now() + timedelta(minutes=10)
    )

    print("✅ NEW PENDING SESSION CREATED")

    login_url = (
        f"https://auth.dhan.co/login/consentApp-login"
        f"?consentAppId={consent_id}"
    )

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
    
 
@api_view(['GET'])
@permission_classes([AllowAny])
def consume_dhan_token(request):
    token_id = request.GET.get("tokenId")

    print("========== DHAN CALLBACK START ==========")
    print("TOKEN ID:", token_id)

    if not token_id:
        return redirect("http://localhost:5173/login")

    # ---------------------------------------
    # USE SHARED APP CREDENTIALS
    # ---------------------------------------
    temp_broker = BrokerCredential.objects.first()

    if not temp_broker:
        print("❌ No broker credentials configured")
        return redirect("http://localhost:5173/login")

    url = f"https://auth.dhan.co/app/consumeApp-consent?tokenId={token_id}"

    headers = {
        "app_id": temp_broker.api_key,
        "app_secret": temp_broker.api_secret
    }

    r = requests.post(url, headers=headers)

    print("DHAN STATUS:", r.status_code)
    print("DHAN RAW RESPONSE:", r.text)

    try:
        data = r.json()
    except Exception:
        print("❌ Invalid Dhan JSON")
        return redirect("http://localhost:5173/login")

    if r.status_code != 200 or "accessToken" not in data:
        print("❌ Dhan auth failed")
        return redirect("http://localhost:5173/login")

    # ---------------------------------------
    # IDENTIFY USER USING DHAN CLIENT ID
    # ---------------------------------------
    dhan_client_id = data.get("dhanClientId")

    if not dhan_client_id:
        print("❌ dhanClientId missing")
        return redirect("http://localhost:5173/login")

    try:
        broker = BrokerCredential.objects.get(
            client_id=dhan_client_id
        )
    except BrokerCredential.DoesNotExist:
        print("❌ Broker not found for dhanClientId")
        return redirect("http://localhost:5173/login")

    # ---------------------------------------
    # FIND USER'S PENDING SESSION
    # ---------------------------------------
    session = BrokerSession.objects.filter(
        user=broker.user,
        client_id=dhan_client_id,
        access_token__isnull=True,
        expires_at__gt=timezone.now()
    ).order_by("-id").first()

    if not session:
        print("❌ No pending session found")
        return redirect("http://localhost:5173/login")

    # ---------------------------------------
    # SAVE ACCESS TOKEN
    # ---------------------------------------
    try:
        expires_at = timezone.make_aware(
            datetime.fromisoformat(data.get("expiryTime"))
        )
    except Exception:
        expires_at = timezone.now() + timedelta(hours=24)

    session.access_token = data["accessToken"]
    session.expires_at = expires_at
    session.dhan_client_id = dhan_client_id
    session.dhan_client_name = data.get("dhanClientName")
    session.dhan_client_ucc = data.get("dhanClientUcc")
    session.power_of_attorney = data.get(
        "givenPowerOfAttorney",
        False
    )

    session.save()

    print("✅ TOKEN STORED SUCCESSFULLY")
    print("========== DHAN CALLBACK END ==========")

    return redirect("http://localhost:5173/home")



@ratelimit(key='ip', rate='3/m', block=True)
@api_view(['POST'])
@permission_classes([AllowAny])
def request_password_reset(request):
    email = request.data.get("email")

    if not email:
        return Response({"error": "Email required"}, status=400)

    # ✅ Validate email format
    from django.core.validators import validate_email
    from django.core.exceptions import ValidationError

    try:
        validate_email(email)
    except ValidationError:
        return Response({"error": "Enter a valid email address"}, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        # OPTION A (secure)
        # return Response({"message": "If email exists, reset link sent"})

        # OPTION B (your requirement)
        return Response({"error": "Email not registered"}, status=404)

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    if not settings.FRONTEND_URL:
        raise ValueError("FRONTEND_URL not configured")

    reset_link = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}"

    send_reset_email_task.delay(user.email, reset_link)

    return Response({"message": "Reset link sent successfully"})
from rest_framework.response import Response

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

    return Response({"message": "Password reset successful"}, status=200)

 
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
        return Response({"error": "Too many OTP requests. Try later, Blocked for 5 mins"}, status=429)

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
            "message": "Too many attempts. Please request a new OTP."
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

# @api_view(['GET'])
# @permission_classes([IsAuthenticated, IsSuperAdmin])
# def super_admin_users_list(request):
#     users = User.objects.filter(role="USER").order_by("-date_joined")

#     serializer = UserListSerializer(users, many=True)

#     return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def super_admin_admins_list(request):
    admins = User.objects.filter(
        role__in=["ADMIN", ]
    ).order_by("-date_joined")

    serializer = UserListSerializer(admins, many=True)

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_user_detail(request, user_id):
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


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def create_strategy(request):

    if request.user.role != "SUPER_ADMIN":
        return Response(
            {"error": "Only admins can create strategies"},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = StrategySerializer(
        data=request.data,
        context={"request": request}
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer.save(admin=request.user)

    return Response(
        {
            "message": "Strategy created successfully",
            "data": serializer.data
        },
        status=status.HTTP_201_CREATED
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def list_strategies(request):

    if request.user.role != "SUPER_ADMIN":
        return Response(
            {"error": "Only admins can access strategies"},
            status=status.HTTP_403_FORBIDDEN
        )

    strategies = Strategy.objects.filter(
        admin=request.user
    ).prefetch_related("conditions").order_by("-created_at")

    serializer = StrategyListSerializer(
        strategies,
        many=True
    )

    return Response(serializer.data)
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def strategy_detail(request, strategy_id):

    if request.user.role != "SUPER_ADMIN":
        return Response(
            {"error": "Only admins allowed"},
            status=403
        )

    try:
        strategy = Strategy.objects.select_related(
            "admin"
        ).prefetch_related(
            "conditions"
        ).get(
            id=strategy_id
        )

    except Strategy.DoesNotExist:
        return Response(
            {"error": "Strategy not found"},
            status=404
        )

    serializer = StrategyListSerializer(strategy)

    return Response(serializer.data)
@api_view(['PUT'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def update_strategy(request, strategy_id):

    if request.user.role != "SUPER_ADMIN":
        return Response(
            {"error": "Only admins allowed"},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        strategy = Strategy.objects.get(
            id=strategy_id,
            admin=request.user
        )
    except Strategy.DoesNotExist:
        return Response(
            {"error": "Strategy not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = StrategySerializer(
    strategy,
    data=request.data,
    partial=True,
    context={"request": request}
)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer.save()

    return Response({
        "message": "Strategy updated successfully",
        "data": serializer.data
    })

@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def delete_strategy(request, strategy_id):

    if request.user.role != "SUPER_ADMIN":
        return Response(
            {"error": "Only admins allowed"},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        strategy = Strategy.objects.get(
            id=strategy_id,
            admin=request.user
        )
    except Strategy.DoesNotExist:
        return Response(
            {"error": "Strategy not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    strategy.delete()

    return Response({
        "message": "Strategy deleted successfully"
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_clients_list(request):

    if request.user.role not in ["ADMIN", "SUPER_ADMIN"]:
        return Response(
            {"error": "Only admins allowed"},
            status=403
        )

    clients = User.objects.filter(role="USER").order_by("-date_joined")

    serializer = UserListSerializer(clients, many=True)

    return Response(serializer.data)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def toggle_strategy_status(request, strategy_id):

    if request.user.role != "SUPER_ADMIN":
        return Response(
            {"error": "Only admins allowed"},
            status=403
        )

    try:
        strategy = Strategy.objects.get(
            id=strategy_id,
            admin=request.user
        )
    except Strategy.DoesNotExist:
        return Response(
            {"error": "Strategy not found"},
            status=404
        )

    strategy.is_active = not strategy.is_active
    strategy.save()

    return Response({
        "message": "Strategy status updated",
        "is_active": strategy.is_active
    })
@api_view(['GET'])
@permission_classes([IsAuthenticated ,IsSuperAdmin])
def all_strategies(request):

    if request.user.role != "SUPER_ADMIN":
        return Response(
            {"error": "Only admins allowed"},
            status=403
        )

    strategies = Strategy.objects.select_related(
        "admin"
    ).prefetch_related(
        "conditions"
    ).order_by("-created_at")

    serializer = StrategyListSerializer(
        strategies,
        many=True
    )

    return Response(serializer.data)
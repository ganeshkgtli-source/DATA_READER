from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [

    # 🔐 AUTH
    path("register/", views.register_view),
    path("login/", views.login_view),
    path("logout/", views.logout_view),

    # 🔥 EMAIL OTP
    # path("send-email-otp/", views.send_email_otp),
    path("verify-email/", views.verify_email_otp),

    # 🔁 DHAN
    # path("dhan/callback/", views.dhan_callback),
    path("consume-dhan-token/", views.consume_dhan_token),

    # 🔐 PASSWORD
    path("forgot-password/", views.request_password_reset),
    path("reset-password/", views.reset_password),
        # SUPER ADMIN MANAGEMENT
    path("super-admin/create-admin/", views.create_admin_user),
    path("super-admin/users/", views.super_admin_users_list),
    path("super-admin/users/<int:user_id>/", views.super_admin_user_detail),
    path("super-admin/admins/", views.super_admin_admins_list),
    # 👤 PROFILE
    path("profile/", views.user_profile),

    # 🔑 PASSWORD CHANGE
    path("profile/change-password/", views.change_password),
    path("change-password/", views.change_password),

    # 📩 OTP PASSWORD
    path("profile/send-otp/", views.send_password_otp),
    path("profile/verify-otp-password/", views.verify_otp_and_change_password),

    # 🔐 API KEYS
    path("profile/reveal-credentials/", views.reveal_api_credentials),
    path("profile/update-credentials/", views.update_api_credentials),

    # ⏱ TOKEN STATUS
    path("profile/access-token-status/", views.access_token_status),

    # 🔁 JWT REFRESH
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
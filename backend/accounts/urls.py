from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [

    # =========================================
    # AUTH
    # =========================================
    path("register/", views.register_view),
    path("login/", views.login_view),
    path("logout/", views.logout_view),

    # =========================================
    # EMAIL OTP
    # =========================================
    path("verify-email/", views.verify_email_otp),
    path("resend-email-otp/", views.resend_email_otp),

    # =========================================
    # DHAN CALLBACK
    # =========================================
    path("dhan/callback/", views.consume_dhan_token),

    # =========================================
    # PASSWORD RESET
    # =========================================
    path("forgot-password/", views.request_password_reset),
    path("reset-password/", views.reset_password),

    # =========================================
    # USER PROFILE
    # =========================================
    path("profile/", views.user_profile),
    path("profile/change-password/", views.change_password),
    path("change-password/", views.change_password),

    # OTP PASSWORD RESET
    path("profile/send-otp/", views.send_password_otp),
    path(
        "profile/verify-otp-password/",
        views.verify_otp_and_change_password
    ),

    # =========================================
    # BROKER / API CREDENTIALS
    # =========================================
    path("profile/reveal-credentials/", views.reveal_api_credentials),
    path("profile/update-credentials/", views.update_api_credentials),

    # =========================================
    # ACCESS TOKEN STATUS
    # =========================================
    path("profile/access-token-status/", views.access_token_status),

    # =========================================
    # MANAGEMENT ADMIN (OPERATIONS)
    # =========================================
    path("operations/clients/", views.admin_clients_list),
    path("operations/users/<int:user_id>/", views.admin_user_detail),

    # =========================================
    # SUPER ADMIN (ADMIN + STRATEGY)
    # =========================================

    # Admin Management
    path("super-admin/create-admin/", views.create_admin_user),
    path("super-admin/admins/", views.super_admin_admins_list),

    # Strategy Management
    path("super-admin/strategies/", views.list_strategies),
    path("super-admin/strategies/create/", views.create_strategy),
    path("super-admin/strategies/<int:strategy_id>/", views.strategy_detail),
    path("super-admin/strategies/<int:strategy_id>/update/", views.update_strategy),
    path("super-admin/strategies/<int:strategy_id>/delete/", views.delete_strategy),
    path("super-admin/strategies/<int:strategy_id>/toggle/", views.toggle_strategy_status),

    # (Optional) All strategies
    path("super-admin/all-strategies/", views.all_strategies),

    # =========================================
    # JWT REFRESH
    # =========================================
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # =========================================
    # UTIL
    # =========================================
    path("check-user-exists/", views.check_user_exists),
]
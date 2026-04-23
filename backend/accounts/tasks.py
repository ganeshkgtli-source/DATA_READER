from celery import shared_task
import resend
from django.conf import settings

resend.api_key = settings.RESEND_API_KEY


@shared_task
def send_reset_email_task(to_email, reset_link):
    try:
        print("🔥 TASK EXECUTED")
        print((reset_link))
        response = resend.Emails.send({
              "from": "onboarding@resend.dev",
            "to": to_email,
            "subject": "Reset Your Password",
            "html": f"""
                <div style="font-family: Arial; padding:20px;">
                    <h2>Password Reset</h2>
                    <p>Click the button below to reset your password:</p>

                    <a href="{reset_link}" 
                       style="display:inline-block;
                              padding:10px 20px;
                              background:#007bff;
                              color:white;
                              text-decoration:none;
                              border-radius:5px;">
                        Reset Password
                    </a>

                    <p style="margin-top:20px;">If you didn't request this, ignore this email.</p>
                </div>
            """
        })
        print("📨 Sending to:", to_email)
        print("✅ EMAIL RESPONSE:", response)

    except Exception as e:
        print("❌ EMAIL ERROR:", str(e))


@shared_task
def send_otp_email(to_email, otp, purpose="Verification"):
    try:
        print(f"🔥 {purpose} OTP TASK EXECUTED")

        response = resend.Emails.send({
            "from": "onboarding@resend.dev",
            "to": to_email,
            "subject": f"{purpose} OTP Code",
            "html": f"""
                <div style="font-family: Arial; padding:20px;">
                    <h2>{purpose} OTP</h2>

                    <p>Your One-Time Password (OTP) is:</p>

                    <h1 style="
                        letter-spacing: 5px;
                        color: #007bff;
                        text-align: center;">
                        {otp}
                    </h1>

                    <p>This OTP is valid for <strong>5 minutes</strong>.</p>

                    <p>If you did not request this, please ignore this email.</p>
                </div>
            """
        })

        print("📨 OTP sent to:", to_email)
        print("✅ EMAIL RESPONSE:", response)

    except Exception as e:
        print("❌ EMAIL ERROR:", str(e))
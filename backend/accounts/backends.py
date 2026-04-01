from django.contrib.auth.backends import ModelBackend
from .models import User

class UsernameEmailPhoneBackend(ModelBackend):

    def authenticate(self, request, username=None, password=None, **kwargs):

        if username is None or password is None:
            return None

        user = None

        # 🔍 EMAIL
        if "@" in username:
            user = User.objects.filter(email__iexact=username).first()

        # 🔍 PHONE
        elif username.replace("+", "").isdigit():
            user = User.objects.filter(phone=username).first()

        # 🔍 USERNAME
        else:
            user = User.objects.filter(username=username).first()

        # 🔐 PASSWORD CHECK
        if user and user.is_active and user.check_password(password):
            return user

        return None
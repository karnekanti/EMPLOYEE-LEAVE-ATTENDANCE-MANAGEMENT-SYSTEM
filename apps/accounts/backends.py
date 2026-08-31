from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()

class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        # Admin passes the input into the `username` param or `email` kwarg
        identifier = kwargs.get('email', username)
        if not identifier or not password:
            return None
        
        try:
            # Match by either email (case-insensitive) OR username (case-insensitive)
            user = User.objects.filter(
                Q(email__iexact=identifier) | Q(username__iexact=identifier)
            ).first()

            if user and user.check_password(password) and self.user_can_authenticate(user):
                return user
        except Exception:
            return None
        return None
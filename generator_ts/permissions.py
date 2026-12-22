import time

from rest_framework.permissions import BasePermission


class TotpRequired(BasePermission):
    message = "Вы двойную авторизацию не прошли"

    def has_permission(self, request, view):
        totp_activated = request.session.get("totp_activated", False)
        totp_timeout = request.session.get("totp_timeout", 0)
        if not totp_activated or totp_timeout < totp_timeout < time.time():
            request.session["totp_activated"] = False
            return False

        return bool(request.user and request.session.get('totp_activated', False))

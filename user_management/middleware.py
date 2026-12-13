from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect

from .services import is_user_blocked


class UserBlockMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:

            if is_user_blocked(request.user):

                logout(request)

                messages.error(
                    request,
                    'Your account has been blocked. '
                    'Please contact customer support.'
                )

                return redirect('login')

        return self.get_response(request)
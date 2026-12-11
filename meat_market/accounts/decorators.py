from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
def role_required(role):
    def deco(view):
        @login_required
        @wraps(view)
        def w(request, *a, **k):
            if request.user.role != role: raise PermissionDenied
            return view(request, *a, **k)
        return w
    return deco

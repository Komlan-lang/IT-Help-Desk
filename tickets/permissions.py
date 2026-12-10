from functools import wraps
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def is_technician(user):
    return user.is_authenticated and user.groups.filter(name='Technician').exists()


def technician_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not is_technician(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper
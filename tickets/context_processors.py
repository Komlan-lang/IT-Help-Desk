from .permissions import is_technician


def role(request):
    return {'is_technician': is_technician(request.user)}
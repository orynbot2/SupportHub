from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from accounts.models import User
def it_required(view):
    @login_required
    @wraps(view)
    def wrapped(request,*args,**kwargs):
        if request.user.role not in {User.Role.SPECIALIST,User.Role.ADMIN} and not request.user.is_superuser: raise PermissionDenied
        return view(request,*args,**kwargs)
    return wrapped
def record_change(ticket,user,field,old,new):
    from .models import TicketHistory
    if str(old)!=str(new):
        TicketHistory.objects.create(ticket=ticket,user=user,change_type=field,old_value=str(old or ""),new_value=str(new or ""))

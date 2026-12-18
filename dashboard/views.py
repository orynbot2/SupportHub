from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from tickets.models import Ticket
from tickets.views import visible_tickets
@login_required
def index(request):
    qs=visible_tickets(request.user)
    stats=qs.aggregate(
        total=Count("id"),
        new=Count("id", filter=Q(status=Ticket.Status.NEW)),
        active=Count("id", filter=Q(status=Ticket.Status.IN_PROGRESS)),
        waiting=Count("id", filter=Q(status=Ticket.Status.WAITING)),
        resolved=Count("id", filter=Q(status=Ticket.Status.RESOLVED)),
        closed=Count("id", filter=Q(status=Ticket.Status.CLOSED)),
    )
    stats["status_total"] = sum(stats[key] for key in ("new", "active", "waiting", "resolved", "closed"))
    return render(request,"dashboard/index.html",{"stats":stats,"recent":qs[:7]})

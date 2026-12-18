from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Ticket
from .permissions import record_change
@transaction.atomic
def close_ticket(ticket,user,resolution):
    ticket=Ticket.objects.select_for_update().get(pk=ticket.pk)
    if ticket.status==Ticket.Status.CLOSED: raise ValidationError("Заявка уже закрыта.")
    if not (resolution or "").strip(): raise ValidationError("Невозможно закрыть заявку. Сначала укажите описание выполненного решения")
    old_status=ticket.get_status_display()
    ticket.resolution=resolution.strip()
    ticket.status=Ticket.Status.CLOSED
    ticket.closed_at=timezone.now()
    ticket.save()
    record_change(ticket,user,"Статус",old_status,ticket.get_status_display())
    return ticket

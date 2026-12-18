from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404,redirect,render
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from .forms import CommentForm,TicketCreateForm,TicketEditForm,TicketManagementForm
from .models import Category,Ticket,TicketComment,TicketHistory
from .permissions import it_required,record_change
from .services import close_ticket
def visible_tickets(user):
    qs=Ticket.objects.select_related("author","category","assignee")
    return qs if user.is_it else qs.filter(author=user)
@login_required
def ticket_list(request):
    qs=visible_tickets(request.user)
    query=request.GET.get("q","").strip()
    if query: qs=qs.filter(Q(number__icontains=query)|Q(title__icontains=query))
    for key,field in (("status","status"),("category","category_id"),("priority","priority")):
        if request.GET.get(key): qs=qs.filter(**{field:request.GET[key]})
    allowed={"created_at","-created_at","title","-title","priority","-priority"}
    ordering=request.GET.get("sort","-created_at")
    qs=qs.order_by(ordering if ordering in allowed else "-created_at")
    page=Paginator(qs,12).get_page(request.GET.get("page"))
    return render(request,"tickets/list.html",{"page_obj":page,"categories":Category.objects.all(),"statuses":Ticket.Status.choices,"priorities":Ticket.Priority.choices})
@login_required
def ticket_create(request):
    form=TicketCreateForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        ticket=form.save(commit=False); ticket.author=request.user; ticket.save()
        TicketHistory.objects.create(ticket=ticket,user=request.user,change_type="Создание",new_value="Заявка создана")
        messages.success(request,f"Заявка {ticket.number} создана.")
        return redirect("tickets:detail",pk=ticket.pk)
    return render(request,"tickets/form.html",{"form":form,"page_title":"Новая заявка"})
@login_required
def ticket_detail(request,pk):
    ticket=get_object_or_404(visible_tickets(request.user),pk=pk)
    comment_form=CommentForm(request.POST or None,prefix="comment")
    management_form=TicketManagementForm(instance=ticket,prefix="manage") if request.user.is_it else None
    if request.method=="POST" and request.POST.get("action")=="comment" and comment_form.is_valid():
        if ticket.status==Ticket.Status.CLOSED:
            messages.error(request,"Нельзя добавить комментарий к закрытой заявке.")
        else:
            comment=comment_form.save(commit=False); comment.ticket=ticket; comment.author=request.user; comment.save()
            messages.success(request,"Комментарий добавлен.")
        return redirect("tickets:detail",pk=pk)
    if request.method=="POST" and request.POST.get("action")=="manage" and request.user.is_it:
        management_form=TicketManagementForm(request.POST,instance=ticket,prefix="manage")
        if ticket.status==Ticket.Status.CLOSED:
            messages.error(request,"Закрытая заявка не редактируется.")
        elif management_form.is_valid():
            old={k:getattr(ticket,k) for k in ("status","priority","category","assignee","resolution")}
            changed=management_form.save(commit=False)
            if changed.status==Ticket.Status.CLOSED:
                try: changed=close_ticket(ticket,request.user,changed.resolution)
                except ValidationError as exc:
                    for error in exc.messages: messages.error(request,error)
                    return redirect("tickets:detail",pk=pk)
            else: changed.save()
            for field in old:
                current=getattr(changed,field)
                display=lambda obj,f: str(obj) if f in {"category","assignee"} else getattr(changed,f"get_{f}_display")() if f in {"status","priority"} else str(obj or "")
                record_change(changed,request.user,field,display(old[field],field),display(current,field))
            messages.success(request,"Изменения сохранены.")
        return redirect("tickets:detail",pk=pk)
    return render(request,"tickets/detail.html",{"ticket":ticket,"comment_form":comment_form,"management_form":management_form})
@login_required
def ticket_edit(request,pk):
    ticket=get_object_or_404(Ticket,pk=pk)
    if not request.user.is_it and ticket.author_id!=request.user.id: from django.core.exceptions import PermissionDenied; raise PermissionDenied
    if ticket.status!=Ticket.Status.NEW: messages.error(request,"Редактировать можно только новую заявку."); return redirect("tickets:detail",pk=pk)
    form=TicketEditForm(request.POST or None,instance=ticket)
    if request.method=="POST" and form.is_valid():
        old_title=ticket.title; saved=form.save()
        record_change(saved,request.user,"Заголовок",old_title,saved.title)
        messages.success(request,"Заявка обновлена."); return redirect("tickets:detail",pk=pk)
    return render(request,"tickets/form.html",{"form":form,"page_title":f"Редактирование {ticket.number}"})
@it_required
@require_POST
def ticket_delete(request,pk):
    ticket=get_object_or_404(Ticket,pk=pk)
    if ticket.status not in {Ticket.Status.NEW,Ticket.Status.CLOSED}:
        messages.error(request,"Удалить можно только новую или закрытую заявку.")
    else:
        ticket.delete(); messages.success(request,"Заявка удалена.")
    return redirect("tickets:list")
@it_required
@require_POST
def ticket_close(request,pk):
    ticket=get_object_or_404(Ticket,pk=pk)
    try:
        close_ticket(ticket,request.user,request.POST.get("resolution",""))
        messages.success(request,"Заявка закрыта.")
    except ValidationError as exc:
        for error in exc.messages: messages.error(request,error)
    return redirect("tickets:detail",pk=pk)

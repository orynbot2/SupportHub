import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
class Category(models.Model):
    name=models.CharField("Название",max_length=100,unique=True)
    description=models.TextField("Описание",blank=True)
    created_at=models.DateTimeField("Создана",auto_now_add=True)
    class Meta:
        ordering=("name",)
        verbose_name="категория"
        verbose_name_plural="категории"
    def __str__(self): return self.name
class Ticket(models.Model):
    class Status(models.TextChoices):
        NEW="new","Новая"
        IN_PROGRESS="in_progress","Принята в работу"
        WAITING="waiting","Ожидает ответа"
        RESOLVED="resolved","Решена"
        CLOSED="closed","Закрыта"
    class Priority(models.TextChoices):
        LOW="low","Низкий"
        MEDIUM="medium","Средний"
        HIGH="high","Высокий"
        CRITICAL="critical","Критический"
    number=models.CharField("Номер",max_length=12,unique=True,editable=False,db_index=True)
    title=models.CharField("Заголовок",max_length=180)
    description=models.TextField("Описание проблемы")
    category=models.ForeignKey(Category,verbose_name="Категория",on_delete=models.PROTECT,related_name="tickets")
    author=models.ForeignKey(settings.AUTH_USER_MODEL,verbose_name="Автор",on_delete=models.PROTECT,related_name="tickets")
    assignee=models.ForeignKey(settings.AUTH_USER_MODEL,verbose_name="Ответственный специалист",null=True,blank=True,on_delete=models.SET_NULL,related_name="assigned_tickets")
    priority=models.CharField("Приоритет",max_length=12,choices=Priority.choices,default=Priority.MEDIUM,db_index=True)
    status=models.CharField("Статус",max_length=16,choices=Status.choices,default=Status.NEW,db_index=True)
    resolution=models.TextField("Описание решения",blank=True)
    created_at=models.DateTimeField("Создана",auto_now_add=True,db_index=True)
    updated_at=models.DateTimeField("Обновлена",auto_now=True)
    closed_at=models.DateTimeField("Закрыта",null=True,blank=True)
    class Meta:
        ordering=("-created_at",)
        indexes=[models.Index(fields=("status","priority","created_at"))]
        verbose_name="заявка"
        verbose_name_plural="заявки"
    def save(self,*args,**kwargs):
        if not self.number: self.number=f"SH-{uuid.uuid4().hex[:8].upper()}"
        if self.status==self.Status.CLOSED:
            if not self.resolution.strip(): raise ValidationError({"resolution":"Невозможно закрыть заявку. Сначала укажите описание выполненного решения"})
            if not self.closed_at: self.closed_at=timezone.now()
        super().save(*args,**kwargs)
    def __str__(self): return f"{self.number} — {self.title}"
class TicketComment(models.Model):
    ticket=models.ForeignKey(Ticket,verbose_name="Заявка",on_delete=models.CASCADE,related_name="comments")
    author=models.ForeignKey(settings.AUTH_USER_MODEL,verbose_name="Автор",on_delete=models.PROTECT,related_name="ticket_comments")
    text=models.TextField("Комментарий")
    created_at=models.DateTimeField("Создан",auto_now_add=True)
    class Meta:
        ordering=("created_at",)
        verbose_name="комментарий"
        verbose_name_plural="комментарии"
    def __str__(self): return f"Комментарий к {self.ticket.number}"
class TicketHistory(models.Model):
    ticket=models.ForeignKey(Ticket,verbose_name="Заявка",on_delete=models.CASCADE,related_name="history")
    user=models.ForeignKey(settings.AUTH_USER_MODEL,verbose_name="Пользователь",null=True,on_delete=models.SET_NULL,related_name="ticket_history")
    change_type=models.CharField("Тип изменения",max_length=40)
    old_value=models.TextField("Старое значение",blank=True)
    new_value=models.TextField("Новое значение",blank=True)
    created_at=models.DateTimeField("Дата изменения",auto_now_add=True)
    class Meta:
        ordering=("-created_at",)
        verbose_name="запись истории"
        verbose_name_plural="история изменений"

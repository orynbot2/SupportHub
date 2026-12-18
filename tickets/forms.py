from django import forms
from accounts.models import User
from .models import Ticket,TicketComment
class TicketCreateForm(forms.ModelForm):
    class Meta:
        model=Ticket
        fields=("title","description","category")
        widgets={"description":forms.Textarea(attrs={"rows":5})}
    def clean_title(self):
        value=self.cleaned_data["title"].strip()
        if len(value)<5: raise forms.ValidationError("Введите заголовок длиной не менее 5 символов.")
        return value
    def clean_description(self):
        value=self.cleaned_data["description"].strip()
        if len(value)<15: raise forms.ValidationError("Опишите проблему подробнее (не менее 15 символов).")
        return value
class TicketEditForm(TicketCreateForm): pass
class TicketManagementForm(forms.ModelForm):
    class Meta:
        model=Ticket
        fields=("status","priority","category","assignee","resolution")
        widgets={"resolution":forms.Textarea(attrs={"rows":3})}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields["assignee"].queryset=User.objects.filter(role__in=[User.Role.SPECIALIST,User.Role.ADMIN])
    def clean(self):
        data=super().clean()
        if data.get("status")==Ticket.Status.CLOSED and not (data.get("resolution") or "").strip():
            self.add_error("resolution","Невозможно закрыть заявку. Сначала укажите описание выполненного решения")
        return data
class CommentForm(forms.ModelForm):
    class Meta:
        model=TicketComment
        fields=("text",)
        widgets={"text":forms.Textarea(attrs={"rows":3,"placeholder":"Напишите комментарий..."})}
    def clean_text(self):
        value=self.cleaned_data["text"].strip()
        if not value: raise forms.ValidationError("Комментарий не может быть пустым.")
        return value

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
class RegistrationForm(UserCreationForm):
    email=forms.EmailField(label="Электронная почта")
    first_name=forms.CharField(label="Имя",max_length=150)
    last_name=forms.CharField(label="Фамилия",max_length=150)
    class Meta:
        model=User
        fields=("username","first_name","last_name","email")
        labels={"username":"Имя пользователя"}
    def save(self,commit=True):
        user=super().save(commit=False)
        user.role=User.Role.EMPLOYEE
        user.email=self.cleaned_data["email"].lower()
        user.first_name=self.cleaned_data["first_name"]
        user.last_name=self.cleaned_data["last_name"]
        if commit: user.save()
        return user
    def clean_email(self):
        email=self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists(): raise forms.ValidationError("Пользователь с такой почтой уже зарегистрирован.")
        return email

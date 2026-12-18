from django.contrib.auth.models import AbstractUser
from django.db import models
class User(AbstractUser):
    class Role(models.TextChoices):
        EMPLOYEE="employee","Сотрудник"
        SPECIALIST="specialist","IT-специалист"
        ADMIN="admin","Администратор"
    role=models.CharField("Роль",max_length=16,choices=Role.choices,default=Role.EMPLOYEE,db_index=True)
    email=models.EmailField("Электронная почта",unique=True)
    date_joined=models.DateTimeField("Дата регистрации",auto_now_add=True)
    class Meta:
        verbose_name="пользователь"
        verbose_name_plural="пользователи"
    def __str__(self): return self.get_full_name() or self.username

    def save(self, *args, **kwargs):
        previous_role = None
        if self.pk:
            previous_role = type(self).objects.filter(pk=self.pk).values_list("role", flat=True).first()
        if self.role == self.Role.ADMIN:
            self.is_staff = True
            self.is_superuser = True
        elif previous_role == self.Role.ADMIN:
            self.is_staff = False
            self.is_superuser = False
        super().save(*args, **kwargs)

    @property
    def is_it(self): return self.role in {self.Role.SPECIALIST,self.Role.ADMIN} or self.is_superuser

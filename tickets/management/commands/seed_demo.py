from django.core.management.base import BaseCommand
from accounts.models import User
from tickets.models import Category,Ticket,TicketComment,TicketHistory

class Command(BaseCommand):
    help="Создать безопасный набор демонстрационных данных."
    def handle(self,*args,**options):
        employees=[]
        for username,first,last in [("demo.employee","Алексей","Сотрудников"),("demo.employee2","Мария","Новикова"),("demo.employee3","Данияр","Иванов")]:
            user,_=User.objects.get_or_create(username=username,defaults={"first_name":first,"last_name":last,"email":f"{username.replace('.','')}@example.test","role":User.Role.EMPLOYEE})
            user.set_password("DemoPass!2026"); user.save()
            employees.append(user)
        specialist,_=User.objects.get_or_create(username="demo.specialist",defaults={"first_name":"Ирина","last_name":"Техническая","email":"specialist@example.test","role":User.Role.SPECIALIST})
        specialist.role=User.Role.SPECIALIST; specialist.set_password("DemoPass!2026"); specialist.save()
        admin,_=User.objects.get_or_create(username="demo.admin",defaults={"first_name":"Администратор","last_name":"Демо","email":"admin@example.test","role":User.Role.ADMIN})
        admin.role=User.Role.ADMIN; admin.is_staff=True; admin.is_superuser=True; admin.set_password("DemoPass!2026"); admin.save()
        category_names=["Компьютеры и оборудование","Программное обеспечение","Интернет и сеть","Принтеры и периферия","Учетные записи и доступ","Другое"]
        categories=[Category.objects.get_or_create(name=name,defaults={"description":f"Обращения: {name.lower()}."})[0] for name in category_names]
        titles=["Не подключается Wi-Fi","Нужна установка офисного пакета","Принтер печатает бледно","Сброс пароля учетной записи","Перегревается рабочий ноутбук","Нет доступа к общей папке","Ошибка при запуске приложения","Не работает второй монитор","Настройка VPN для командировки","Запрос на установку обновления","Периодически пропадает сеть","Не открывается корпоративный портал"]
        category_indexes=[2,1,3,4,0,4,1,0,2,1,2,1]
        statuses=[Ticket.Status.NEW,Ticket.Status.IN_PROGRESS,Ticket.Status.WAITING,Ticket.Status.RESOLVED,Ticket.Status.CLOSED]
        priorities=[Ticket.Priority.LOW,Ticket.Priority.MEDIUM,Ticket.Priority.HIGH,Ticket.Priority.CRITICAL]
        for i,title in enumerate(titles):
            demo_category=categories[category_indexes[i]]
            ticket,created=Ticket.objects.get_or_create(title=title,author=employees[i%len(employees)],defaults={"description":f"Демонстрационное описание обращения №{i+1}. Проблема воспроизводится при обычной работе и требует проверки IT-службой.","category":demo_category,"priority":priorities[i%len(priorities)],"status":statuses[i%len(statuses)],"assignee":specialist if i%4 else None,"resolution":"Доступ восстановлен, результат проверен." if statuses[i%5] in {Ticket.Status.RESOLVED,Ticket.Status.CLOSED} else ""})
            if not created and ticket.category_id != demo_category.pk:
                Ticket.objects.filter(pk=ticket.pk,author__username__startswith="demo.employee").update(category=demo_category)
            if created:
                TicketHistory.objects.create(ticket=ticket,user=employees[i%len(employees)],change_type="Создание",new_value="Демонстрационная заявка создана")
                if i%3==0: TicketComment.objects.create(ticket=ticket,author=specialist,text="Взято в работу, проверяю ситуацию.")
        self.stdout.write(self.style.SUCCESS(f"Демо-данные готовы: {Ticket.objects.filter(title__in=titles).count()} заявок; повторный запуск безопасен."))


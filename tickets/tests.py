from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from .models import Category,Ticket,TicketComment
from .services import close_ticket

class SupportHubTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.employee=User.objects.create_user("worker","worker@example.test","StrongPass!22",first_name="Иван")
        cls.other=User.objects.create_user("other","other@example.test","StrongPass!22")
        cls.it=User.objects.create_user("specialist","it@example.test","StrongPass!22",role=User.Role.SPECIALIST)
        cls.category=Category.objects.create(name="Сеть")
        cls.ticket=Ticket.objects.create(title="Не работает сеть",description="Подробное описание проблемы сети.",category=cls.category,author=cls.employee)
    def test_registration_creates_employee(self):
        response=self.client.post(reverse("accounts:register"),{"username":"new","first_name":"Анна","last_name":"Тест","email":"new@example.test","password1":"StrongPass!2026","password2":"StrongPass!2026"})
        self.assertEqual(response.status_code,302)
        self.assertEqual(User.objects.get(username="new").role,User.Role.EMPLOYEE)
    def test_login(self):
        self.assertTrue(self.client.login(username="worker",password="StrongPass!22"))
        self.assertEqual(self.client.get(reverse("dashboard:index")).status_code,200)
    def test_create_ticket_and_validation(self):
        self.client.force_login(self.employee)
        response=self.client.post(reverse("tickets:create"),{"title":"Новый запрос","description":"Подробное описание проблемы для теста.","category":self.category.pk})
        self.assertEqual(response.status_code,302)
        self.assertEqual(Ticket.objects.filter(author=self.employee).count(),2)
        bad=self.client.post(reverse("tickets:create"),{"title":"Нет","description":"Коротко","category":self.category.pk})
        self.assertEqual(bad.status_code,200)
        self.assertEqual(Ticket.objects.filter(title="Нет").count(),0)
    def test_employee_sees_own_but_not_foreign_ticket(self):
        foreign_ticket=Ticket.objects.create(title="Чужая заявка",description="Достаточно подробное описание чужой заявки.",category=self.category,author=self.other)
        self.client.force_login(self.employee)
        listing=self.client.get(reverse("tickets:list"))
        self.assertContains(listing,self.ticket.number)
        self.assertNotContains(listing,foreign_ticket.number)
        self.assertEqual(self.client.get(reverse("tickets:detail",args=[self.ticket.pk])).status_code,200)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("tickets:detail",args=[self.ticket.pk])).status_code,404)
    def test_employee_cannot_manage_status(self):
        self.client.force_login(self.employee)
        response=self.client.post(reverse("tickets:detail",args=[self.ticket.pk]),{"action":"manage","manage-status":Ticket.Status.CLOSED,"manage-priority":Ticket.Priority.HIGH,"manage-assignee":self.it.pk})
        self.assertEqual(response.status_code,200)
        forbidden=self.client.post(reverse("tickets:close",args=[self.ticket.pk]),{"resolution":"Самостоятельное закрытие"})
        self.assertEqual(forbidden.status_code,403)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status,Ticket.Status.NEW)
        self.assertIsNone(self.ticket.assignee)
    def test_it_management_and_priority(self):
        self.client.force_login(self.it)
        self.assertContains(self.client.get(reverse("tickets:list")),self.ticket.number)
        response=self.client.post(reverse("tickets:detail",args=[self.ticket.pk]),{"action":"manage","manage-status":Ticket.Status.IN_PROGRESS,"manage-priority":Ticket.Priority.HIGH,"manage-category":self.category.pk,"manage-assignee":self.it.pk,"manage-resolution":""})
        self.assertEqual(response.status_code,302)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.priority,Ticket.Priority.HIGH)
        self.assertEqual(self.ticket.status,Ticket.Status.IN_PROGRESS)
        self.assertEqual(self.ticket.assignee,self.it)

    def test_administrator_has_user_and_ticket_admin_access(self):
        admin=User.objects.create_user("site-admin","admin@example.test","StrongPass!22",role=User.Role.ADMIN)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse("admin:accounts_user_changelist")).status_code,200)
        self.assertEqual(self.client.get(reverse("admin:tickets_ticket_changelist")).status_code,200)

    def test_dashboard_statistics_cover_every_status_and_refresh(self):
        self.client.force_login(self.employee)
        response=self.client.get(reverse("dashboard:index"))
        stats=response.context["stats"]
        self.assertEqual(stats["status_total"],stats["total"])
        self.assertEqual(stats["waiting"],0)
        self.client.post(reverse("tickets:create"),{"title":"Новый запрос","description":"Подробное описание проблемы для теста.","category":self.category.pk})
        response=self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.context["stats"]["total"],2)
        self.assertEqual(response.context["stats"]["status_total"],2)
        self.assertContains(response,"Ожидают ответа")
        self.client.force_login(self.it)
        self.client.post(reverse("tickets:detail",args=[self.ticket.pk]),{"action":"manage","manage-status":Ticket.Status.WAITING,"manage-priority":Ticket.Priority.MEDIUM,"manage-category":self.category.pk,"manage-resolution":""})
        stats=self.client.get(reverse("dashboard:index")).context["stats"]
        self.assertEqual(stats["waiting"],1)
        self.assertEqual(stats["status_total"],stats["total"])
    def test_comment_creation(self):
        self.client.force_login(self.employee)
        self.client.post(reverse("tickets:detail",args=[self.ticket.pk]),{"action":"comment","comment-text":"Дополнительные сведения"})
        self.assertTrue(TicketComment.objects.filter(ticket=self.ticket,author=self.employee).exists())
    def test_close_requires_resolution_and_success(self):
        with self.assertRaises(ValidationError):
            close_ticket(self.ticket,self.it,"  ")
        self.ticket.refresh_from_db()
        self.assertNotEqual(self.ticket.status,Ticket.Status.CLOSED)
        closed=close_ticket(self.ticket,self.it,"Заменён сетевой кабель.")
        self.assertEqual(closed.status,Ticket.Status.CLOSED)
        self.assertTrue(closed.closed_at)
        with self.assertRaises(ValidationError): close_ticket(closed,self.it,"Повтор")
    def test_http_close_without_resolution_is_rejected(self):
        self.client.force_login(self.it)
        response=self.client.post(reverse("tickets:close",args=[self.ticket.pk]),{"resolution":"   "},follow=True)
        self.assertContains(response,"Невозможно закрыть заявку")
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status,Ticket.Status.NEW)
    def test_closed_ticket_cannot_be_edited(self):
        closed=close_ticket(self.ticket,self.it,"Настроен доступ.")
        self.client.force_login(self.it)
        self.assertEqual(self.client.post(reverse("tickets:detail",args=[closed.pk]),{"action":"manage","manage-status":Ticket.Status.RESOLVED,"manage-priority":Ticket.Priority.LOW,"manage-category":self.category.pk,"manage-resolution":"x"}).status_code,302)
        closed.refresh_from_db()
        self.assertEqual(closed.status,Ticket.Status.CLOSED)
    def test_search_and_filters(self):
        self.client.force_login(self.it)
        response=self.client.get(reverse("tickets:list"),{"q":self.ticket.number,"status":Ticket.Status.NEW})
        self.assertContains(response,self.ticket.number)
        response=self.client.get(reverse("tickets:list"),{"q":"not-found"})
        self.assertNotContains(response,self.ticket.number)
        self.assertContains(self.client.get(reverse("tickets:list")),"Сбросить")
    def test_required_fields(self):
        from .forms import TicketCreateForm
        self.assertFalse(TicketCreateForm(data={}).is_valid())

    def test_demo_categories_match_ticket_subject_and_leave_other_tickets_untouched(self):
        original_category_id=self.ticket.category_id
        call_command("seed_demo",verbosity=0)
        expected={
            "Не подключается Wi-Fi":"Интернет и сеть",
            "Нужна установка офисного пакета":"Программное обеспечение",
            "Принтер печатает бледно":"Принтеры и периферия",
            "Сброс пароля учетной записи":"Учетные записи и доступ",
            "Не работает второй монитор":"Компьютеры и оборудование",
            "Запрос на установку обновления":"Программное обеспечение",
            "Периодически пропадает сеть":"Интернет и сеть",
        }
        for title,category_name in expected.items():
            demo_ticket=Ticket.objects.get(title=title,author__username__startswith="demo.employee")
            self.assertEqual(demo_ticket.category.name,category_name)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.category_id,original_category_id)


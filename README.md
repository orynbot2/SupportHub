# SupportHub

Веб-система для регистрации и сопровождения IT-обращений сотрудников. Русскоязычный интерфейс, адаптивная панель, Django ORM и серверное управление доступом.

## Возможности
- Регистрация сотрудников, вход и роли сотрудника/IT-специалиста/администратора.
- Создание, просмотр, редактирование новых заявок, поиск и фильтры.
- IT-управление статусом, приоритетом, категорией и ответственным, комментарии и история.
- Статистика Dashboard по всем пяти статусам, включая «Ожидает ответа».
- Закрытие невозможно без заполненного решения; закрытые обращения нельзя повторно менять.
- Django Admin, SQLite локально и PostgreSQL в production.

## Технологии
Python 3.12+, Django 5.2, SQLite/PostgreSQL, Django Templates, CSS, JavaScript, WhiteNoise, Gunicorn.

## Локальный запуск (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```
Откройте http://127.0.0.1:8000. Для первичной разработки допустим локальный ключ по умолчанию; перед публикацией задайте уникальный SECRET_KEY в окружении.

## Демонстрационная учётная запись
Команда `seed_demo` создаёт demo-пользователей с паролем `DemoPass!2026`: `demo.employee`, `demo.specialist`, `demo.admin`. Она также исправляет категории только у заявок из своего набора. Прочие заявки не меняются. Используйте эти данные только локально; не переносите их в production. Команда идемпотентна.

## Проверка
```powershell
python manage.py test
python manage.py check
python manage.py makemigrations --check --dry-run
```
Создать новые миграции после изменений: `python manage.py makemigrations`; применить: `python manage.py migrate`.

## Роли и бизнес-правило
Сотрудник видит только собственные заявки и может менять только новые. IT видит все и управляет обработкой. При назначении роли «Администратор» пользователь получает доступ к Django Admin для управления пользователями и заявками. Сервис `close_ticket`, модель и формы независимо блокируют закрытие без решения.

## Структура
`config/` настройки; `accounts/` пользователи и регистрация; `tickets/` модели, права, сервисы и CRUD; `dashboard/` статистика; `templates/`, `static/` интерфейс; `docs/` схема БД.

## Render
Подключите репозиторий к Render и используйте Blueprint из `render.yaml`. Он создаёт PostgreSQL, запускает `build.sh` с миграциями и статикой и стартует Gunicorn. Укажите `CSRF_TRUSTED_ORIGINS=https://<имя-сервиса>.onrender.com` для домена приложения. Render сформирует секрет автоматически. Не публикуйте .env и не используйте демо-пароли в интернете.



#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input

if [[ -n "${ADMIN_USERNAME:-}" && -n "${ADMIN_EMAIL:-}" && -n "${ADMIN_PASSWORD:-}" ]]; then
python manage.py shell <<'PY'
import os
from accounts.models import User

username = os.environ["ADMIN_USERNAME"]
email = os.environ["ADMIN_EMAIL"]
password = os.environ["ADMIN_PASSWORD"]

user, created = User.objects.get_or_create(
    username=username,
    defaults={"email": email, "role": User.Role.ADMIN}
)

if created or not user.is_superuser:
    user.email = email
    user.role = User.Role.ADMIN
    user.set_password(password)
    user.save()
    print("Admin account created or updated.")
else:
    print("Admin account already exists.")
PY
fi

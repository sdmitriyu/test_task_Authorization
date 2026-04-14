from django.db import migrations
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.hashers import make_password  # ← ДОБАВИТЬ ИМПОРТ


def create_initial_data(apps, schema_editor):
    Permission = apps.get_model('myapp', 'Permission')
    Role = apps.get_model('myapp', 'Role')
    User = apps.get_model('myapp', 'User')
    UserSession = apps.get_model('myapp', 'UserSession')

    # 1. Разрешения
    view_reports = Permission.objects.create(
        codename='view_reports',
        description='Просмотр отчётов'
    )
    create_order = Permission.objects.create(
        codename='create_order',
        description='Создание заказов'
    )
    delete_user = Permission.objects.create(
        codename='delete_user',
        description='Удаление пользователей'
    )
    manage_roles = Permission.objects.create(
        codename='manage_roles',
        description='Управление ролями и разрешениями'
    )

    # 2. Роли
    admin_role = Role.objects.create(name='Admin')
    admin_role.permissions.add(view_reports, create_order, delete_user, manage_roles)

    manager_role = Role.objects.create(name='Manager')
    manager_role.permissions.add(view_reports, create_order)

    viewer_role = Role.objects.create(name='Viewer')
    viewer_role.permissions.add(view_reports)

    # 3. Пользователи (пароли хешируем вручную)
    admin = User.objects.create(
        full_name='Администратор Системы',
        email='admin@test.com',
        password=make_password('admin123'),  # ← ВРУЧНУЮ
        is_active=True,
        created_at=timezone.now()
    )
    admin.roles.add(admin_role)

    manager = User.objects.create(
        full_name='Иван Менеджер',
        email='manager@test.com',
        password=make_password('manager123'),  # ← ВРУЧНУЮ
        is_active=True,
        created_at=timezone.now()
    )
    manager.roles.add(manager_role)

    viewer = User.objects.create(
        full_name='Петр Зритель',
        email='viewer@test.com',
        password=make_password('viewer123'),  # ← ВРУЧНУЮ
        is_active=True,
        created_at=timezone.now()
    )
    viewer.roles.add(viewer_role)

    # 4. Сессия для админа
    UserSession.objects.create(
        user=admin,
        token='aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee',
        expires_at=timezone.now() + timedelta(days=7)
    )


def reverse_initial_data(apps, schema_editor):
    Permission = apps.get_model('myapp', 'Permission')
    Role = apps.get_model('myapp', 'Role')
    User = apps.get_model('myapp', 'User')
    
    User.objects.filter(email__in=['admin@test.com', 'manager@test.com', 'viewer@test.com']).delete()
    Role.objects.filter(name__in=['Admin', 'Manager', 'Viewer']).delete()
    Permission.objects.filter(codename__in=['view_reports', 'create_order', 'delete_user', 'manage_roles']).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('myapp', '0002_alter_permission_id_alter_role_id_alter_user_id_and_more'),
    ]

    operations = [
        migrations.RunPython(create_initial_data, reverse_initial_data),
    ]
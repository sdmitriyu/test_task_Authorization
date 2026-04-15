# Система аутентификации и авторизации (тестовое задание)

## Описание проекта

Бэкенд-приложение с собственной системой аутентификации и разграничения прав доступа (RBAC), реализованное без использования встроенных механизмов Django auth и готовых JWT-библиотек.

Основные возможности:
- Регистрация, вход и выход пользователей
- Мягкое удаление аккаунта (деактивация)
- Собственная система ролей и разрешений
- Защищённые эндпоинты с проверкой прав
- API для управления ролями (доступно только администратору)

Стек: Python 3.11, Django 5.2, Django REST Framework, PostgreSQL.

---

## Схема базы данных (RBAC)

Основные сущности системы:

**User (Пользователь)**
- full_name — полное имя
- email — уникальный адрес (используется как логин)
- password — хеш пароля
- is_active — флаг активности (для мягкого удаления)
- created_at — дата регистрации

**Role (Роль)**
- name — уникальное название (Admin, Manager, Viewer)
- permissions — связь ManyToMany с Permission

**Permission (Разрешение)**
- codename — уникальный код (view_reports, create_order, delete_user, manage_roles)
- description — описание для человека

**UserSession (Сессия)**
- user — связь с User
- token — UUID-токен
- expires_at — срок действия

Связи между сущностями:
- User ←→ Role (ManyToMany)
- Role ←→ Permission (ManyToMany)

Логика проверки прав:
1. Пользователь аутентифицируется по токену, переданному в заголовке `Authorization: Token <uuid>`
2. View требует определённое разрешение по его `codename` (например, `view_reports`)
3. Система проверяет, есть ли у пользователя роль, у которой есть такое разрешение
4. Если есть — доступ разрешён (200 OK), иначе — 403 Forbidden

---

## Быстрый старт

1. Клонировать репозиторий
   git clone https://github.com/sdmitriyu/test_task_authorization.git
   cd authorization

2. Создать виртуальное окружение и установить зависимости
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt

3. Настроить базу данных PostgreSQL
   Убедитесь, что сервер PostgreSQL запущен.
   Создайте базу данных (имя по умолчанию — auth_db):
   CREATE DATABASE auth_db;

   Параметры подключения можно изменить в файле authorization/settings.py (блок DATABASES).

4. Применить миграции
   python manage.py migrate

   После выполнения миграций автоматически создадутся:
   - Четыре разрешения: view_reports, create_order, delete_user, manage_roles
   - Три роли: Admin, Manager, Viewer
   - Три тестовых пользователя (см. ниже)

5. Запустить сервер
   python manage.py runserver

   Приложение будет доступно по адресу: http://127.0.0.1:8000/api/

---

## Тестовые пользователи

**Администратор (все права)**
- Email: admin@test.com
- Пароль: admin123
- Фиксированный токен для тестов: aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee

**Менеджер (просмотр отчётов, создание заказов)**
- Email: manager@test.com
- Пароль: manager123

**Зритель (только просмотр отчётов)**
- Email: viewer@test.com
- Пароль: viewer123

---

## API Endpoints

**Аутентификация**

`POST /api/register/`
- Назначение: регистрация нового пользователя
- Тело запроса: { "full_name": "Имя Фамилия", "email": "user@mail.com", "password": "secret" }
- Ответ (201 Created): { "message": "Регистрация успешна", "user_id": 1 }
- Доступ: открыт

`POST /api/login/`
- Назначение: вход в систему, получение токена
- Тело запроса: { "email": "user@mail.com", "password": "secret" }
- Ответ (200 OK): { "token": "uuid", "expires_at": "дата", "user": { ... } }
- Доступ: открыт

`POST /api/logout/`
- Назначение: выход из системы (удаление текущей сессии)
- Заголовок: Authorization: Token <uuid>
- Ответ (200 OK): { "message": "Пользователь ... вышел из системы" }
- Доступ: только с токеном

`POST /api/soft-delete/`
- Назначение: деактивация своего аккаунта
- Заголовок: Authorization: Token <uuid>
- Ответ (200 OK): { "message": "Аккаунт ... деактивирован" }
- Примечание: удаляет все активные сессии пользователя

**Mock-ресурсы (проверка прав)**

`GET /api/reports/`
- Требуемое разрешение: view_reports
- Ответ (200 OK): { "reports": [ ... ] }
- Доступ: Viewer, Manager, Admin

`POST /api/orders/`
- Требуемое разрешение: create_order
- Ответ (200 OK): { "status": "Заказ создан (заглушка)", "order_id": 12345 }
- Доступ: Manager, Admin

`DELETE /api/admin/users/<id>/`
- Требуемое разрешение: delete_user
- Ответ (200 OK): { "status": "Пользователь с id ... удалён (заглушка)" }
- Доступ: только Admin

**Пример запроса с токеном через curl**

curl -X GET http://127.0.0.1:8000/api/reports/ \
     -H "Authorization: Token aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"

---

## Структура проекта
authorization/ # папка проекта Django
├── authentication.py # кастомная TokenAuthentication
├── permissions.py # функция has_permission и класс HasPermission
├── settings.py
├── urls.py
│
myapp/ # основное приложение
├── models.py # модели User, Role, Permission, UserSession
├── views.py # RegisterView, LoginView, LogoutView, SoftDeleteView, ReportsView, CreateOrderView, AdminDeleteUserView
├── urls.py
├── migrations/ # миграции, включая 0003_create_initial_roles с тестовыми данными
│
requirements.txt
README.md


## Примечания по реализации

- **Аутентификация:** полностью кастомная. Используется модель UserSession с UUID-токеном. Встроенная система django.contrib.auth не задействована.
- **Хеширование паролей:** встроенные функции Django make_password и check_password.
- **Права доступа:** кастомный класс HasPermission, который через ORM проверяет наличие нужного разрешения у ролей пользователя.
- **Мягкое удаление:** установка флага is_active=False и удаление всех сессий пользователя из UserSession.

---

## Автор

Дмитрий Соловьёв
- Telegram: @Dmitriy_hrist_muz
- GitHub: https://github.com/sdmitriyu/test_task_Authorization


P.S. Хочу быть честным: это моё первое серьёзное тестовое задание с кастомной 
аутентификацией, авторизацией, ролями, разрешениями. В процессе я активно 
использовал ИИ (DeepSeek) как инструмент для обучения и уточнения деталей, 
но не для слепого копирования. Мне важно понимать, как всё работает под капотом — 
это мой принцип с детства (вспоминается, как я ребёнком разобрал будильник, чтоб понять, как он работает, а потом не смог собрать обратно и спрятал, боясь наказания родителей). 
Именно поэтому я в разное время освоил профессии электрика, ремонтника б/т и прочее, сварщика-любителя 
видеомонтажёра и профессионального музыканта. 

Сейчас я Python-разработчик с дипломом, и у меня есть сильная мотивация 
расти дальше: нужно подлатать ветхий дом, купить нормальную технику для 
работы и, главное, обеспечить будущее моей пятилетней дочке. Так что лениться 
мне некогда. 

С нетерпением жду вашего ответа и в будущем надеюсь на плодотворное сотрудничество.
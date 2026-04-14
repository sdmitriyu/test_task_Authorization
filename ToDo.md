📋 Чек-лист: Тестовое задание Effective Mobile

🔷 Этап 0. Подготовка проекта

- [x] Убедиться, что в settings.py приложение myapp добавлено в INSTALLED_APPS

  

- [x] Убедиться, что в settings.py установлен rest_framework в INSTALLED_APPS

  

- [x] Убедиться, что база данных PostgreSQL настроена в settings.py (или пока SQLite для разработки)

  

- [x] Установить библиотеки (если не установлены):

  

bash

- [x] pip install djangorestframework psycopg2-binary

🔷 Этап 1. Модели базы данных (myapp/models.py)

1.1 Модель User

- [x] Поле full_name — CharField(max_length=100)

  

- [x] Поле email — EmailField(unique=True)

  

- [x] Поле password — CharField(max_length=255)

  

- [x] Поле is_active — BooleanField(default=True)

  

- [x] Поле created_at — DateTimeField(auto_now_add=True)

  

- [x] Метод __str__() возвращает email

  

- [x] Метод set_password(raw_password) — хеширует через make_password()

  

- [x] Метод check_password(raw_password) — проверяет через check_password()

  

1.2 Модель UserSession

- [x] Поле user — ForeignKey(User, on_delete=models.CASCADE)

  

- [x] Поле token — UUIDField(default=uuid.uuid4, unique=True)

  
  

- [x] Поле created_at — DateTimeField(auto_now_add=True)

- [x] Поле expires_at — DateTimeField()

  

- [x] Метод __str__() возвращает строку с email и токеном

  

- [x] Метод is_valid() — проверяет, что expires_at > now() и user.is_active == True

  

1.3 Миграции

- [ ] Выполнить python manage.py makemigrations myapp

  

- [ ] Выполнить python manage.py migrate

  

- [ ] Проверить через БД-клиент, что таблицы создались

  

🔷 Этап 2. Система прав доступа — модели (myapp/models.py)

2.1 Модель Permission (разрешения)

- [x] Поле codename — CharField(max_length=100, unique=True) (например: view_reports, edit_orders, delete_user)

  

- [x] Поле description — CharField(max_length=255)

  

- [x] Метод __str__() возвращает codename

  

2.2 Модель Role (роли)

- [x] Поле name — CharField(max_length=50, unique=True) (например: Admin, Manager, Viewer)

  

- [x] Поле permissions — ManyToManyField(Permission)

  

- [x] Метод __str__() возвращает name

  

2.3 Связь User с Role

- [x] Добавить в модель User поле roles — ManyToManyField(Role, blank=True)

  

2.4 Миграции для прав

- [ ] Выполнить python manage.py makemigrations myapp

  

- [ ] Выполнить python manage.py migrate

  

🔷 Этап 3. Начальные данные (фикстуры / миграция данных)

- [ ] Создать разрешения: view_reports, create_order, delete_user, manage_roles

  

- [ ] Создать роль Admin и выдать ей все разрешения

  

- [ ] Создать роль Manager и выдать view_reports, create_order

  

- [ ] Создать роль Viewer и выдать view_reports

  

- [ ] Создать тестового пользователя admin@test.com с ролью Admin

- [ ] 

- [ ] Как сделать: либо через админку Django, либо через миграцию данных, либо через кастомную команду python manage.py seed_data.

  

🔷 Этап 4. Аутентификация (своя, не Django-встроенная)

4.1 Кастомный класс аутентификации (myapp/authentication.py)

- [ ] Создать файл myapp/authentication.py

  

- [ ] Класс TokenAuthentication(authentication.BaseAuthentication)

  

- [ ] Метод authenticate(self, request):

  

- [ ] Достаёт заголовок Authorization

  

- [ ] Проверяет формат Token <uuid>

  
- [ ] Ищет UserSession по токену

  

- [ ] Проверяет is_valid()

  

- [ ] Возвращает (user, session) или None

  

- [ ] Если токен невалидный — райзит AuthenticationFailed

  

4.2 Настройка DRF (settings.py)

- [ ] В REST_FRAMEWORK указать:

  

python

'DEFAULT_AUTHENTICATION_CLASSES': [

    'myapp.authentication.TokenAuthentication',

],

'DEFAULT_PERMISSION_CLASSES': [

    'rest_framework.permissions.IsAuthenticated',

],

🔷 Этап 5. API аутентификации (myapp/views.py + myapp/urls.py)

5.1 Регистрация (RegisterView)

POST /api/register/

  

- [x] Принимает full_name, email, password

  

- [x] Проверяет, что все поля пришли

  

- [x] Проверяет, что email не занят

  

- [x] Создаёт пользователя через user.set_password(password)

  

- [x] Возвращает 201 Created с user_id

  

5.2 Логин (LoginView)

POST /api/login/

  

- [x] Принимает email, password

  

- [x] Ищет пользователя по email и is_active=True

  

- [x] Проверяет пароль через user.check_password(password)

  

- [x] Создаёт UserSession с expires_at = now() + timedelta(days=7)

  

- [x] Возвращает 200 OK с token и expires_at

  

5.3 Логаут (LogoutView)

POST /api/logout/

  

- [x] Требует аутентификации (токен в заголовке)

  

- [x] Удаляет текущую сессию (request.auth)

  

- [x] Возвращает 200 OK с сообщением

  

5.4 Мягкое удаление пользователя (DeleteAccountView)

POST /api/delete-account/ или DELETE /api/me/

  

- [ ] Требует аутентификации

  

- [ ] Устанавливает request.user.is_active = False

  

- [ ] Удаляет все сессии пользователя
 
  

- [ ] Возвращает 200 OK

  

🔷 Этап 6. Проверка прав доступа (myapp/permissions.py)

- [x] Создать файл myapp/permissions.py

  

- [x] Функция has_permission(user, codename):

  

- [x] Если у пользователя нет ролей → False

  

- [x] Проверяет, есть ли codename среди разрешений ролей пользователя

  

- [x] Возвращает True / False

  

- [x] Кастомный класс HasPermission(permissions.BasePermission):

  

- [x] Принимает codename при создании

  

- [x] В has_permission(self, request, view) вызывает has_permission(request.user, codename)

  

🔷 Этап 7. Mock-бизнес-объекты (myapp/views.py)

7.1 Просмотр отчётов

GET /api/reports/

  

- [ ] Permission: HasPermission('view_reports')

  

- [ ] Возвращает {"reports": ["Отчёт по продажам", "Отчёт по остаткам"]}

  

7.2 Создание заказа

POST /api/orders/

  

- [ ] Permission: HasPermission('create_order')

  

- [ ] Возвращает {"status": "Заказ создан (заглушка)"}

  

7.3 Удаление пользователя (админский метод)

- [ ] DELETE /api/admin/users/<int:user_id>/

  

- [ ] Permission: HasPermission('delete_user')

  

- [ ] Возвращает {"status": f"Пользователь {user_id} удалён"}

  

🔷 Этап 8. API управления ролями (админка) (myapp/views.py)

- [ ] GET /api/roles/ — список ролей

  

- [ ] POST /api/roles/ — создать роль

  

- [ ] GET /api/roles/<id>/ — детали роли с разрешениями

  

- [ ] PUT /api/roles/<id>/ — обновить роль

  

- [ ] DELETE /api/roles/<id>/ — удалить роль

  

- [ ] GET /api/permissions/ — список всех разрешений

  

- [ ] Permission для всех этих методов: HasPermission('manage_roles')

  

🔷 Этап 9. Тестирование в Postman

- [ ] Регистрация нового пользователя → 201

  

- [ ] Регистрация с существующим email → 400

  

- [ ] Логин с правильным паролем → 200 + токен

  

- [ ] Логин с неправильным паролем → 401

  

- [ ] Запрос к /api/reports/ без токена → 401

  

- [ ] Запрос к /api/reports/ с токеном Viewer → 200

  

- [ ] Запрос к /api/orders/ с токеном Viewer → 403

  

- [ ] Запрос к /api/orders/ с токеном Manager → 200

  

- [ ] Логаут → 200

  

- [ ] Запрос после логаута → 401

  

- [ ] Мягкое удаление → 200, последующий логин → 401

  

🔷 Этап 10. Документация (README.md)

- [ ] Краткое описание проекта

  

- [ ] Схема БД (текстом или mermaid-диаграммой)

  

- [ ] Описание системы прав:

  

- [ ] Какие таблицы отвечают за права

  

- [ ] Как происходит проверка

  

- [ ] Инструкция по запуску:

  

bash

git clone ...

python -m venv .venv

pip install -r requirements.txt

python manage.py migrate

python manage.py runserver

Примеры API-запросов (curl или Postman)

  

🔷 Этап 11. Финальная проверка

- [ ] Убедиться, что не используется django.contrib.auth.models.User

  

- [ ] Убедиться, что не используется встроенная система прав Django (Permission, Group)

  

- [ ] Убедиться, что не используется simplejwt или другие готовые JWT-библиотеки

  

- [ ] Убедиться, что код залит на GitHub

  

- [ ] Убедиться, что в репозитории есть requirements.txt (pip freeze > requirements.txt)

  

- [ ] Убедиться, что секретный ключ (SECRET_KEY) вынесен в переменные окружения или .env

  

📊 Сводка по времени (примерная)

Этап    Время

Подготовка проекта  30 мин

Модели User + UserSession   1 час

Модели Permission + Role    1 час

Начальные данные    30 мин

Аутентификация (TokenAuthentication)    1 час

API регистрации и логина    2 часа

Логаут + мягкое удаление    1 час

Permissions (проверка прав) 1.5 часа

Mock-ресурсы    1 час

API управления ролями   2 часа

Тестирование в Postman  1.5 часа

README  1 час

Итого   ~14 часов

Дима, иди по чек-листу шаг за шагом. На каждом этапе, если застрял — пиши, какой пункт и что именно не получается. Я помогу разобраться, но код будешь писать ты сам 💪
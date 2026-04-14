from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import User, UserSession
from datetime import timedelta
from django.utils import timezone
from authorization.permissions import HasPermission


class RegisterView(APIView):
    """
    Регистрация нового пользователя.
    Доступна без аутентификации.
    """
    # Отключаем аутентификацию и проверку прав — сюда может стучаться кто угодно
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        # 1. Достаём данные из тела запроса
        full_name = request.data.get('full_name')
        email = request.data.get('email')
        password = request.data.get('password')

        # 2. Проверяем, что все поля пришли
        if not full_name or not email or not password:
            return Response(
                {'error': 'Поля full_name, email и password обязательны'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 3. Проверяем, нет ли уже пользователя с таким email
        if User.objects.filter(email=email).exists():
            return Response(
                {'error': 'Пользователь с таким email уже зарегистрирован'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 4. Создаём пользователя
        user = User(
            full_name=full_name,
            email=email,
        )
        user.set_password(password)  # Хешируем пароль
        user.save()                  # Сохраняем в БД

        # 5. Возвращаем успешный ответ
        return Response(
            {
                'message': 'Регистрация успешна',
                'user_id': user.id,
                'email': user.email,
            },
            status=status.HTTP_201_CREATED
        )
    

class LoginView(APIView):
    """
    Вход в систему.
    Возвращает токен для последующих запросов.
    """
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        # 1. Проверяем, что поля пришли
        if not email or not password:
            return Response(
                {'error': 'Поля email и password обязательны'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. Ищем пользователя по email (только активных)
        try:
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            return Response(
                {'error': 'Неверный email или пароль'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # 3. Проверяем пароль
        if not user.check_password(password):
            return Response(
                {'error': 'Неверный email или пароль'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # 4. Создаём сессию (токен)
        session = UserSession.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(days=7)
        )

        # 5. Возвращаем токен
        return Response({
            'token': str(session.token),
            'expires_at': session.expires_at.isoformat(),
            'user': {
                'id': user.id,
                'full_name': user.full_name,
                'email': user.email,
            }
        }, status=status.HTTP_200_OK)
    

class LogoutView(APIView):
    """
    Выход из системы.
    Удаляет текущую сессию. Требует аутентификации.
    """
    def post(self, request):
        if request.auth:
            request.auth.delete()
            return Response(
                {'message': f'Пользователь {request.user.full_name} вышел из системы'},
                status=status.HTTP_200_OK
            )
        return Response(
            {'error': 'Сессия не найдена'},
            status=status.HTTP_400_BAD_REQUEST
        )
    

class SoftDeleteView(APIView):
    """
    Мягкое удаление своего аккаунта.
    Деактивирует пользователя и удаляет все его сессии.
    """
    def post(self, request):
        user = request.user
        
        # Деактивируем
        user.is_active = False
        user.save()
        
        # Удаляем все сессии
        UserSession.objects.filter(user=user).delete()
        
        return Response(
            {'message': f'Аккаунт {user.email} деактивирован'},
            status=status.HTTP_200_OK
        )
    

class ReportsView(APIView):
    """
    Просмотр отчётов.
    Требует разрешение 'view_reports'.
    """
    permission_classes = [HasPermission('view_reports')]

    def get(self, request):
        reports = [
            {"id": 1, "name": "Отчёт по продажам за март", "value": 150000},
            {"id": 2, "name": "Отчёт по остаткам на складе", "value": 4230},
            {"id": 3, "name": "Отчёт по новым клиентам", "value": 87},
        ]
        return Response({"reports": reports}, status=status.HTTP_200_OK)


class CreateOrderView(APIView):
    """
    Создание заказа (заглушка).
    Требует разрешение 'create_order'.
    """
    permission_classes = [HasPermission('create_order')]

    def post(self, request):
        # В реальном приложении здесь была бы логика создания заказа
        return Response(
            {"status": "Заказ создан (заглушка)", "order_id": 12345},
            status=status.HTTP_200_OK
        )


class AdminDeleteUserView(APIView):
    """
    Удаление пользователя (заглушка).
    Требует разрешение 'delete_user'.
    """
    permission_classes = [HasPermission('delete_user')]

    def delete(self, request, user_id):
        # В реальном приложении здесь было бы удаление пользователя
        return Response(
            {"status": f"Пользователь с id {user_id} удалён (заглушка)"},
            status=status.HTTP_200_OK
        )
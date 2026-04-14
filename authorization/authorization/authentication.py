from rest_framework import authentication, exceptions
from myapp.models import UserSession

class TokenAuthentication(authentication.BaseAuthentication):
    """
    Кастомная аутентификация по токену.
    Ожидает заголовок: Authorization: Token <uuid>
    """
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return None  # Без токена — аноним, пусть permission-классы решают
        
        try:
            # Формат: "Token a8098c1a-f86e-11da-bd1a-00112444be1e"
            prefix, token = auth_header.split(' ')
            if prefix.lower() != 'token':
                raise exceptions.AuthenticationFailed('Неверный префикс. Ожидается "Token"')
        except ValueError:
            raise exceptions.AuthenticationFailed('Неверный формат заголовка Authorization')
        
        try:
            session = UserSession.objects.select_related('user').get(token=token)
        except UserSession.DoesNotExist:
            raise exceptions.AuthenticationFailed('Токен не найден')
        
        if not session.is_valid():
            raise exceptions.AuthenticationFailed('Токен истёк или пользователь неактивен')
        
        return (session.user, session)
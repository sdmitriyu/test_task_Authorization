from django.urls import path
from .views import RegisterView, LoginView, LogoutView, SoftDeleteView, ReportsView, CreateOrderView, AdminDeleteUserView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('soft-delete/', SoftDeleteView.as_view(), name='soft-delete'),
    path('reports/', ReportsView.as_view(), name='reports'),
    path('orders/', CreateOrderView.as_view(), name='create-order'),
    path('admin/users/<int:user_id>/', AdminDeleteUserView.as_view(), name='admin-delete-user'),
    path('reports/', ReportsView.as_view(), name='reports'),
    path('orders/', CreateOrderView.as_view(), name='create-order'),
    path('admin/users/<int:user_id>/', AdminDeleteUserView.as_view(), name='admin-delete-user'),
]
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views, admin_views

urlpatterns = [
    path('', views.dashboard_redirect, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html',
                                                redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard_redirect, name='dashboard'),
    # path('trainer/', views.trainer_dashboard, name='trainer_dashboard'),
    # path('student/', views.student_dashboard, name='student_dashboard'),

    # Admin module
    path('manage/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('manage/<str:role>/', admin_views.user_list, name='user_list'),
    path('manage/<str:role>/add/', admin_views.user_add, name='user_add'),
    path('manage/<str:role>/<int:pk>/edit/', admin_views.user_edit, name='user_edit'),
    path('manage/<str:role>/<int:pk>/delete/', admin_views.user_delete, name='user_delete'),
]
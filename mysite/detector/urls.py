from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login, name='login'), 
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('profile/', views.view_profile, name='view_profile'),
    path('history/', views.user_history, name='user_history'),
    path('home/', views.user_home, name='user_home'),  # ✅ Make sure this exists
    path('user_complaint/', views.user_complaint, name='user_complaint'),
    path('detection/', views.index, name='index'), 



    # Admin URLs
    path('admin_login/', views.admin_login, name='admin_login'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    #path('admin_complaints/', views.admin_complaint_list, name='admin_complaint_list'),
    path('view_users/', views.view_users, name='view_users'),
    path('view_user_history/<int:user_id>/', views.view_user_history, name='view_user_history'),
    path('logout/', views.logout_view, name='logout'),
    path('view_user_complaints/<int:user_id>/', views.view_user_complaints, name='view_user_complaints'),
    path('homes/', views.custom_home, name='custom_home'),  # home page
    




    # More URLs (like complaints) will be added later
]

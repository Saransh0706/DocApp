from django.urls import path

from . import views


urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('appointments/', views.book_appointment, name='appointments'),
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('doctor/appointments/<int:appointment_id>/accept/', views.accept_appointment, name='accept_appointment'),
    path('doctor/appointments/<int:appointment_id>/reject/', views.reject_appointment, name='reject_appointment'),
]


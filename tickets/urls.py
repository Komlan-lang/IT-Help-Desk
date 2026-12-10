from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('tickets/new/', views.ticket_create, name='ticket_create'),
    path('tickets/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('tickets/<int:pk>/edit/', views.ticket_edit, name='ticket_edit'),
    path('technician/', views.tech_dashboard, name='tech_dashboard'),
    path('technician/tickets/<int:pk>/', views.tech_ticket_detail, name='tech_ticket_detail'),
    path('profile/', views.profile_edit, name='profile_edit'),
    path('profile/<int:pk>/', views.profile_view, name='profile_view'),
]
from django.urls import path
from . import views

urlpatterns = [
    path('auth/register/',           views.RegisterAPIView.as_view(),         name='api-register'),
    path('auth/me/',                 views.me,                                name='api-me'),
    path('auth/profile/',            views.ProfileAPIView.as_view(),          name='api-profile'),
    path('notifications/',           views.NotificationListAPIView.as_view(), name='api-notifications'),
    path('notifications/mark-read/', views.mark_notifications_read,           name='api-notifs-read'),
]

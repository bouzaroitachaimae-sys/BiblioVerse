from django.urls import path
from . import views

urlpatterns = [
    path('',                              views.mes_emprunts,        name='mes_emprunts'),
    path('emprunter/<int:book_pk>/',      views.emprunter,           name='emprunter'),
    path('<int:pk>/retourner/',           views.retourner,           name='retourner'),
    path('reserver/<int:book_pk>/',       views.reserver,            name='reserver'),
    path('reservation/<int:pk>/annuler/', views.annuler_reservation, name='annuler_reservation'),
    path('administration/',               views.admin_emprunts,      name='admin_emprunts'),
]

from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('connexion/',                      views.connexion,                  name='connexion'),
    path('inscription/',                    views.inscription,                name='inscription'),
    path('deconnexion/',                    views.deconnexion,                name='deconnexion'),
    # Password reset
    path('mot-de-passe-oublie/',            views.mot_de_passe_oublie,        name='mot_de_passe_oublie'),
    path('reinitialiser/<str:token>/',      views.reinitialiser_mot_de_passe, name='reinitialiser_mdp'),
    # Profile
    path('profil/',                         views.mon_profil,                 name='mon_profil'),
    path('utilisateurs/',                   views.liste_utilisateurs,         name='liste_utilisateurs'),
    path('utilisateurs/<int:pk>/',          views.profil_utilisateur,         name='profil_utilisateur'),
    # Notifications
    path('notifications/',                  views.notifications_view,         name='notifications'),
    path('notifications/<int:pk>/',         views.detail_notification,        name='detail_notification'),
    path('notifications/json/',             views.notifications_json,         name='notifications_json'),
    path('notifications/<int:pk>/lu/',      views.mark_one_read,              name='mark_one_read'),
    path('notifications/tout-lu/',          views.mark_all_read,              name='mark_all_read'),
]

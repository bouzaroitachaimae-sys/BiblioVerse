from django.urls import path
from accounts.views import tableau_de_bord
from . import views

urlpatterns = [
    path('',                                  views.accueil,          name='accueil'),
    path('tableau-de-bord/',                  tableau_de_bord,        name='dashboard'),
    path('catalogue/',                        views.catalogue,        name='catalogue'),
    path('catalogue/<int:pk>/',               views.detail_livre,     name='detail_livre'),
    path('catalogue/ajouter/',                views.ajouter_livre,    name='ajouter_livre'),
    path('catalogue/<int:pk>/modifier/',      views.modifier_livre,   name='modifier_livre'),
    path('catalogue/<int:pk>/supprimer/',     views.supprimer_livre,  name='supprimer_livre'),
    path('catalogue/api/chatbot/',            views.chatbot_api,      name='chatbot_api'),
    path('review/<int:pk>/modifier/',  views.modifier_review,  name='modifier_review'),
    path('review/<int:pk>/supprimer/', views.supprimer_review, name='supprimer_review'),
]
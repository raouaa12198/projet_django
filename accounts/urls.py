from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('inscription-donneur/', views.inscription_donneur, name='inscription_donneur'),
    path('inscription-hopital/', views.inscription_hopital, name='inscription_hopital'),
    path('connexion/', views.connexion, name='connexion'),
    path('deconnexion/', views.deconnexion, name='deconnexion'),
    path('profil/', views.profil, name='profil'),
    path('profil/modifier/', views.modifier_profil, name='modifier_profil'),
    path('desactiver-compte/', views.desactiver_compte, name='desactiver_compte'),
    path('badges/', views.badges, name='badges'),
]
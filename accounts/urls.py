from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('inscription/donneur/', views.inscription_donneur, name='inscription_donneur'),
    path('inscription/hopital/', views.inscription_hopital, name='inscription_hopital'),
    path('inscription/patient/', views.inscription_patient, name='inscription_patient'),
    path('connexion/', views.connexion, name='connexion'),
    path('deconnexion/', views.deconnexion, name='deconnexion'),
    path('profil/', views.profil, name='profil'),
    path('profil/modifier/', views.modifier_profil, name='modifier_profil'),
    path('profil/completer/', views.completer_profil, name='completer_profil'),
    path('desactiver-compte/', views.desactiver_compte, name='desactiver_compte'),
    path('completer-profil/', views.completer_profil, name='completer_profil'),
    path('nouvelle-demande-patient/', views.nouvelle_demande_patient, name='nouvelle_demande_patient'),
    path('badges/', views.badges, name='badges'),
]
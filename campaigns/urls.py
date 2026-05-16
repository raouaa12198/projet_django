from django.urls import path
from . import views

app_name = 'campaigns'

urlpatterns = [
    path('liste/', views.liste_campagnes, name='liste_campagnes'),
    path('inscrire/<int:creneau_id>/', views.s_inscrire, name='s_inscrire'),
    path('mes-inscriptions/', views.mes_inscriptions, name='mes_inscriptions'),
    path('annuler/<int:inscription_id>/', views.annuler_inscription, name='annuler_inscription'),
]
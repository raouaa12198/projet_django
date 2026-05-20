from django.urls import path
from . import views

app_name = 'donors'

urlpatterns = [
    path('mes-dons/', views.mes_dons, name='mes_dons'),
    path('enregistrer-don/', views.enregistrer_don, name='enregistrer_don'),
    path('repondre-appel/<int:demande_id>/', views.repondre_appel, name='repondre_appel'),
    path('mes-reponses/', views.mes_reponses, name='mes_reponses'),
    path('besoins-patients/', views.besoins_patients, name='besoins_patients'),
    path('compatibilite/', views.tableau_compatibilite, name='tableau_compatibilite'),
]
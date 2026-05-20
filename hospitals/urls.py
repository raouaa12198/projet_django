from django.urls import path
from . import views

app_name = 'hospitals'

urlpatterns = [
    path('demandes/', views.mes_demandes, name='mes_demandes'),
    path('demandes/nouvelle/', views.nouvelle_demande, name='nouvelle_demande'),
    path('demandes/modifier/<int:demande_id>/', views.modifier_demande, name='modifier_demande'),
    path('demandes/cloturer/<int:demande_id>/', views.cloturer_demande, name='cloturer_demande'),
    path('demandes/reponses/<int:demande_id>/', views.voir_reponses, name='voir_reponses'),
    path('campagnes/', views.mes_campagnes, name='mes_campagnes'),
    path('campagnes/nouvelle/', views.nouvelle_campagne, name='nouvelle_campagne'),
    path('campagnes/creneaux/<int:campagne_id>/', views.gerer_creneaux, name='gerer_creneaux'),
    path('inventaire/', views.inventaire, name='inventaire'),
    path('patients/', views.mes_patients, name='mes_patients'),
    path('patients/cloturer/<int:patient_id>/', views.cloturer_patient, name='cloturer_patient'),
    path('historique-donneurs/', views.donneurs_historique, name='donneurs_historique'),
]
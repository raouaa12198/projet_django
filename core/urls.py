from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('tableau-de-bord/', views.tableau_de_bord, name='tableau_de_bord'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/valider-hopital/<int:hospital_id>/', views.valider_hopital, name='valider_hopital'),
    path('admin/supprimer-donneur/<int:donor_id>/', views.supprimer_donneur, name='supprimer_donneur'),
    path('admin/supprimer-hopital/<int:hospital_id>/', views.supprimer_hopital, name='supprimer_hopital'),
    path('admin/exporter-donneurs/', views.exporter_donneurs_csv, name='exporter_donneurs'),
]
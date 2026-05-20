from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from accounts.models import Donor, Hospital, Profile
from hospitals.models import DemandeUrgente
from donors.models import Don
from django.db.models import Count
import csv

def accueil(request):
    demandes_actives_count = DemandeUrgente.objects.filter(statut='active').count()
    donneurs_actifs = Donor.objects.filter(actif=True).count()
    dons_total = Don.objects.filter(statut='valide').count()
    
    # Filtering urgencies based on compatibility if user is a donor
    if request.user.is_authenticated and hasattr(request.user, 'profile') and request.user.profile.role == 'donor':
        donor = Donor.objects.filter(user=request.user).first()
        if donor:
            urgences = DemandeUrgente.objects.filter(statut='active', groupe_sanguin=donor.groupe_sanguin).order_by('-date_creation')[:5]
        else:
            urgences = DemandeUrgente.objects.filter(statut='active').order_by('-date_creation')[:5]
    else:
        urgences = DemandeUrgente.objects.filter(statut='active').order_by('-date_creation')[:5]
    
    context = {
        'demandes_actives': demandes_actives_count,
        'donneurs_actifs': donneurs_actifs,
        'dons_total': dons_total,
        'urgences': urgences,
    }
    return render(request, 'core/accueil.html', context)

@login_required
def tableau_de_bord(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        # Create profile if missing (happens for superusers created via CLI)
        role = 'admin' if request.user.is_superuser else 'donor'
        profile = Profile.objects.create(user=request.user, role=role)
    
    if profile.role == 'donor':
        if Donor.objects.filter(user=request.user).exists():
            return redirect('donors:mes_dons')
        else:
            messages.warning(request, "Veuillez compléter votre profil donneur.")
            return redirect('accounts:profil')
    elif profile.role == 'hospital':
        if Hospital.objects.filter(user=request.user).exists():
            return redirect('hospitals:mes_demandes')
        else:
            messages.warning(request, "Veuillez compléter votre profil hôpital.")
            return redirect('accounts:profil')
    elif profile.role == 'admin':
        return redirect('core:admin_dashboard')
    elif profile.role == 'patient':
        return redirect('accounts:profil')
    return redirect('core:accueil')

@staff_member_required
def admin_dashboard(request):
    total_donneurs = Donor.objects.count()
    total_hopitaux = Hospital.objects.count()
    hopitaux_en_attente = Hospital.objects.filter(valide=False).count()
    total_dons = Don.objects.filter(statut='valide').count()
    demandes_actives = DemandeUrgente.objects.filter(statut='active').count()
    demandes_par_groupe = DemandeUrgente.objects.filter(statut='active').values('groupe_sanguin').annotate(total=Count('id'))
    donneurs_recents = Donor.objects.all().order_by('-user__date_joined')[:10]
    hopitaux_attente = Hospital.objects.filter(valide=False)
    demandes_recentes = DemandeUrgente.objects.filter(statut='active').order_by('-date_creation')[:10]
    
    context = {
        'total_donneurs': total_donneurs, 'total_hopitaux': total_hopitaux,
        'hopitaux_en_attente': hopitaux_en_attente, 'total_dons': total_dons,
        'demandes_actives': demandes_actives, 'demandes_par_groupe': demandes_par_groupe,
        'donneurs_recents': donneurs_recents, 'hopitaux_attente': hopitaux_attente,
        'demandes_recentes': demandes_recentes,
    }
    return render(request, 'core/admin_dashboard.html', context)

@staff_member_required
def valider_hopital(request, hospital_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    hospital.valide = True
    hospital.save()
    messages.success(request, f"L'hôpital {hospital.nom} a été validé.")
    return redirect('core:admin_dashboard')

@staff_member_required
def supprimer_donneur(request, donor_id):
    donor = get_object_or_404(Donor, id=donor_id)
    nom = donor.user.get_full_name()
    donor.user.delete()
    messages.success(request, f"Le donneur {nom} a été supprimé.")
    return redirect('core:admin_dashboard')

@staff_member_required
def supprimer_hopital(request, hospital_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    nom = hospital.nom
    hospital.user.delete()
    messages.success(request, f"L'hôpital {nom} a été supprimé.")
    return redirect('core:admin_dashboard')

@staff_member_required
def exporter_donneurs_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="donneurs.csv"'
    writer = csv.writer(response)
    writer.writerow(['Nom', 'Prénom', 'Email', 'Groupe Sanguin', 'Sexe', 'Ville', 'Date naissance', 'Statut'])
    for donor in Donor.objects.all():
        writer.writerow([
            donor.user.last_name, donor.user.first_name, donor.user.email,
            donor.groupe_sanguin, 'Homme' if donor.sexe == 'H' else 'Femme',
            donor.ville, donor.date_naissance, 'Actif' if donor.actif else 'Inactif'
        ])
    return response
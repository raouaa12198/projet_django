from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from accounts.models import Hospital, Profile, Donor
from .models import DemandeUrgente, ReponseAppel, BloodInventory, PatientBesoin
from donors.models import Don
from campaigns.models import Campagne, Creneau

@login_required
def donneurs_historique(request):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    historique_dons = Don.objects.filter(hospital=hospital).order_by('-date_don')
    
    return render(request, 'hospitals/donneurs_historique.html', {
        'hospital': hospital, 
        'historique_dons': historique_dons
    })

@login_required
def inventaire(request):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    inventory = BloodInventory.objects.filter(hospital=hospital)
    
    if request.method == 'POST':
        group = request.POST.get('groupe_sanguin')
        quantity = request.POST.get('quantite')
        item = get_object_or_404(BloodInventory, hospital=hospital, groupe_sanguin=group)
        item.quantite = quantity
        item.save()
        messages.success(request, f'Stock mis à jour pour {group}.')
        return redirect('hospitals:inventaire')
        
    return render(request, 'hospitals/inventaire.html', {'hospital': hospital, 'inventory': inventory})

@login_required
def mes_demandes(request):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    if not hospital.valide:
        messages.warning(request, 'Compte en attente de validation.')
    
    demandes = DemandeUrgente.objects.filter(hospital=hospital)
    return render(request, 'hospitals/mes_demandes.html', {'hospital': hospital, 'demandes': demandes})

@login_required
def nouvelle_demande(request):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    if not hospital.valide:
        messages.error(request, 'Compte non validé.')
        return redirect('hospitals:mes_demandes')
    
    if request.method == 'POST':
        demande = DemandeUrgente.objects.create(
            hospital=hospital, groupe_sanguin=request.POST.get('groupe_sanguin'),
            quantite=request.POST.get('quantite'), delai=request.POST.get('delai'),
            description=request.POST.get('description'), statut='active'
        )
        messages.success(request, 'Demande publiée.')
        return redirect('hospitals:mes_demandes')
    
    return render(request, 'hospitals/nouvelle_demande.html')

@login_required
def modifier_demande(request, demande_id):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    demande = get_object_or_404(DemandeUrgente, id=demande_id, hospital=hospital)
    
    if request.method == 'POST':
        demande.groupe_sanguin = request.POST.get('groupe_sanguin')
        demande.quantite = request.POST.get('quantite')
        demande.delai = request.POST.get('delai')
        demande.description = request.POST.get('description')
        demande.save()
        messages.success(request, 'Demande modifiée.')
        return redirect('hospitals:mes_demandes')
    
    return render(request, 'hospitals/modifier_demande.html', {'demande': demande})

@login_required
def cloturer_demande(request, demande_id):
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    demande = get_object_or_404(DemandeUrgente, id=demande_id, hospital=hospital)
    demande.statut = 'cloturee'
    demande.save()
    messages.success(request, 'Demande clôturée.')
    return redirect('hospitals:mes_demandes')

@login_required
def voir_reponses(request, demande_id):
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    demande = get_object_or_404(DemandeUrgente, id=demande_id, hospital=hospital)
    reponses = ReponseAppel.objects.filter(demande=demande)
    return render(request, 'hospitals/voir_reponses.html', {'demande': demande, 'reponses': reponses})

@login_required
def mes_campagnes(request):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    campagnes = Campagne.objects.filter(hospital=hospital)
    return render(request, 'hospitals/mes_campagnes.html', {'campagnes': campagnes})

@login_required
def nouvelle_campagne(request):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    
    if request.method == 'POST':
        campagne = Campagne.objects.create(
            hospital=hospital, nom=request.POST.get('nom'), date=request.POST.get('date'),
            lieu=request.POST.get('lieu'), groupes_cibles=request.POST.get('groupes_cibles'),
            capacite_totale=request.POST.get('capacite_totale'), description=request.POST.get('description')
        )
        messages.success(request, 'Campagne créée.')
        return redirect('hospitals:mes_campagnes')
    
    return render(request, 'hospitals/nouvelle_campagne.html')

@login_required
def gerer_creneaux(request, campagne_id):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
    campagne = get_object_or_404(Campagne, id=campagne_id, hospital=hospital)
    creneaux = Creneau.objects.filter(campagne=campagne)
    
    if request.method == 'POST':
        Creneau.objects.create(
            campagne=campagne, heure_debut=request.POST.get('heure_debut'),
            heure_fin=request.POST.get('heure_fin'), capacite_max=request.POST.get('capacite_max'),
            places_restantes=request.POST.get('capacite_max')
        )
        messages.success(request, 'Créneau ajouté.')
        return redirect('hospitals:gerer_creneaux', campagne_id=campagne_id)
    
    return render(request, 'hospitals/gerer_creneaux.html', {'campagne': campagne, 'creneaux': creneaux})

@login_required
def mes_patients(request):
    if request.user.profile.role != 'hospital':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
        
    patients = PatientBesoin.objects.filter(hospital=hospital).order_by('-date_demande')
    
    if request.method == 'POST':
        PatientBesoin.objects.create(
            hospital=hospital,
            nom_patient=request.POST.get('nom_patient'),
            groupe_sanguin=request.POST.get('groupe_sanguin'),
            poches_necessaires=request.POST.get('poches_necessaires'),
            description=request.POST.get('description', '')
        )
        messages.success(request, 'Demande pour patient ajoutée.')
        return redirect('hospitals:mes_patients')
        
    return render(request, 'hospitals/mes_patients.html', {'hospital': hospital, 'patients': patients})

@login_required
def cloturer_patient(request, patient_id):
    try:
        hospital = Hospital.objects.get(user=request.user)
    except Hospital.DoesNotExist:
        messages.error(request, "Profil hôpital introuvable.")
        return redirect('core:tableau_de_bord')
        
    patient = get_object_or_404(PatientBesoin, id=patient_id, hospital=hospital)
    patient.cloture = True
    patient.save()
    messages.success(request, f'Dossier de {patient.nom_patient} clôturé.')
    return redirect('hospitals:mes_patients')
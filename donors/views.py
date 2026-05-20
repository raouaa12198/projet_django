from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import Donor, Hospital, Badge
from hospitals.models import DemandeUrgente, ReponseAppel, PatientBesoin
from .models import Don

@login_required
def mes_dons(request):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Votre profil de donneur n'est pas encore complet.")
        return redirect('core:tableau_de_bord')
        
    dons = Don.objects.filter(donor=donor)
    demandes_compatibles = DemandeUrgente.objects.filter(
        groupe_sanguin=donor.groupe_sanguin, statut='active'
    )
    est_eligible = donor.est_eligible()
    jours_restants = donor.jours_restants()
    
    context = {
        'donor': donor, 'dons': dons, 'demandes_compatibles': demandes_compatibles,
        'est_eligible': est_eligible, 'jours_restants': jours_restants,
    }
    return render(request, 'donors/mes_dons.html', context)

@login_required
def enregistrer_don(request):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Profil donneur introuvable.")
        return redirect('core:tableau_de_bord')
    
    if request.method == 'POST':
        hospital_id = request.POST.get('hospital')
        date_don = request.POST.get('date_don')
        notes = request.POST.get('notes')
        patient_name = request.POST.get('patient_name')
        
        patient_besoin_id = request.POST.get('patient_besoin')
        
        if not donor.est_eligible():
            messages.error(request, 'Vous n\'êtes pas éligible pour donner.')
            return redirect('donors:mes_dons')
        
        hospital = get_object_or_404(Hospital, id=hospital_id)
        
        patient_besoin = None
        if patient_besoin_id:
            patient_besoin = PatientBesoin.objects.filter(id=patient_besoin_id).first()
            if patient_besoin:
                patient_name = patient_besoin.nom_patient
                patient_besoin.poches_recues += 1
                if patient_besoin.poches_recues >= patient_besoin.poches_necessaires:
                    patient_besoin.cloture = True
                patient_besoin.save()
        
        Don.objects.create(
            donor=donor, 
            hospital=hospital, 
            date_don=date_don, 
            notes=notes, 
            patient_name=patient_name,
            patient_besoin=patient_besoin,
            statut='valide'
        )
        donor.derniere_don_date = date_don
        donor.save()
        
        # Award points
        profile = request.user.profile
        profile.points += 10
        profile.save()
        
        # Check for first donation badge
        first_badge = Badge.objects.filter(nom='Donneur Héros').first()
        if first_badge and first_badge not in profile.badges.all():
            profile.badges.add(first_badge)
            messages.info(request, 'Félicitations ! Vous avez débloqué le sticker "Donneur Héros" !')
        
        messages.success(request, 'Don enregistré avec succès ! Merci ! (+10 points)')
        return redirect('donors:mes_dons')
    
    hopitaux = Hospital.objects.filter(valide=True)
    patients = PatientBesoin.objects.filter(cloture=False)
    
    # If a patient ID is passed in URL
    patient_id = request.GET.get('patient_id')
    selected_patient = None
    if patient_id:
        selected_patient = PatientBesoin.objects.filter(id=patient_id).first()

    return render(request, 'donors/enregistrer_don.html', {
        'hopitaux': hopitaux, 
        'patients': patients,
        'selected_patient': selected_patient
    })

@login_required
def besoins_patients(request):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Profil donneur introuvable.")
        return redirect('core:tableau_de_bord')
        
    besoins = PatientBesoin.objects.filter(
        groupe_sanguin=donor.groupe_sanguin, 
        cloture=False
    ).order_by('-date_demande')
    
    return render(request, 'donors/besoins_patients.html', {'besoins': besoins, 'donor': donor})

@login_required
def repondre_appel(request, demande_id):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Profil donneur introuvable.")
        return redirect('core:tableau_de_bord')
    demande = get_object_or_404(DemandeUrgente, id=demande_id, statut='active')
    
    if demande.groupe_sanguin != donor.groupe_sanguin:
        messages.error(request, 'Groupe sanguin non compatible.')
        return redirect('donors:mes_dons')
    
    if not donor.est_eligible():
        messages.error(request, 'Vous n\'êtes pas éligible.')
        return redirect('donors:mes_dons')
    
    if ReponseAppel.objects.filter(demande=demande, donor=donor).exists():
        messages.warning(request, 'Vous avez déjà répondu à cet appel.')
        return redirect('donors:mes_dons')
    
    ReponseAppel.objects.create(demande=demande, donor=donor, statut='confirmee')
    messages.success(request, 'Merci ! Vous avez répondu à cet appel urgent.')
    return redirect('donors:mes_dons')

@login_required
def mes_reponses(request):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Profil donneur introuvable.")
        return redirect('core:tableau_de_bord')
    reponses = ReponseAppel.objects.filter(donor=donor)
    return render(request, 'donors/mes_reponses.html', {'reponses': reponses})

@login_required
def tableau_compatibilite(request):
    compatibilite = {
        'O-': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
        'O+': ['O+', 'A+', 'B+', 'AB+'],
        'A-': ['A-', 'A+', 'AB-', 'AB+'],
        'A+': ['A+', 'AB+'],
        'B-': ['B-', 'B+', 'AB-', 'AB+'],
        'B+': ['B+', 'AB+'],
        'AB-': ['AB-', 'AB+'],
        'AB+': ['AB+'],
    }
    return render(request, 'donors/tableau_compatibilite.html', {'compatibilite': compatibilite})
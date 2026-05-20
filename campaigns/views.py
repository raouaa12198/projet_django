from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from accounts.models import Donor
from .models import Campagne, Creneau, InscriptionCreneau

@login_required
def liste_campagnes(request):
    campagnes = Campagne.objects.filter(date__gte=timezone.now().date()).order_by('date')
    return render(request, 'campaigns/liste_campagnes.html', {'campagnes': campagnes})

@login_required
def s_inscrire(request, creneau_id):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Seuls les donneurs peuvent s\'inscrire.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Profil donneur introuvable.")
        return redirect('core:tableau_de_bord')
    creneau = get_object_or_404(Creneau, id=creneau_id)
    
    if creneau.places_restantes <= 0:
        messages.error(request, 'Ce créneau est complet.')
        return redirect('campaigns:liste_campagnes')
    
    if InscriptionCreneau.objects.filter(creneau=creneau, donor=donor).exists():
        messages.warning(request, 'Vous êtes déjà inscrit.')
        return redirect('campaigns:liste_campagnes')
    
    if not donor.est_eligible():
        messages.error(request, 'Vous n\'êtes pas éligible.')
        return redirect('campaigns:liste_campagnes')
    
    InscriptionCreneau.objects.create(creneau=creneau, donor=donor)
    creneau.places_restantes -= 1
    creneau.save()
    
    messages.success(request, 'Inscription confirmée !')
    return redirect('campaigns:mes_inscriptions')

@login_required
def mes_inscriptions(request):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Profil donneur introuvable.")
        return redirect('core:tableau_de_bord')
    inscriptions = InscriptionCreneau.objects.filter(donor=donor).order_by('-date_inscription')
    return render(request, 'campaigns/mes_inscriptions.html', {'inscriptions': inscriptions})

@login_required
def annuler_inscription(request, inscription_id):
    if request.user.profile.role != 'donor':
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:tableau_de_bord')
    
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        messages.error(request, "Profil donneur introuvable.")
        return redirect('core:tableau_de_bord')
    inscription = get_object_or_404(InscriptionCreneau, id=inscription_id, donor=donor)
    
    creneau = inscription.creneau
    creneau.places_restantes += 1
    creneau.save()
    inscription.delete()
    
    messages.success(request, 'Inscription annulée.')
    return redirect('campaigns:mes_inscriptions')
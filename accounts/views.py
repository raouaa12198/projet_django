from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Profile, Donor, Hospital, Badge
from donors.models import Don
from hospitals.models import DemandeUrgente, ReponseAppel
from campaigns.models import InscriptionCreneau

@login_required
def badges(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=request.user, role='admin' if request.user.is_superuser else 'donor')
    
    all_badges = Badge.objects.all()
    user_badges = profile.badges.all()
    context = {
        'all_badges': all_badges,
        'user_badges': user_badges,
        'points': profile.points
    }
    return render(request, 'accounts/badges.html', context)

def inscription_donneur(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom')
        telephone = request.POST.get('telephone')
        date_naissance = request.POST.get('date_naissance')
        sexe = request.POST.get('sexe')
        groupe_sanguin = request.POST.get('groupe_sanguin')
        ville = request.POST.get('ville')
        adresse = request.POST.get('adresse')
        
        if password != password2:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
            return redirect('accounts:inscription_donneur')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ce nom d\'utilisateur est déjà pris.')
            return redirect('accounts:inscription_donneur')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Cet email est déjà utilisé.')
            return redirect('accounts:inscription_donneur')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = prenom
        user.last_name = nom
        user.save()
        
        profile = Profile.objects.create(
            user=user, role='donor', telephone=telephone, adresse=adresse, ville=ville
        )
        
        donor = Donor.objects.create(
            user=user, groupe_sanguin=groupe_sanguin, sexe=sexe,
            date_naissance=date_naissance, ville=ville, actif=True
        )
        
        login(request, user)
        messages.success(request, f'Bienvenue {prenom} ! Votre compte donneur a été créé.')
        return redirect('core:tableau_de_bord')
    
    return render(request, 'accounts/inscription_donneur.html')

def inscription_hopital(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        nom = request.POST.get('nom')
        telephone = request.POST.get('telephone')
        adresse = request.POST.get('adresse')
        ville = request.POST.get('ville')
        agrement = request.POST.get('agrement')
        
        if password != password2:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
            return redirect('accounts:inscription_hopital')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ce nom d\'utilisateur est déjà pris.')
            return redirect('accounts:inscription_hopital')
        
        if Hospital.objects.filter(agrement=agrement).exists():
            messages.error(request, 'Ce numéro d\'agrément existe déjà.')
            return redirect('accounts:inscription_hopital')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        
        profile = Profile.objects.create(
            user=user, role='hospital', telephone=telephone, adresse=adresse, ville=ville
        )
        
        hospital = Hospital.objects.create(
            user=user, nom=nom, adresse=adresse, ville=ville,
            telephone=telephone, agrement=agrement, valide=False
        )
        
        messages.success(request, 'Compte hôpital créé. En attente de validation par l\'administrateur.')
        return redirect('accounts:connexion')
    
    return render(request, 'accounts/inscription_hopital.html')

def connexion(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} !')
            return redirect('core:tableau_de_bord')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    
    return render(request, 'accounts/connexion.html')

def deconnexion(request):
    logout(request)
    messages.success(request, 'Vous avez été déconnecté.')
    return redirect('core:accueil')

@login_required
def profil(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=request.user, role='admin' if request.user.is_superuser else 'donor')
    
    if profile.role == 'donor':
        donor = Donor.objects.get(user=request.user)
        dons = Don.objects.filter(donor=donor).count()
        reponses = ReponseAppel.objects.filter(donor=donor).count()
        inscriptions = InscriptionCreneau.objects.filter(donor=donor).count()
        context = {
            'donor': donor, 'profile': profile, 'dons': dons,
            'reponses': reponses, 'inscriptions': inscriptions
        }
        return render(request, 'accounts/profil_donneur.html', context)
    elif profile.role == 'hospital':
        hospital = Hospital.objects.get(user=request.user)
        context = {'hospital': hospital, 'profile': profile}
        return render(request, 'accounts/profil_hopital.html', context)
    
    return render(request, 'accounts/profil.html', {'profile': profile})

@login_required
def modifier_profil(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=request.user, role='admin' if request.user.is_superuser else 'donor')
    
    if request.method == 'POST':
        request.user.first_name = request.POST.get('prenom')
        request.user.last_name = request.POST.get('nom')
        request.user.email = request.POST.get('email')
        request.user.save()
        
        profile.telephone = request.POST.get('telephone')
        profile.adresse = request.POST.get('adresse')
        profile.ville = request.POST.get('ville')
        
        if request.FILES.get('avatar'):
            profile.avatar = request.FILES.get('avatar')
            
        profile.save()
        
        if profile.role == 'donor':
            donor = Donor.objects.get(user=request.user)
            donor.ville = request.POST.get('ville')
            donor.save()
        
        messages.success(request, 'Profil mis à jour.')
        return redirect('accounts:profil')
    
    return render(request, 'accounts/modifier_profil.html', {'profile': profile})

@login_required
def desactiver_compte(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=request.user, role='admin' if request.user.is_superuser else 'donor')
        
    if profile.role == 'donor':
        donor = Donor.objects.get(user=request.user)
        donor.actif = not donor.actif
        donor.save()
        if donor.actif:
            messages.success(request, 'Votre compte a été réactivé.')
        else:
            messages.success(request, 'Votre compte a été désactivé temporairement.')
    return redirect('accounts:profil')
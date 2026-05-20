from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Profile, Donor, Hospital, Badge, Patient
from donors.models import Don
from hospitals.models import DemandeUrgente, ReponseAppel

# Try to import campaigns, but don't fail if it doesn't exist
try:
    from campaigns.models import InscriptionCreneau
    HAS_CAMPAIGNS = True
except ImportError:
    HAS_CAMPAIGNS = False
    InscriptionCreneau = None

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
        
        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = prenom
        user.last_name = nom
        user.save()
        
        # Create or get profile (check if it already exists)
        profile, created = Profile.objects.get_or_create(
            user=user,
            defaults={
                'role': 'donor',
                'telephone': telephone,
                'adresse': adresse,
                'ville': ville
            }
        )
        
        if not created:
            # Update existing profile
            profile.role = 'donor'
            profile.telephone = telephone
            profile.adresse = adresse
            profile.ville = ville
            profile.save()
        
        # Create donor
        donor = Donor.objects.create(
            user=user,
            groupe_sanguin=groupe_sanguin,
            sexe=sexe,
            date_naissance=date_naissance,
            ville=ville,
            actif=True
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
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Cet email est déjà utilisé.')
            return redirect('accounts:inscription_hopital')
        
        if Hospital.objects.filter(agrement=agrement).exists():
            messages.error(request, 'Ce numéro d\'agrément existe déjà.')
            return redirect('accounts:inscription_hopital')
        
        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        
        # Create or get profile (check if it already exists)
        profile, created = Profile.objects.get_or_create(
            user=user,
            defaults={
                'role': 'hospital',
                'telephone': telephone,
                'adresse': adresse,
                'ville': ville
            }
        )
        
        if not created:
            # Update existing profile
            profile.role = 'hospital'
            profile.telephone = telephone
            profile.adresse = adresse
            profile.ville = ville
            profile.save()
        
        # Create hospital
        hospital = Hospital.objects.create(
            user=user,
            nom=nom,
            adresse=adresse,
            ville=ville,
            telephone=telephone,
            agrement=agrement,
            valide=False
        )
        
        messages.success(request, 'Compte hôpital créé. En attente de validation par l\'administrateur.')
        return redirect('accounts:connexion')
    
    return render(request, 'accounts/inscription_hopital.html')

def inscription_patient(request):
    hopitaux = Hospital.objects.filter(valide=True)
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom')
        telephone = request.POST.get('telephone')
        groupe_sanguin = request.POST.get('groupe_sanguin')
        ville = request.POST.get('ville')
        hospital_id = request.POST.get('hospital')
        poches_necessaires = request.POST.get('poches_necessaires', 1)
        description = request.POST.get('description', '')
        
        if password != password2:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
            return redirect('accounts:inscription_patient')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ce nom d\'utilisateur est déjà pris.')
            return redirect('accounts:inscription_patient')
            
        hospital = Hospital.objects.filter(id=hospital_id).first()
        if not hospital:
            messages.error(request, 'Veuillez sélectionner un hôpital valide.')
            return redirect('accounts:inscription_patient')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = prenom
        user.last_name = nom
        user.save()
        
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = 'patient'
        profile.telephone = telephone
        profile.ville = ville
        profile.save()
        
        patient = Patient.objects.create(
            user=user,
            groupe_sanguin=groupe_sanguin,
            ville=ville,
            description_besoin=description
        )
        
        from hospitals.models import PatientBesoin
        PatientBesoin.objects.create(
            hospital=hospital,
            patient_user=patient,
            nom_patient=f"{prenom} {nom}",
            groupe_sanguin=groupe_sanguin,
            poches_necessaires=poches_necessaires,
            description=description
        )
        
        login(request, user)
        messages.success(request, f'Bienvenue {prenom} ! Votre demande a été publiée immédiatement aux donneurs compatibles.')
        return redirect('core:tableau_de_bord')
        
    return render(request, 'accounts/inscription_patient.html', {'hopitaux': hopitaux})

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
    
    # For donor users
    if profile.role == 'donor':
        try:
            donor = Donor.objects.get(user=request.user)
        except Donor.DoesNotExist:
            donor = None
        
        # Get statistics
        dons = Don.objects.filter(donor=donor).count() if donor else 0
        reponses = ReponseAppel.objects.filter(donor=donor).count() if donor else 0
        
        # Check if campaigns exist before using
        if HAS_CAMPAIGNS and InscriptionCreneau:
            inscriptions = InscriptionCreneau.objects.filter(donor=donor).count() if donor else 0
        else:
            inscriptions = 0
        
        context = {
            'donor': donor,
            'profile': profile,
            'dons': dons,
            'reponses': reponses,
            'inscriptions': inscriptions
        }
        return render(request, 'accounts/profil.html', context)
    
    # For hospital users
    elif profile.role == 'hospital':
        try:
            hospital = Hospital.objects.get(user=request.user)
        except Hospital.DoesNotExist:
            hospital = None
        
        context = {
            'hospital': hospital,
            'profile': profile
        }
        return render(request, 'accounts/profil.html', context)
    
    # For patient users
    elif profile.role == 'patient':
        try:
            patient = Patient.objects.get(user=request.user)
            from hospitals.models import PatientBesoin
            besoins = PatientBesoin.objects.filter(patient_user=patient).order_by('-date_demande')
        except Patient.DoesNotExist:
            patient = None
            besoins = []
            
        context = {
            'patient': patient,
            'besoins': besoins,
            'profile': profile
        }
        return render(request, 'accounts/profil.html', context)
    
    # For admin or other users
    else:
        context = {
            'profile': profile,
            'is_admin': True
        }
        return render(request, 'accounts/profil.html', context)

@login_required
def modifier_profil(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=request.user, role='admin' if request.user.is_superuser else 'donor')
    
    if request.method == 'POST':
        request.user.first_name = request.POST.get('prenom', '')
        request.user.last_name = request.POST.get('nom', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        profile.telephone = request.POST.get('telephone', '')
        profile.adresse = request.POST.get('adresse', '')
        profile.ville = request.POST.get('ville', '')
        
        if request.FILES.get('avatar'):
            profile.avatar = request.FILES.get('avatar')
            
        profile.save()
        
        if profile.role == 'donor':
            try:
                donor = Donor.objects.get(user=request.user)
                donor.ville = request.POST.get('ville', '')
                donor.save()
            except Donor.DoesNotExist:
                pass
        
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
        try:
            donor = Donor.objects.get(user=request.user)
            donor.actif = not donor.actif
            donor.save()
            if donor.actif:
                messages.success(request, 'Votre compte a été réactivé.')
            else:
                messages.success(request, 'Votre compte a été désactivé temporairement.')
        except Donor.DoesNotExist:
            messages.error(request, 'Profil donneur non trouvé.')
    return redirect('accounts:profil')

@login_required
def nouvelle_demande_patient(request):
    try:
        profile = request.user.profile
        patient = Patient.objects.get(user=request.user)
    except (Profile.DoesNotExist, Patient.DoesNotExist):
        return redirect('accounts:profil')
        
    if profile.role != 'patient':
        return redirect('core:tableau_de_bord')
        
    from hospitals.models import PatientBesoin
    hopitaux = Hospital.objects.filter(valide=True)
    
    if request.method == 'POST':
        hospital_id = request.POST.get('hospital')
        poches = request.POST.get('poches_necessaires', 1)
        description = request.POST.get('description', '')
        
        hospital = Hospital.objects.filter(id=hospital_id).first()
        if hospital:
            PatientBesoin.objects.create(
                hospital=hospital,
                patient_user=patient,
                nom_patient=request.user.get_full_name() or request.user.username,
                groupe_sanguin=patient.groupe_sanguin,
                poches_necessaires=poches,
                description=description
            )
            messages.success(request, 'Votre demande de sang a été publiée avec succès. Les donneurs compatibles la verront immédiatement.')
            return redirect('accounts:profil')
        else:
            messages.error(request, 'Veuillez sélectionner un hôpital valide.')
            
    return render(request, 'accounts/nouvelle_demande_patient.html', {'hopitaux': hopitaux, 'patient': patient})

@login_required
def completer_profil(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        role = 'admin' if request.user.is_superuser else 'donor'
        profile = Profile.objects.create(user=request.user, role=role)
    
    if profile.role == 'donor':
        if Donor.objects.filter(user=request.user).exists():
            return redirect('accounts:profil')
            
        if request.method == 'POST':
            Donor.objects.create(
                user=request.user,
                groupe_sanguin=request.POST.get('groupe_sanguin'),
                sexe=request.POST.get('sexe'),
                date_naissance=request.POST.get('date_naissance'),
                ville=request.POST.get('ville'),
                actif=True
            )
            messages.success(request, 'Votre profil donneur a été complété avec succès.')
            return redirect('accounts:profil')
            
        return render(request, 'accounts/completer_profil_donneur.html')
        
    elif profile.role == 'hospital':
        if Hospital.objects.filter(user=request.user).exists():
            return redirect('accounts:profil')
            
        if request.method == 'POST':
            Hospital.objects.create(
                user=request.user,
                nom=request.POST.get('nom'),
                adresse=request.POST.get('adresse'),
                ville=request.POST.get('ville'),
                telephone=request.POST.get('telephone'),
                agrement=request.POST.get('agrement'),
                valide=False
            )
            messages.success(request, 'Votre profil hôpital a été créé et est en attente de validation.')
            return redirect('accounts:profil')
            
        return render(request, 'accounts/completer_profil_hopital.html')
        
    elif profile.role == 'patient':
        if Patient.objects.filter(user=request.user).exists():
            return redirect('accounts:profil')
            
        if request.method == 'POST':
            Patient.objects.create(
                user=request.user,
                groupe_sanguin=request.POST.get('groupe_sanguin'),
                ville=request.POST.get('ville'),
                description_besoin=request.POST.get('description_besoin', '')
            )
            messages.success(request, 'Votre profil patient a été complété.')
            return redirect('accounts:profil')
            
        return render(request, 'accounts/completer_profil_patient.html')
    
    return redirect('accounts:profil')
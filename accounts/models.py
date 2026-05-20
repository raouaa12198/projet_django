from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Badge(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='badges/')
    points_requis = models.IntegerField(default=0)
    
    def __str__(self):
        return self.nom

class Profile(models.Model):
    ROLE_CHOICES = (
        ('donor', 'Donneur'),
        ('hospital', 'Hôpital'),
        ('patient', 'Patient / Bénéficiaire'),
        ('admin', 'Administrateur'),
    )
    
    GROUPE_SANGUIN_CHOICES = (
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='donor')
    telephone = models.CharField(max_length=15, blank=True)
    adresse = models.TextField(blank=True)
    ville = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    points = models.IntegerField(default=0)
    badges = models.ManyToManyField(Badge, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

class Donor(models.Model):
    SEXE_CHOICES = (('H', 'Homme'), ('F', 'Femme'))
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    groupe_sanguin = models.CharField(max_length=3, choices=Profile.GROUPE_SANGUIN_CHOICES)
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    date_naissance = models.DateField()
    ville = models.CharField(max_length=100)
    actif = models.BooleanField(default=True)
    derniere_don_date = models.DateField(null=True, blank=True)
    
    def est_eligible(self):
        from datetime import date, timedelta
        if not self.derniere_don_date:
            return True
        jours_attente = 56 if self.sexe == 'H' else 84
        prochaine_date = self.derniere_don_date + timedelta(days=jours_attente)
        return date.today() >= prochaine_date
    
    def jours_restants(self):
        from datetime import date, timedelta
        if not self.derniere_don_date:
            return 0
        jours_attente = 56 if self.sexe == 'H' else 84
        prochaine_date = self.derniere_don_date + timedelta(days=jours_attente)
        if date.today() >= prochaine_date:
            return 0
        return (prochaine_date - date.today()).days
    
    def prochaine_date_eligible(self):
        from datetime import date, timedelta
        if not self.derniere_don_date:
            return date.today()
        jours_attente = 56 if self.sexe == 'H' else 84
        return self.derniere_don_date + timedelta(days=jours_attente)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.groupe_sanguin}"

class Hospital(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nom = models.CharField(max_length=200)
    adresse = models.TextField()
    ville = models.CharField(max_length=100)
    telephone = models.CharField(max_length=15)
    agrement = models.CharField(max_length=50, unique=True)
    valide = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.nom} - {'Validé' if self.valide else 'En attente'}"

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    groupe_sanguin = models.CharField(max_length=3, choices=Profile.GROUPE_SANGUIN_CHOICES)
    ville = models.CharField(max_length=100)
    description_besoin = models.TextField(blank=True)
    date_inscription = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Patient {self.user.get_full_name()} ({self.groupe_sanguin})"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
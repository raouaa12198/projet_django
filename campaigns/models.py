from django.db import models
from accounts.models import Hospital, Donor
from django.utils import timezone

class Campagne(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='campagnes')
    nom = models.CharField(max_length=200)
    date = models.DateField()
    lieu = models.CharField(max_length=300)
    groupes_cibles = models.CharField(max_length=100, help_text="Ex: A+, O-, B+")
    capacite_totale = models.IntegerField()
    description = models.TextField(blank=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.nom} - {self.date}"

class Creneau(models.Model):
    campagne = models.ForeignKey(Campagne, on_delete=models.CASCADE, related_name='creneaux')
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    capacite_max = models.IntegerField()
    places_restantes = models.IntegerField()
    
    def __str__(self):
        return f"{self.campagne.nom} - {self.heure_debut} à {self.heure_fin}"

class InscriptionCreneau(models.Model):
    creneau = models.ForeignKey(Creneau, on_delete=models.CASCADE, related_name='inscriptions')
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='inscriptions')
    date_inscription = models.DateTimeField(default=timezone.now)
    present = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['creneau', 'donor']
    
    def __str__(self):
        return f"Inscription: {self.donor.user.get_full_name()}"
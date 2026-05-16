from django.db import models
from accounts.models import Hospital, Donor, Profile
from django.utils import timezone

class DemandeUrgente(models.Model):
    STATUT_CHOICES = (
        ('active', 'Active'),
        ('cloturee', 'Clôturée'),
        ('annulee', 'Annulée'),
    )
    
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='demandes')
    groupe_sanguin = models.CharField(max_length=3)
    quantite = models.IntegerField(help_text="Nombre de poches nécessaires")
    delai = models.DateTimeField(help_text="Date limite pour les dons")
    description = models.TextField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='active')
    date_creation = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"Urgent: {self.groupe_sanguin} - {self.quantite} poches"

class ReponseAppel(models.Model):
    STATUT_CHOICES = (
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('realisee', 'Réalisée'),
        ('annulee', 'Annulée'),
    )
    
    demande = models.ForeignKey(DemandeUrgente, on_delete=models.CASCADE, related_name='reponses')
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='reponses')
    date_reponse = models.DateTimeField(default=timezone.now)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='confirmee')
    
    class Meta:
        unique_together = ['demande', 'donor']
    
    def __str__(self):
        return f"Réponse de {self.donor.user.get_full_name()}"

class BloodInventory(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='inventory')
    groupe_sanguin = models.CharField(max_length=3, choices=Profile.GROUPE_SANGUIN_CHOICES)
    quantite = models.IntegerField(default=0)
    seuil_critique = models.IntegerField(default=5)
    derniere_maj = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['hospital', 'groupe_sanguin']
        verbose_name_plural = "Blood Inventories"
    
    def is_critical(self):
        return self.quantite <= self.seuil_critique
    
    def __str__(self):
        return f"{self.hospital.nom} - {self.groupe_sanguin}: {self.quantite} poches"
from django.db import models
from accounts.models import Donor, Hospital
from django.utils import timezone

class Don(models.Model):
    STATUT_CHOICES = (
        ('en_attente', 'En attente'),
        ('valide', 'Validé'),
        ('rejete', 'Rejeté'),
    )
    
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='dons')
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    date_don = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)
    patient_besoin = models.ForeignKey('hospitals.PatientBesoin', on_delete=models.SET_NULL, null=True, blank=True, related_name='dons')
    patient_name = models.CharField(max_length=100, blank=True, null=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='valide')
    
    class Meta:
        ordering = ['-date_don']
    
    def __str__(self):
        return f"Don de {self.donor.user.get_full_name()} - {self.date_don}"
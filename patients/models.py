from django.db import models
from django.contrib.auth.models import User


class CHWProfile(models.Model):
    """Community Health Worker Profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='chw_profile')
    chw_id = models.CharField(max_length=20, unique=True)
    phone_number = models.CharField(max_length=20)
    facility_name = models.CharField(max_length=255)
    district = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.chw_id} - {self.user.get_full_name()}"

    class Meta:
        verbose_name_plural = "CHW Profiles"


class Patient(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    # Identifiers
    patient_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    # Demographics
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    village = models.CharField(max_length=255)
    district = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)

    # Caregiver Information
    caregiver_name = models.CharField(max_length=255)
    caregiver_phone = models.CharField(max_length=20)
    caregiver_relation = models.CharField(max_length=100)

    # Injury Details
    injury_date = models.DateField()
    injury_mechanism = models.CharField(max_length=255)
    surgery_date = models.DateField(null=True, blank=True)
    surgery_type = models.CharField(max_length=255, null=True, blank=True)

    # Medications
    medication_1 = models.CharField(max_length=100, null=True, blank=True)
    medication_1_dose = models.CharField(max_length=100, null=True, blank=True)
    medication_2 = models.CharField(max_length=100, null=True, blank=True)
    medication_2_dose = models.CharField(max_length=100, null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    baseline_established = models.BooleanField(default=False)

    # CHW Assignment
    assigned_chw = models.ForeignKey(CHWProfile, on_delete=models.SET_NULL, null=True, related_name='patients')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.patient_id} - {self.first_name} {self.last_name}"

    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))

    class Meta:
        ordering = ['-created_at']

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from patients.models import CHWProfile, Patient
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Seed sample CHW and patient data for testing'

    def handle(self, *args, **options):
        User = get_user_model()
        
        # Create a sample CHW user
        chw_user, created = User.objects.get_or_create(
            username='chw_fatima',
            defaults={
                'email': 'fatima@example.com',
                'first_name': 'Fatima',
                'last_name': 'Ahmed'
            }
        )
        if created:
            chw_user.set_password('CHW@12345')
            chw_user.save()
            self.stdout.write(self.style.SUCCESS(f"Created CHW user: {chw_user.username}"))

        # Create CHW profile
        chw_profile, created = CHWProfile.objects.get_or_create(
            user=chw_user,
            defaults={
                'chw_id': 'CHW001',
                'phone_number': '+923001234567',
                'facility_name': 'Rural Primary Health Center',
                'district': 'Swat',
                'is_active': True
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created CHW profile: {chw_profile.chw_id}"))

        # Create a sample patient
        injury_date = date.today() - timedelta(days=180)
        patient, created = Patient.objects.get_or_create(
            patient_id='HM001',
            defaults={
                'first_name': 'HM',
                'last_name': 'Ahmed',
                'date_of_birth': date(1985, 5, 15),
                'gender': 'M',
                'village': 'Mingora',
                'district': 'Swat',
                'province': 'Khyber Pakhtunkhwa',
                'phone_number': '+923009876543',
                'caregiver_name': 'Aisha Ahmed',
                'caregiver_phone': '+923015551234',
                'caregiver_relation': 'Daughter',
                'injury_date': injury_date,
                'injury_mechanism': 'Motor vehicle accident',
                'surgery_date': injury_date + timedelta(days=2),
                'surgery_type': 'Craniotomy',
                'medication_1': 'Levetiracetam',
                'medication_1_dose': '500mg twice daily',
                'is_active': True,
                'assigned_chw': chw_profile,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created patient: {patient.patient_id}"))

        # Assign patient to CHW
        chw_profile.patients.add(patient)

        self.stdout.write(self.style.SUCCESS("\n✓ Sample data seeded successfully!"))
        self.stdout.write(f"CHW Login: username=chw_fatima password=CHW@12345")
        self.stdout.write(f"Patient ID: {patient.patient_id}")


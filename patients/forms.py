from django import forms
from .models import Patient, CHWProfile


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'patient_id', 'first_name', 'last_name', 'date_of_birth', 'gender',
            'village', 'district', 'province', 'phone_number',
            'caregiver_name', 'caregiver_phone', 'caregiver_relation',
            'injury_date', 'injury_mechanism', 'surgery_date', 'surgery_type',
            'medication_1', 'medication_1_dose', 'medication_2', 'medication_2_dose'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'injury_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'surgery_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'patient_id': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'village': forms.TextInput(attrs={'class': 'form-control'}),
            'district': forms.TextInput(attrs={'class': 'form-control'}),
            'province': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'caregiver_name': forms.TextInput(attrs={'class': 'form-control'}),
            'caregiver_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'caregiver_relation': forms.TextInput(attrs={'class': 'form-control'}),
            'injury_mechanism': forms.TextInput(attrs={'class': 'form-control'}),
            'surgery_type': forms.TextInput(attrs={'class': 'form-control'}),
            'medication_1': forms.TextInput(attrs={'class': 'form-control'}),
            'medication_1_dose': forms.TextInput(attrs={'class': 'form-control'}),
            'medication_2': forms.TextInput(attrs={'class': 'form-control'}),
            'medication_2_dose': forms.TextInput(attrs={'class': 'form-control'}),
        }


class CHWProfileForm(forms.ModelForm):
    class Meta:
        model = CHWProfile
        fields = ['chw_id', 'phone_number', 'facility_name', 'district']
        widgets = {
            'chw_id': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'facility_name': forms.TextInput(attrs={'class': 'form-control'}),
            'district': forms.TextInput(attrs={'class': 'form-control'}),
        }

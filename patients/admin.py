from django.contrib import admin
from .models import CHWProfile, Patient


@admin.register(CHWProfile)
class CHWProfileAdmin(admin.ModelAdmin):
    list_display = ['chw_id', 'user', 'facility_name', 'district', 'is_active']
    list_filter = ['is_active', 'district']
    search_fields = ['chw_id', 'user__first_name', 'user__last_name']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['patient_id', 'first_name', 'last_name', 'district', 'assigned_chw', 'is_active', 'baseline_established']
    list_filter = ['is_active', 'baseline_established', 'district']
    search_fields = ['patient_id', 'first_name', 'last_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Identifiers', {'fields': ('patient_id',)}),
        ('Personal Information', {'fields': ('first_name', 'last_name', 'date_of_birth', 'gender')}),
        ('Location', {'fields': ('village', 'district', 'province')}),
        ('Contact', {'fields': ('phone_number',)}),
        ('Caregiver', {'fields': ('caregiver_name', 'caregiver_phone', 'caregiver_relation')}),
        ('Injury Details', {'fields': ('injury_date', 'injury_mechanism', 'surgery_date', 'surgery_type')}),
        ('Medications', {'fields': ('medication_1', 'medication_1_dose', 'medication_2', 'medication_2_dose')}),
        ('Status', {'fields': ('is_active', 'baseline_established', 'assigned_chw')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

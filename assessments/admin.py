from django.contrib import admin
from .models import Assessment, Baseline


@admin.register(Baseline)
class BaselineAdmin(admin.ModelAdmin):
    list_display = ['patient', 'avg_reaction_time', 'avg_speech_latency', 'avg_gait_cadence']
    search_fields = ['patient__patient_id']
    readonly_fields = ['established_at', 'updated_at']


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'chw', 'assessment_date', 'normalized_score', 'status']
    list_filter = ['status', 'assessment_date']
    search_fields = ['patient__patient_id', 'chw__chw_id']
    readonly_fields = ['normalized_score', 'status', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Patient & CHW', {'fields': ('patient', 'chw', 'assessment_date')}),
        ('Reaction Time', {'fields': ('reaction_time_trial_1', 'reaction_time_trial_2', 'reaction_time_trial_3', 'reaction_time_avg', 'reaction_time_score')}),
        ('Speech Latency', {'fields': ('speech_latency_trial_1', 'speech_latency_trial_2', 'speech_latency_avg', 'speech_latency_score', 'speech_audio')}),
        ('Gait Stability', {'fields': ('step_count', 'gait_duration', 'gait_cadence', 'gait_score', 'gait_analysis')}),
        ('Working Memory', {'fields': ('memory_sequence', 'memory_response', 'memory_correct', 'memory_latency', 'memory_score')}),
        ('Facial Symmetry', {'fields': ('facial_video', 'facial_symmetry_score', 'facial_analysis')}),
        ('Results', {'fields': ('normalized_score', 'recovery_percent', 'status', 'deviation_percent')}),
        ('Notes', {'fields': ('chw_notes',)}),
    )

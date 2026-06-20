from django.db import models
from django.contrib.postgres.fields import JSONField as PostgresJSONField
from django.db.models import JSONField
from patients.models import Patient, CHWProfile


class Baseline(models.Model):
    """Baseline metrics from first 3 assessments"""
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='baseline')
    
    # Average values from first 3 assessments
    avg_reaction_time = models.FloatField(default=0.0)
    avg_speech_latency = models.FloatField(default=0.0)
    avg_gait_cadence = models.FloatField(default=0.0)
    avg_memory_score = models.FloatField(default=0.0)
    avg_facial_symmetry = models.FloatField(default=0.0)
    
    # Standard deviations
    std_reaction_time = models.FloatField(default=0.2)
    std_speech_latency = models.FloatField(default=0.3)
    std_gait_cadence = models.FloatField(default=15.0)
    std_memory_score = models.FloatField(default=20.0)
    std_facial_symmetry = models.FloatField(default=10.0)
    
    established_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Baseline for {self.patient.patient_id}"


class Assessment(models.Model):
    STATUS_CHOICES = [
        ('NORMAL', 'Normal (90-100)'),
        ('MONITOR', 'Monitor (50-89)'),
        ('CHANGE', 'Changes Detected (30-49)'),
        ('REFER', 'Refer to Facility (0-29)'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='assessments')
    chw = models.ForeignKey(CHWProfile, on_delete=models.SET_NULL, null=True, related_name='assessments')
    assessment_date = models.DateTimeField(auto_now_add=True)

    # Test 1: Reaction Time (3 trials)
    reaction_time_trial_1 = models.FloatField(null=True, blank=True)
    reaction_time_trial_2 = models.FloatField(null=True, blank=True)
    reaction_time_trial_3 = models.FloatField(null=True, blank=True)
    reaction_time_avg = models.FloatField(null=True, blank=True)
    reaction_time_score = models.FloatField(default=0.0)

    # Test 2: Speech Latency (2 trials)
    speech_latency_trial_1 = models.FloatField(null=True, blank=True)
    speech_latency_trial_2 = models.FloatField(null=True, blank=True)
    speech_latency_avg = models.FloatField(null=True, blank=True)
    speech_latency_score = models.FloatField(default=0.0)
    speech_audio = models.FileField(upload_to='speech_audio/', null=True, blank=True)

    # Test 3: Gait Stability
    step_count = models.IntegerField(null=True, blank=True)
    gait_duration = models.FloatField(null=True, blank=True)  # in seconds
    gait_cadence = models.FloatField(null=True, blank=True)  # steps/min
    gait_analysis = JSONField(default=dict, blank=True)
    gait_score = models.FloatField(default=0.0)

    # Test 4: Working Memory
    memory_sequence = models.CharField(max_length=20, null=True, blank=True)  # e.g., "3-7-1"
    memory_response = models.CharField(max_length=20, null=True, blank=True)
    memory_correct = models.BooleanField(null=True)
    memory_latency = models.FloatField(null=True, blank=True)
    memory_score = models.FloatField(default=0.0)

    # Test 5: Facial Symmetry
    facial_video = models.FileField(upload_to='facial_video/', null=True, blank=True)
    facial_symmetry_score = models.FloatField(null=True, blank=True)  # 0-100
    facial_analysis = JSONField(default=dict, blank=True)

    # Summary Scores
    normalized_score = models.FloatField(default=0.0)  # Overall neuro score (0-100)
    recovery_percent = models.FloatField(default=0.0)  # % of baseline
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='MONITOR')
    chw_notes = models.TextField(blank=True)

    # Baseline comparison
    deviation_percent = models.FloatField(default=0.0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Assessment {self.id} - {self.patient.patient_id} ({self.assessment_date.date()})"

    class Meta:
        ordering = ['-assessment_date']

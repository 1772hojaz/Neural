from django import forms
from .models import Assessment


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = [
            'reaction_time_trial_1', 'reaction_time_trial_2', 'reaction_time_trial_3',
            'speech_latency_trial_1', 'speech_latency_trial_2', 'speech_audio',
            'step_count', 'gait_duration',
            'memory_sequence', 'memory_response', 'memory_correct', 'memory_latency',
            'facial_symmetry_score', 'facial_video',
            'chw_notes'
        ]
        widgets = {
            'chw_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

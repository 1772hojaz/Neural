from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods, require_POST
from django.db.models import Avg, Q

from patients.models import Patient, CHWProfile
from .models import Assessment, Baseline
from alerts.models import Alert
from alerts import notifications as alert_notifications
from .forms import AssessmentForm
from .scoring import NeuroScoreCalculator


@login_required
def run_assessment(request, patient_id):
    """Run a new assessment for a patient"""
    patient = get_object_or_404(Patient, patient_id=patient_id)
    
    # Check authorization
    try:
        chw_profile = request.user.chw_profile
        if patient not in chw_profile.patients.all():
            messages.error(request, "You don't have access to this patient.")
            return redirect('patient-list')
    except:
        messages.error(request, "CHW profile not found.")
        return redirect('login')
    
    if request.method == 'POST':
        form = AssessmentForm(request.POST, request.FILES)
        if form.is_valid():
            assessment = form.save(commit=False)
            assessment.patient = patient
            assessment.chw = chw_profile
            
            # Calculate scores
            calculator = NeuroScoreCalculator()
            assessment.reaction_time_score = calculator.calculate_reaction_time_score(assessment.reaction_time_avg)
            assessment.speech_latency_score = calculator.calculate_speech_latency_score(assessment.speech_latency_avg)
            assessment.gait_score = calculator.calculate_gait_score(assessment.gait_cadence)
            assessment.memory_score = calculator.calculate_memory_score(assessment.memory_correct, assessment.memory_latency)
            
            # Calculate overall neuro score
            assessment.normalized_score = calculator.calculate_neuro_score(
                assessment.reaction_time_score,
                assessment.speech_latency_score,
                assessment.gait_score,
                assessment.memory_score,
                assessment.facial_symmetry_score or 0
            )
            
            # Determine status
            assessment.status = calculator.determine_status(assessment.normalized_score)
            
            assessment.save()
            
            # Update or create baseline
            existing_assessments = Assessment.objects.filter(patient=patient).order_by('assessment_date')
            if existing_assessments.count() <= 2:  # First 3 assessments
                if not patient.baseline_established:
                    if existing_assessments.count() == 2:  # Third assessment
                        baseline_data = calculator.calculate_baseline(patient)
                        Baseline.objects.update_or_create(patient=patient, defaults=baseline_data)
                        patient.baseline_established = True
                        patient.save()
            else:
                # Calculate baseline deviation
                baseline = Baseline.objects.filter(patient=patient).first()
                if baseline:
                    assessment.deviation_percent = calculator.calculate_deviation(assessment, baseline)
                    assessment.save()
                    
                    # Generate alert if significant deviation
                    if assessment.deviation_percent > 15:
                                # create alert and notify
                                create_alert_for_assessment(assessment)
                                # Attempt to notify CHW and caregiver via configured channels
                                try:
                                    latest_alert = Alert.objects.filter(assessment=assessment).order_by('-created_at').first()
                                    if latest_alert:
                                        alert_notifications.notify_on_alert(latest_alert)
                                except Exception:
                                    # Do not block assessment save on notification failure
                                    pass
            
            messages.success(request, "Assessment completed successfully.")
            return redirect('assessment-results', assessment_id=assessment.id)
    else:
        form = AssessmentForm()
    
    context = {
        'form': form,
        'patient': patient,
    }
    
    return render(request, 'assessments/run.html', context)


@login_required
def assessment_results(request, assessment_id):
    """View assessment results"""
    assessment = get_object_or_404(Assessment, id=assessment_id)
    
    # Check authorization
    try:
        chw_profile = request.user.chw_profile
        if assessment.patient not in chw_profile.patients.all():
            messages.error(request, "You don't have access to this assessment.")
            return redirect('patient-list')
    except:
        messages.error(request, "CHW profile not found.")
        return redirect('login')
    
    baseline = Baseline.objects.filter(patient=assessment.patient).first()
    alerts = Alert.objects.filter(assessment=assessment)
    
    context = {
        'assessment': assessment,
        'baseline': baseline,
        'alerts': alerts,
    }
    
    return render(request, 'assessments/results.html', context)


@login_required
def assessment_history(request, patient_id):
    """View assessment history for a patient"""
    patient = get_object_or_404(Patient, patient_id=patient_id)
    
    # Check authorization
    try:
        chw_profile = request.user.chw_profile
        if patient not in chw_profile.patients.all():
            messages.error(request, "You don't have access to this patient.")
            return redirect('patient-list')
    except:
        messages.error(request, "CHW profile not found.")
        return redirect('login')
    
    assessments = Assessment.objects.filter(patient=patient).order_by('-assessment_date')
    baseline = Baseline.objects.filter(patient=patient).first()
    
    context = {
        'patient': patient,
        'assessments': assessments,
        'baseline': baseline,
    }
    
    return render(request, 'assessments/history.html', context)


@login_required
@require_POST
def analyze_facial_symmetry(request):
    """Analyze facial symmetry from uploaded video/image"""
    if request.method == 'POST':
        video_file = request.FILES.get('video')
        if not video_file:
            return JsonResponse({'error': 'No video file provided'}, status=400)
        
        # Here you would integrate with facial analysis library
        # For now, return placeholder score
        facial_score = 85.0
        
        return JsonResponse({'facial_symmetry_score': facial_score})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


def create_alert_for_assessment(assessment):
    """Generate alert based on assessment deviation"""
    baseline = Baseline.objects.filter(patient=assessment.patient).first()
    if not baseline:
        return
    
    deviation = assessment.deviation_percent
    
    if assessment.normalized_score < 30:
        severity = 'CRITICAL'
        message = f"CRITICAL: Patient score dropped to {assessment.normalized_score:.1f}. Refer to facility immediately."
        action = "Refer patient to health facility for urgent evaluation."
    elif assessment.normalized_score < 50 or deviation > 25:
        severity = 'HIGH'
        message = f"HIGH: Patient score is {assessment.normalized_score:.1f} ({deviation:.1f}% change). CHW follow-up needed."
        action = "Schedule CHW visit for detailed assessment and monitoring."
    elif assessment.normalized_score < 70 or deviation > 20:
        severity = 'MEDIUM'
        message = f"MEDIUM: Patient score is {assessment.normalized_score:.1f} ({deviation:.1f}% change). Monitor closely."
        action = "Increase monitoring frequency to weekly or biweekly."
    else:
        severity = 'LOW'
        message = f"LOW: Slight change detected. Patient score is {assessment.normalized_score:.1f}."
        action = "Continue routine monitoring."
    
    Alert.objects.create(
        patient=assessment.patient,
        assessment=assessment,
        severity=severity,
        message=message,
        action_required=action,
    )

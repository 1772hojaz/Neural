from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Avg
from datetime import timedelta
from django.utils import timezone

from .models import Patient, CHWProfile
from .forms import PatientForm, CHWProfileForm
from assessments.models import Assessment, Baseline
from alerts.models import Alert


@login_required
def dashboard(request):
    """Main dashboard view"""
    try:
        chw_profile = request.user.chw_profile
    except:
        messages.error(request, "CHW profile not found. Please contact administrator.")
        return redirect('login')
    
    patients = chw_profile.patients.filter(is_active=True)
    
    # Alert stats
    unread_alerts = Alert.objects.filter(patient__in=patients, is_read=False).count()
    critical_alerts = Alert.objects.filter(patient__in=patients, severity='CRITICAL', is_acknowledged=False).count()
    
    # Assessment stats
    total_assessments = Assessment.objects.filter(patient__in=patients).count()
    recent_assessments = Assessment.objects.filter(patient__in=patients).order_by('-assessment_date')[:5]
    
    # Patient stats
    total_patients = patients.count()
    baseline_established = patients.filter(baseline_established=True).count()
    
    context = {
        'patients': patients,
        'unread_alerts': unread_alerts,
        'critical_alerts': critical_alerts,
        'total_assessments': total_assessments,
        'recent_assessments': recent_assessments,
        'total_patients': total_patients,
        'baseline_established': baseline_established,
    }
    
    return render(request, 'patients/dashboard.html', context)


@login_required
def patient_list(request):
    """List all patients for the CHW"""
    try:
        chw_profile = request.user.chw_profile
    except:
        messages.error(request, "CHW profile not found.")
        return redirect('login')
    
    patients = chw_profile.patients.all()
    
    # Search and filter
    search_query = request.GET.get('q', '')
    if search_query:
        patients = patients.filter(
            Q(patient_id__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        patients = patients.filter(is_active=True)
    elif status_filter == 'inactive':
        patients = patients.filter(is_active=False)
    
    context = {
        'patients': patients,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    
    return render(request, 'patients/list.html', context)


@login_required
def patient_detail(request, patient_id):
    """Patient detail view with assessment history"""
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
    
    # Assessment history
    assessments = Assessment.objects.filter(patient=patient).order_by('-assessment_date')
    baseline = Baseline.objects.filter(patient=patient).first()
    
    # Recent alerts
    alerts = Alert.objects.filter(patient=patient).order_by('-created_at')[:10]
    
    # Last assessment
    last_assessment = assessments.first()
    
    context = {
        'patient': patient,
        'assessments': assessments,
        'baseline': baseline,
        'alerts': alerts,
        'last_assessment': last_assessment,
    }
    
    return render(request, 'patients/detail.html', context)


@login_required
def patient_create(request):
    """Create new patient"""
    try:
        chw_profile = request.user.chw_profile
    except:
        messages.error(request, "CHW profile not found.")
        return redirect('login')
    
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            patient.assigned_chw = chw_profile
            patient.save()
            chw_profile.patients.add(patient)
            messages.success(request, f"Patient {patient.patient_id} created successfully.")
            return redirect('patient-detail', patient_id=patient.patient_id)
    else:
        form = PatientForm()
    
    context = {'form': form}
    return render(request, 'patients/form.html', context)


@login_required
def patient_update(request, patient_id):
    """Update patient information"""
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
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, "Patient updated successfully.")
            return redirect('patient-detail', patient_id=patient.patient_id)
    else:
        form = PatientForm(instance=patient)
    
    context = {'form': form, 'patient': patient}
    return render(request, 'patients/form.html', context)

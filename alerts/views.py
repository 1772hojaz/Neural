from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.utils import timezone

from .models import Alert
from patients.models import Patient


@login_required
def alert_list(request):
    """List all alerts for CHW's patients"""
    try:
        chw_profile = request.user.chw_profile
    except:
        messages.error(request, "CHW profile not found.")
        return redirect('login')
    
    patients = chw_profile.patients.all()
    alerts = Alert.objects.filter(patient__in=patients).order_by('-created_at')
    
    # Mark alerts as read when viewing
    alerts.filter(is_read=False).update(is_read=True)
    
    # Filters
    severity_filter = request.GET.get('severity', '')
    if severity_filter:
        alerts = alerts.filter(severity=severity_filter)
    
    status_filter = request.GET.get('status', '')
    if status_filter == 'unacknowledged':
        alerts = alerts.filter(is_acknowledged=False)
    elif status_filter == 'acknowledged':
        alerts = alerts.filter(is_acknowledged=True)
    
    context = {
        'alerts': alerts,
        'severity_filter': severity_filter,
        'status_filter': status_filter,
    }
    
    return render(request, 'alerts/list.html', context)


@login_required
@require_POST
def acknowledge_alert(request, alert_id):
    """Acknowledge an alert"""
    alert = get_object_or_404(Alert, id=alert_id)
    
    # Check authorization
    try:
        chw_profile = request.user.chw_profile
        if alert.patient not in chw_profile.patients.all():
            return JsonResponse({'error': 'Unauthorized'}, status=403)
    except:
        return JsonResponse({'error': 'CHW profile not found'}, status=400)
    
    alert.is_acknowledged = True
    alert.acknowledged_by = f"{request.user.first_name} {request.user.last_name}"
    alert.acknowledged_at = timezone.now()
    alert.save()
    
    messages.success(request, "Alert acknowledged.")
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    return redirect('alert-list')


@login_required
def alert_detail(request, alert_id):
    """View alert details"""
    alert = get_object_or_404(Alert, id=alert_id)
    
    # Check authorization
    try:
        chw_profile = request.user.chw_profile
        if alert.patient not in chw_profile.patients.all():
            messages.error(request, "You don't have access to this alert.")
            return redirect('alert-list')
    except:
        messages.error(request, "CHW profile not found.")
        return redirect('login')
    
    alert.is_read = True
    alert.save()
    
    context = {'alert': alert}
    return render(request, 'alerts/detail.html', context)

import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def _get_twilio_client():
    try:
        from twilio.rest import Client
    except Exception:
        return None

    sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
    token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
    if not sid or not token:
        return None
    return Client(sid, token)


def send_sms(to_number, body):
    """Send SMS using Twilio if configured, otherwise log the message."""
    client = _get_twilio_client()
    from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)

    if client and from_number:
        try:
            client.messages.create(body=body, from_=from_number, to=to_number)
            logger.info("Sent SMS to %s", to_number)
            return True
        except Exception as e:
            logger.exception("Failed to send SMS to %s: %s", to_number, e)
            return False

    # Fallback: log
    logger.info("SMS (mock) to %s: %s", to_number, body)
    return False


def notify_on_alert(alert):
    """Notify CHW and caregiver about an alert.

    - Sends SMS to CHW (if phone available)
    - Sends SMS to caregiver (if phone available)
    """
    patient = getattr(alert, 'patient', None)
    if not patient:
        logger.warning("notify_on_alert called without patient")
        return

    message = f"NeuroVital {alert.severity} alert for {patient.patient_id}: {alert.message} Action: {alert.action_required}"

    # CHW
    chw_phone = None
    try:
        if patient.assigned_chw and getattr(patient.assigned_chw, 'phone_number', None):
            chw_phone = patient.assigned_chw.phone_number
    except Exception:
        chw_phone = None

    if chw_phone:
        send_sms(chw_phone, message)

    # Caregiver
    caregiver_phone = getattr(patient, 'caregiver_phone', None)
    if caregiver_phone:
        # Keep caregiver message simpler
        caregiver_msg = f"NeuroVital: {patient.first_name} ({patient.patient_id}) - {alert.severity}. {alert.message}"
        send_sms(caregiver_phone, caregiver_msg)

    # Optionally extend with other channels (email, push)
    return
